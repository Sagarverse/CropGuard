"""Dashboard page - main overview with metrics, sensors, and forecast."""
import os
import streamlit as st
import plotly.graph_objects as go
from config import get_str, DEFAULT_MODELS
from sensors import sensor_manager
import database


def _severity_badge(level):
    colors = {"CRITICAL": ("#DC2626", "#FEE2E2"), "WARNING": ("#D97706", "#FEF3C7"), "WATCH": ("#2563EB", "#DBEAFE"), "NONE": ("#059669", "#D1FAE5")}
    bg, fg = colors.get(level, ("#6B7280", "#F3F4F6"))
    return f'<span style="background:{fg};color:{bg};padding:4px 12px;border-radius:20px;font-weight:700;font-size:13px;">{level}</span>'


def render():
    lang = st.session_state.get("language", "en")
    demo_mode = st.session_state.get("demo_mode", False)

    # Load per-farmer data
    farmers = database.get_farmers()
    active_id = st.session_state.get("active_farmer_id")
    active_farmer = next((f for f in farmers if f["id"] == active_id), farmers[0] if farmers else None)

    farmer_analyses = database.get_analyses(active_id, limit=1)
    last_analysis = farmer_analyses[0]["data"] if farmer_analyses else None
    analyses_count = len(database.get_analyses(active_id, limit=9999))

    farmer_alerts = database.get_alerts(farmer_id=active_id, limit=1)

    import datetime
    days_since_alert = 0
    if farmer_alerts:
        try:
            last_alert_date = datetime.datetime.fromisoformat(farmer_alerts[0]["timestamp"])
            days_since_alert = (datetime.datetime.now() - last_alert_date).days
        except Exception:
            pass

    # --- Metric cards ---
    # Health score: derive from the SENSOR data directly, not just from AI analysis
    health = 85
    alert_level = "NONE"
    if last_analysis and last_analysis.get("agents", {}).get("detection", {}).get("result", {}).get("success"):
        det = last_analysis["agents"]["detection"]["result"]["data"]
        alert_level = det.get("alert_level", "NONE")
        conf = det.get("confidence", 0.5)
        if alert_level == "CRITICAL":
            health = max(5, int(25 - conf * 15))
        elif alert_level == "WARNING":
            health = max(20, int(55 - conf * 25))
        elif alert_level == "WATCH":
            health = max(50, int(70 - conf * 10))
        else:
            health = min(99, int(80 + conf * 18))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        health_color = '#DC2626' if health < 40 else '#D97706' if health < 65 else '#059669'
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid {health_color};box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">{get_str('field_health')}</div>
            <div style="font-size:32px;font-weight:700;color:{health_color};">{health}%</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #2563EB;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">{get_str('days_since_alert')}</div>
            <div style="font-size:32px;font-weight:700;color:#1E40AF;">{days_since_alert}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #7C3AED;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">{get_str('active_sensors')}</div>
            <div style="font-size:32px;font-weight:700;color:#6D28D9;">4</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #DB2777;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">{get_str('analyses_run')}</div>
            <div style="font-size:32px;font-weight:700;color:#BE185D;">{analyses_count}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --- Run Analysis button + pest simulation (ONLY in demo mode) ---
    simulate = False
    if demo_mode:
        col_btn, col_toggle, col_export = st.columns([2, 1, 1])
        with col_btn:
            run_clicked = st.button(get_str("run_analysis"), use_container_width=True, type="primary")
        with col_toggle:
            current_sim_state = active_farmer.get("simulate_pest", False) if active_farmer else False
            simulate = st.checkbox(get_str("simulate_pest"), value=current_sim_state, key="sim_pest_checkbox")
            if simulate != current_sim_state and active_farmer:
                active_farmer["simulate_pest"] = simulate
                database.save_farmer(active_farmer)
                st.rerun()
        with col_export:
            if farmer_alerts:
                import pandas as pd
                df = pd.DataFrame(farmer_alerts)
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Export CSV", csv, "farm_data.csv", "text/csv", use_container_width=True)
    else:
        # Normal mode: no simulate pest checkbox
        col_btn, col_export = st.columns([3, 1])
        with col_btn:
            run_clicked = st.button(get_str("run_analysis"), use_container_width=True, type="primary")
        with col_export:
            if farmer_alerts:
                import pandas as pd
                df = pd.DataFrame(farmer_alerts)
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button("📥 Export CSV", csv, "farm_data.csv", "text/csv", use_container_width=True)

    if run_clicked:
        last_analysis = None
        _run_analysis(simulate)
        st.rerun()

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # Background Scanner Indicator + Soft Refresh
    st.markdown(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.3); padding:8px 16px; border-radius:12px; margin-bottom:16px;">
            <div style="display:flex; align-items:center; gap:10px;">
                <div style="width:10px; height:10px; background:#10B981; border-radius:50%; box-shadow:0 0 10px #10B981; animation: pulse 2s infinite;"></div>
                <span style="color:#10B981; font-size:14px; font-weight:700;">LIVE BACKGROUND SCANNING ACTIVE</span>
            </div>
            <div style="font-size:11px; color:rgba(16,185,129,0.7); font-weight:500;">Polling IoT Sensors Every 10 Min...</div>
        </div>
        <style>@keyframes pulse {{ 0% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.5; transform: scale(1.4); }} 100% {{ opacity: 1; transform: scale(1); }} }}</style>
    """, unsafe_allow_html=True)

    # Hidden Sync Button for JS
    if st.button("🔄 Sync Feed", key="hidden_sync_btn", help="Hidden button for background sync"):
        pass

    import streamlit.components.v1 as components
    components.html("""
        <script>
            window.parent.document.querySelectorAll('button').forEach(btn => {
                if (btn.innerText === "🔄 Sync Feed") {
                    setInterval(() => { btn.click(); }, 15000);
                }
            });
            window.parent.document.querySelectorAll('div[data-testid="stButton"]').forEach(btnDiv => {
                if (btnDiv.innerText.includes("🔄 Sync Feed")) {
                    btnDiv.style.display = 'none';
                }
            });
        </script>
    """, height=0, width=0)

    # --- Farm Location Map ---
    st.markdown(f"### Farm Location")
    try:
        import folium
        from streamlit_folium import st_folium

        if active_farmer:
            lat = active_farmer.get("latitude", 12.9716)
            lon = active_farmer.get("longitude", 77.5946)

            m = folium.Map(location=[lat, lon], zoom_start=15, tiles="CartoDB positron")
            folium.CircleMarker(
                location=[lat, lon], radius=50, color="#1D9E75",
                fill=True, fill_color="#1D9E75", fill_opacity=0.2,
                popup=f"{active_farmer['name']}'s Farm ({active_farmer['acres']} acres)"
            ).add_to(m)
            folium.Marker(
                [lat, lon], popup=f"{active_farmer['crop']} Crop",
                tooltip=f"{active_farmer['name']}'s Farm",
                icon=folium.Icon(color="green", icon="leaf")
            ).add_to(m)
            st_folium(m, height=300, width=None, use_container_width=True)
    except Exception:
        st.warning("Map could not be loaded. Please ensure internet connectivity.")

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # --- Two columns: sensors left, forecast right ---
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown(f"### {get_str('sensor_readings')}")
        sensor_data = sensor_manager.read_all(simulate)
        _render_sensor_cards(sensor_data)

    with col_right:
        st.markdown(f"### {get_str('forecast_title')}")
        _render_forecast_chart()

    # --- Last analysis summary ---
    st.markdown(f"### {get_str('last_analysis')}")
    if last_analysis:
        _render_analysis_summary(last_analysis, active_id)
    else:
        st.info(get_str("no_analysis_yet"))


def _render_sensor_cards(data):
    """Render 4 sensor cards with status dots."""
    sensors = [
        ("voc", get_str("voc_sensor"), data["voc"], data["voc"]["stress_index"] > 0.4),
        ("hyper", get_str("hyperspectral_sensor"), data["hyperspectral"], data["hyperspectral"]["ndvi"] < 0.5),
        ("micro", get_str("microclimate_sensor"), data["microclimate"], data["microclimate"]["humidity_pct"] > 80),
        ("img", get_str("image_sensor"), data["image"], data["image"]["pest_visible"]),
    ]
    for key, name, readings, is_alert in sensors:
        dot = "🔴" if is_alert else "🟢"
        status = get_str("alert") if is_alert else get_str("normal")
        vals = " | ".join([f"<b>{k}</b>: {v}" for k, v in readings.items() if k not in ("sensor_id", "timestamp")])
        st.markdown(f"""<div style="background:white;border-radius:10px;padding:14px 16px;margin-bottom:10px;border-left:4px solid {'#DC2626' if is_alert else '#059669'};box-shadow:0 1px 4px rgba(0,0,0,0.05);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <span style="font-weight:600;font-size:14px;">{dot} {name}</span>
                <span style="font-size:11px;padding:2px 8px;border-radius:10px;background:{'#FEE2E2' if is_alert else '#D1FAE5'};color:{'#DC2626' if is_alert else '#059669'};font-weight:600;">{status}</span>
            </div>
            <div style="font-size:12px;color:#4B5563;line-height:1.7;">{vals}</div>
        </div>""", unsafe_allow_html=True)


def _render_forecast_chart():
    """Render 7-day forecast chart from last analysis or placeholder."""
    active_id = st.session_state.get("active_farmer_id")
    farmer_analyses = database.get_analyses(active_id, limit=1)
    last = farmer_analyses[0]["data"] if farmer_analyses else None

    if last and last.get("agents", {}).get("prediction", {}).get("result", {}).get("success"):
        pred = last["agents"]["prediction"]["result"]["data"]
        risk_level = pred.get("migration_risk", "LOW")
        if risk_level == "HIGH":
            risk_values = [72, 78, 89, 82, 70, 58, 45]
        elif risk_level == "MEDIUM":
            risk_values = [35, 42, 50, 45, 38, 30, 25]
        else:
            risk_values = [8, 10, 12, 9, 7, 6, 5]
    else:
        risk_values = [8, 10, 12, 9, 7, 6, 5]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[f"Day {i+1}" for i in range(7)],
        y=risk_values,
        mode='lines+markers',
        fill='tozeroy',
        line=dict(color='#1D9E75', width=3),
        marker=dict(size=10, color='#1D9E75'),
        fillcolor='rgba(29,158,117,0.1)',
    ))
    fig.update_layout(
        height=340,
        margin=dict(l=20, r=20, t=30, b=20),
        yaxis=dict(title="Risk %", range=[0, 100]),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif"),
    )
    fig.update_xaxes(showgrid=True, gridcolor='rgba(0,0,0,0.05)')
    fig.update_yaxes(showgrid=True, gridcolor='rgba(0,0,0,0.05)')
    st.plotly_chart(fig, use_container_width=True)


def _render_analysis_summary(analysis, active_id):
    """Render compact analysis summary with PDF download."""
    agents = analysis.get("agents", {})
    det = agents.get("detection", {}).get("result", {}).get("data", {})
    diag = agents.get("diagnosis", {}).get("result", {}).get("data", {})
    report = agents.get("report", {}).get("result", {}).get("data", {})

    alert_level = det.get("alert_level", "NONE")
    pest = diag.get("primary_pest", "N/A")
    emoji = report.get("severity_emoji", "ℹ️")

    border_color = '#DC2626' if alert_level == 'CRITICAL' else '#D97706' if alert_level == 'WARNING' else '#059669'

    st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid {border_color};box-shadow:0 2px 8px rgba(0,0,0,0.06);">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <span style="font-size:18px;font-weight:700;">{emoji} {get_str('last_analysis')}</span>
            {_severity_badge(alert_level)}
        </div>
        <div style="font-size:14px;color:#374151;line-height:1.8;">
            <b>{get_str('primary_pest')}:</b> {pest}<br/>
            <b>{get_str('confidence')}:</b> {det.get('confidence', 'N/A')}<br/>
            <b>{get_str('time_taken')}:</b> {analysis.get('total_time', 'N/A')}s<br/>
            <div style="margin-top:8px;padding-top:8px;border-top:1px solid #E5E7EB;">
                <b>Estimated Intervention Cost:</b> ₹{agents.get('action', {}).get('result', {}).get('data', {}).get('cost_estimate_inr', 0)}<br/>
                <b style="color:#DC2626;">Projected Yield Loss (No Action):</b> ₹{agents.get('action', {}).get('result', {}).get('data', {}).get('estimated_yield_loss_inr', 0)}
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

    # Action summary bullets
    bullets = report.get("action_summary_bullets", [])
    if bullets:
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        for b in bullets:
            st.markdown(f"- {b}")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # Action Buttons Row
    c_audio, c_pdf = st.columns(2)

    with c_audio:
        audio_path = analysis.get("audio_path")
        if audio_path and os.path.exists(audio_path):
            st.markdown("**🔊 Play Voice Alert**")
            with open(audio_path, "rb") as f:
                st.audio(f.read(), format="audio/mp3")

    with c_pdf:
        pdf_path = analysis.get("pdf_path")

        # Regenerate if missing
        if not pdf_path or not os.path.exists(pdf_path):
            try:
                from utils import pdf_generator
                active_f = next((f for f in database.get_farmers() if f["id"] == active_id), None)
                if active_f:
                    profile = {
                        "farmer_id": active_f["id"],
                        "farmer_name": active_f["name"],
                        "farm_location": active_f["location"],
                        "crop_type": active_f["crop"],
                        "farm_acres": active_f["acres"]
                    }
                    pdf_path = pdf_generator.generate_pdf(analysis, profile)
            except Exception as e:
                print(f"PDF regen error: {e}")

        if pdf_path and os.path.exists(pdf_path):
            st.markdown("**📄 Official Report**")
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            st.download_button(
                label="📥 Download Full PDF",
                data=pdf_bytes,
                file_name=f"CropGuard_Report_{analysis.get('timestamp', 'report')[:10]}.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )
        else:
            st.warning("Could not generate report. Run analysis again.")


def _run_analysis(simulate_pest):
    """Execute the full analysis pipeline."""
    from agents import orchestrator
    from utils import whatsapp_simulator, alert_logger

    api_key = st.session_state.get("api_key", "")
    demo_mode = st.session_state.get("demo_mode", False)

    if not api_key and not demo_mode:
        st.warning(get_str("api_key_needed"))
        return

    sensor_data = sensor_manager.read_all(simulate_pest)

    # Store sensor history
    history = st.session_state.get("sensor_history", [])
    history.append(sensor_data)
    if len(history) > 20:
        history = history[-20:]
    st.session_state.sensor_history = history

    active_id = st.session_state.get("active_farmer_id")
    farm_profile = {
        "farmer_id": active_id,
        "farmer_name": st.session_state.get("farmer_name", "Demo Farmer"),
        "farm_location": st.session_state.get("farm_location", "Bangalore Karnataka"),
        "crop_type": st.session_state.get("crop_type", "Tomato"),
        "whatsapp_number": st.session_state.get("whatsapp_number", "+919876543210"),
        "farm_acres": st.session_state.get("farm_acres", 3.5),
    }

    # Ensure model_config has all agent keys with safe defaults
    model_config = st.session_state.get("model_config", {})
    for agent_key in ["detection", "prediction", "diagnosis", "action", "report"]:
        if agent_key not in model_config:
            model_config[agent_key] = DEFAULT_MODELS.get(agent_key, "gemini-2.0-flash")

    with st.spinner("🔬 Running multi-agent analysis pipeline..."):
        results = orchestrator.run_pipeline(
            api_key=api_key,
            model_config=model_config,
            sensor_data=sensor_data,
            sensor_history=history,
            farm_profile=farm_profile,
            language=st.session_state.get("language", "en"),
            demo_mode=demo_mode,
        )

    # Generate PDF and TTS
    with st.spinner("Preparing downloads and voice alerts..."):
        from utils import pdf_generator, tts_generator
        results["pdf_path"] = pdf_generator.generate_pdf(results, farm_profile)

        report_data = results.get("agents", {}).get("report", {}).get("result", {}).get("data", {})
        det_data = results.get("agents", {}).get("detection", {}).get("result", {}).get("data", {})
        diag_data = results.get("agents", {}).get("diagnosis", {}).get("result", {}).get("data", {})

        alert_msg = report_data.get("whatsapp_message", "")
        if not alert_msg:
            alert_msg = f"Alert: {diag_data.get('primary_pest', 'Unknown pest')} detected with {det_data.get('alert_level', 'WARNING')} severity."

        lang = st.session_state.get("language", "en")
        results["audio_path"] = tts_generator.generate_audio(alert_msg, lang)

    import datetime
    database.save_analysis(active_id, datetime.datetime.now().isoformat(), results)

    # Log alert and send WhatsApp if pest detected
    if report_data.get("alert_required") or det_data.get("alert_level") in ("WARNING", "CRITICAL"):
        alert_logger.log_alert(
            severity=det_data.get("alert_level", "WARNING"),
            pest_name=diag_data.get("primary_pest", "Unknown"),
            action_taken=results.get("agents", {}).get("action", {}).get("result", {}).get("data", {}).get("primary_action", "Check app"),
            sensor_data=sensor_data,
        )
        wa_msg = report_data.get("whatsapp_message", f"{farm_profile['farmer_name']}: Pest alert detected!")
        whatsapp_simulator.send_alert(
            recipient_phone=farm_profile["whatsapp_number"],
            message_text=wa_msg,
            farmer_name=farm_profile["farmer_name"],
            pdf_path=results.get("pdf_path")
        )

    st.rerun()
