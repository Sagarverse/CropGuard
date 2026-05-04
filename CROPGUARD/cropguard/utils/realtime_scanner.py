"""Real-time background scanner daemon - polls all farmers' sensors autonomously."""
import time
import threading
import datetime

# Global state to prevent duplicate daemon threads
_daemon_running = False
_last_alert_times = {}  # farmer_id -> datetime


def _scanner_loop():
    global _daemon_running, _last_alert_times

    import database
    from sensors import sensor_manager
    from agents import orchestrator
    from utils import whatsapp_simulator, pdf_generator, tts_generator, alert_logger
    from config import DEFAULT_MODELS

    print("🤖 Real-time Scanner Daemon Started (10-minute interval)")

    while True:
        try:
            farmers = database.get_farmers()
            now = datetime.datetime.now()

            for farmer in farmers:
                fid = farmer["id"]

                # Cooldown: 10 minutes per farmer
                last_alert = _last_alert_times.get(fid)
                if last_alert and (now - last_alert).total_seconds() < 600:
                    continue

                # Use per-farmer simulation flag from DB
                simulate_pest = farmer.get("simulate_pest", False)
                readings = sensor_manager.read_all(simulate_pest_event=simulate_pest)

                # Autonomous Detection: trigger if field_stress > 50
                stress = readings.get("field_stress_score", 0.0)
                if stress > 50:
                    print(f"🚨 Anomaly Detected for {farmer['name']}! Stress: {stress:.1f}%. Running Pipeline...")

                    api_key = database.get_setting("api_key")
                    demo_mode = not api_key

                    farm_profile = {
                        "farmer_id": fid,
                        "farmer_name": farmer["name"],
                        "farm_location": farmer["location"],
                        "crop_type": farmer["crop"],
                        "whatsapp_number": farmer["phone"],
                        "farm_acres": farmer.get("acres", 1.0)
                    }

                    # Ensure model_config has all keys
                    model_config = {}
                    for key in ["detection", "prediction", "diagnosis", "action", "report"]:
                        model_config[key] = DEFAULT_MODELS.get(key, "gemini-2.0-flash")

                    history = database.get_analyses(fid, limit=3)
                    results = orchestrator.run_pipeline(
                        api_key=api_key or "",
                        model_config=model_config,
                        sensor_data=readings,
                        sensor_history=history,
                        farm_profile=farm_profile,
                        language="en",
                        demo_mode=demo_mode
                    )

                    # Generate artifacts
                    results["pdf_path"] = pdf_generator.generate_pdf(results, farm_profile)

                    report_data = results.get("agents", {}).get("report", {}).get("result", {}).get("data", {})
                    det_data = results.get("agents", {}).get("detection", {}).get("result", {}).get("data", {})
                    diag_data = results.get("agents", {}).get("diagnosis", {}).get("result", {}).get("data", {})

                    alert_msg = report_data.get("whatsapp_message", "Pest detected on your farm!")
                    results["audio_path"] = tts_generator.generate_audio(alert_msg, "en")

                    # Save to DB
                    database.save_analysis(fid, now.isoformat(), results)

                    # Log alert
                    try:
                        database.save_alert(
                            fid, now.strftime("%Y-%m-%d %H:%M:%S"),
                            det_data.get("alert_level", "WARNING"),
                            diag_data.get("primary_pest", "Unknown"),
                            results.get("agents", {}).get("action", {}).get("result", {}).get("data", {}).get("primary_action", "Check app"),
                            readings
                        )
                    except Exception as ae:
                        print(f"Alert log error: {ae}")

                    # Send WhatsApp (saves to DB messages table)
                    whatsapp_simulator.send_alert(
                        recipient_phone=farmer["phone"],
                        message_text=alert_msg,
                        farmer_name=farmer["name"],
                        pdf_path=results.get("pdf_path")
                    )

                    print(f"✅ Autonomous Alert Dispatched for {farmer['name']}.")
                    _last_alert_times[fid] = now

        except Exception as e:
            print(f"Scanner Daemon Error: {e}")
            import traceback
            traceback.print_exc()

        time.sleep(600)  # 10-minute interval


def start_daemon():
    """Start the background scanning daemon if not already running."""
    global _daemon_running
    if not _daemon_running:
        _daemon_running = True
        t = threading.Thread(target=_scanner_loop, daemon=True)
        t.start()
        print("🚀 Background Scanner Thread Initialized (10-min polling).")
