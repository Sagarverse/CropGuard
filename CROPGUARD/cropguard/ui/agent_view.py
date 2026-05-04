"""Agent Analysis page - pipeline visualization, agent cards with results."""
import streamlit as st
import time
from config import get_str
from sensors import sensor_manager
from agents import orchestrator
from utils import whatsapp_simulator, alert_logger


AGENT_COLORS = {
    "detection": "#2563EB",
    "prediction": "#7C3AED",
    "diagnosis": "#DB2777",
    "action": "#D97706",
    "report": "#059669",
}

AGENT_KEYS = ["detection", "prediction", "diagnosis", "action", "report"]


def render():
    st.markdown(f"### {get_str('agent_analysis')}")

    # Run button
    run_clicked = st.button(get_str("run_analysis"), use_container_width=True, type="primary")

    if run_clicked:
        _execute_pipeline()

    # Show last analysis results
    import database
    active_id = st.session_state.get("active_farmer_id")
    farmer_analyses = database.get_analyses(active_id, limit=1)
    last = farmer_analyses[0]["data"] if farmer_analyses else None
    
    if last:
        _render_pipeline_viz(last)
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        _render_agent_cards(last)
    else:
        st.info(get_str("no_analysis_yet"))


def _render_pipeline_viz(analysis):
    """Render horizontal pipeline visualization."""
    st.markdown(f"#### {get_str('pipeline_title')}")
    agents = analysis.get("agents", {})
    names = [get_str(f"{k}_agent") for k in AGENT_KEYS]

    boxes = ""
    for i, key in enumerate(AGENT_KEYS):
        agent = agents.get(key, {})
        status = agent.get("status", "pending")
        if status == "completed":
            bg, border, text_color = "#D1FAE5", "#059669", "#065F46"
            icon = "✅"
        elif status == "failed":
            bg, border, text_color = "#FEE2E2", "#DC2626", "#991B1B"
            icon = "❌"
        elif status == "running":
            bg, border, text_color = "#FEF3C7", "#D97706", "#92400E"
            icon = "⏳"
        else:
            bg, border, text_color = "#F3F4F6", "#9CA3AF", "#6B7280"
            icon = "⬜"

        arrow = " → " if i < 4 else ""
        boxes += f'<span style="background:{bg};border:2px solid {border};color:{text_color};padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;display:inline-block;">{icon} {names[i]}</span>'
        if arrow:
            boxes += '<span style="color:#9CA3AF;font-size:18px;margin:0 4px;">→</span>'

    st.markdown(f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:4px;padding:12px;background:white;border-radius:12px;box-shadow:0 2px 6px rgba(0,0,0,0.05);">{boxes}</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="text-align:right;font-size:12px;color:#6B7280;margin-top:4px;">{get_str("time_taken")}: {analysis.get("total_time", "N/A")}s</div>', unsafe_allow_html=True)


def _render_agent_cards(analysis):
    """Render detailed cards for each agent with their results."""
    agents = analysis.get("agents", {})

    for key in AGENT_KEYS:
        agent = agents.get(key, {})
        name = agent.get("name", get_str(f"{key}_agent"))
        model = agent.get("model", "N/A")
        status = agent.get("status", "pending")
        elapsed = agent.get("time_seconds", 0)
        result = agent.get("result", {})
        color = AGENT_COLORS[key]

        if status == "completed":
            border, status_badge = "#059669", f'<span style="background:#D1FAE5;color:#059669;padding:2px 10px;border-radius:10px;font-size:11px;font-weight:700;">✅ {get_str("completed")}</span>'
        elif status == "failed":
            border, status_badge = "#DC2626", f'<span style="background:#FEE2E2;color:#DC2626;padding:2px 10px;border-radius:10px;font-size:11px;font-weight:700;">❌ {get_str("failed")}</span>'
        else:
            border, status_badge = "#9CA3AF", f'<span style="background:#F3F4F6;color:#6B7280;padding:2px 10px;border-radius:10px;font-size:11px;font-weight:700;">{get_str("pending")}</span>'

        st.markdown(f"""<div style="background:white;border-radius:12px;padding:16px 20px;margin-bottom:12px;border-left:4px solid {border};box-shadow:0 2px 6px rgba(0,0,0,0.06);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
                <div>
                    <span style="font-weight:700;font-size:16px;">{name}</span>
                    <span style="background:{color}15;color:{color};padding:2px 8px;border-radius:10px;font-size:11px;margin-left:8px;font-weight:600;">{get_str(f'{key}_desc')[:30]}</span>
                </div>
                <div style="display:flex;gap:8px;align-items:center;">
                    <span style="background:#F3F4F6;color:#4B5563;padding:2px 8px;border-radius:8px;font-size:10px;font-weight:600;font-family:monospace;">{model}</span>
                    {status_badge}
                </div>
            </div>
            <div style="font-size:11px;color:#9CA3AF;">{get_str('time_taken')}: {elapsed}s</div>
        </div>""", unsafe_allow_html=True)

        # Show result data as readable cards
        if result.get("success") and result.get("data"):
            _render_result_data(key, result["data"])
        elif not result.get("success") and result.get("error"):
            st.error(f"{get_str('agent_error')}: {result['error']}")


def _render_result_data(agent_key, data):
    """Render agent result as readable formatted content."""
    if agent_key == "detection":
        cols = st.columns(3)
        with cols[0]:
            _kv_card(get_str("alert_level"), data.get("alert_level", "N/A"), _severity_color(data.get("alert_level")))
        with cols[1]:
            _kv_card(get_str("confidence"), f"{data.get('confidence', 0):.0%}", "#2563EB")
        with cols[2]:
            _kv_card(get_str("anomalies"), str(len(data.get("anomalies_detected", []))), "#7C3AED")

        anomalies = data.get("anomalies_detected", [])
        if anomalies:
            with st.expander("🔍 Details"):
                for a in anomalies:
                    st.markdown(f"- {a}")
                st.markdown(f"**VOC:** {data.get('voc_analysis', 'N/A')[:200]}")
                st.markdown(f"**Visual:** {data.get('visual_analysis', 'N/A')[:200]}")

    elif agent_key == "prediction":
        cols = st.columns(3)
        with cols[0]:
            _kv_card(get_str("migration_risk"), data.get("migration_risk", "N/A"), _severity_color(data.get("migration_risk")))
        with cols[1]:
            _kv_card(get_str("peak_risk_day"), f"Day {data.get('peak_risk_day', '?')}", "#D97706")
        with cols[2]:
            _kv_card("Area (acres)", str(data.get("affected_area_estimate_acres", "N/A")), "#7C3AED")

        forecast = data.get("forecast_by_day", [])
        if forecast:
            with st.expander("📅 7-Day Forecast"):
                for f in forecast:
                    st.markdown(f"- {f}")

    elif agent_key == "diagnosis":
        cols = st.columns(3)
        with cols[0]:
            _kv_card(get_str("primary_pest"), str(data.get("primary_pest", "N/A"))[:25], "#DB2777")
        with cols[1]:
            _kv_card(get_str("severity_label"), data.get("severity", "N/A"), _severity_color(data.get("severity")))
        with cols[2]:
            _kv_card("Threshold Breached", "Yes ⚠️" if data.get("economic_threshold_breached") else "No ✅", "#DC2626" if data.get("economic_threshold_breached") else "#059669")

        with st.expander("🔬 Details"):
            st.markdown(f"**Scientific Name:** {data.get('scientific_name', 'N/A')}")
            st.markdown(f"**Damage Type:** {data.get('damage_type', 'N/A')}")
            st.markdown(f"**Life Stage:** {data.get('life_stage', 'N/A')}")

    elif agent_key == "action":
        cols = st.columns(3)
        with cols[0]:
            _kv_card(get_str("urgency"), data.get("urgency", "N/A"), "#DC2626" if data.get("urgency") == "IMMEDIATE" else "#D97706")
        with cols[1]:
            _kv_card(get_str("cost_estimate"), f"₹{data.get('cost_estimate_inr', 0):,.0f}", "#059669")
        with cols[2]:
            _kv_card("Effectiveness", str(data.get("expected_effectiveness", "N/A"))[:25], "#2563EB")

        with st.expander("📋 Action Plan"):
            st.markdown(f"**Primary Action:** {data.get('primary_action', 'N/A')}")
            spray = data.get("spray_recommendation", {})
            if spray:
                st.markdown(f"**Spray:** {spray.get('pesticide_name', 'N/A')} @ {spray.get('concentration', 'N/A')}")
            bio = data.get("biological_controls", [])
            if bio:
                st.markdown("**Biological Controls:**")
                for b in bio:
                    st.markdown(f"- {b}")
            donts = data.get("do_not_do", [])
            if donts:
                st.markdown("**⛔ Do NOT:**")
                for d in donts:
                    st.markdown(f"- {d}")

    elif agent_key == "report":
        lang = st.session_state.get("language", "en")
        wa_msg = data.get("whatsapp_message", "")
        if wa_msg:
            st.markdown(f"""<div style="background:#DCF8C6;border-radius:12px 12px 0 12px;padding:12px 16px;margin:8px 0;max-width:80%;margin-left:auto;box-shadow:0 1px 2px rgba(0,0,0,0.1);">
                <div style="font-size:13px;color:#303030;">{wa_msg}</div>
            </div>""", unsafe_allow_html=True)

        report_key = "full_report_hindi" if lang == "hi" else "full_report_english"
        report = data.get(report_key, data.get("full_report_english", ""))
        if report:
            with st.expander(f"📄 {get_str('full_report')}"):
                st.markdown(report)

        bullets = data.get("action_summary_bullets", [])
        if bullets:
            with st.expander(f"📌 {get_str('action_summary')}"):
                for b in bullets:
                    st.markdown(f"- {b}")


def _kv_card(label, value, color):
    st.markdown(f"""<div style="background:white;border-radius:8px;padding:10px 14px;border-left:3px solid {color};box-shadow:0 1px 3px rgba(0,0,0,0.05);">
        <div style="font-size:11px;color:#6B7280;font-weight:500;">{label}</div>
        <div style="font-size:16px;font-weight:700;color:{color};margin-top:2px;">{value}</div>
    </div>""", unsafe_allow_html=True)


def _severity_color(level):
    return {"CRITICAL": "#DC2626", "SEVERE": "#DC2626", "WARNING": "#D97706", "HIGH": "#DC2626", "MEDIUM": "#D97706", "MODERATE": "#D97706", "WATCH": "#2563EB", "LOW": "#059669", "MILD": "#059669", "NONE": "#059669"}.get(level, "#6B7280")


def _execute_pipeline():
    """Execute the analysis pipeline."""
    api_key = st.session_state.get("api_key", "")
    demo_mode = st.session_state.get("demo_mode", False)

    if not api_key and not demo_mode:
        st.warning(get_str("api_key_needed"))
        return

    simulate = st.session_state.get("simulate_pest", False)
    sensor_data = sensor_manager.read_all(simulate)

    history = st.session_state.get("sensor_history", [])
    history.append(sensor_data)
    if len(history) > 20:
        history = history[-20:]
    st.session_state.sensor_history = history

    farm_profile = {
        "farmer_name": st.session_state.get("farmer_name", "Demo Farmer"),
        "farm_location": st.session_state.get("farm_location", "Bangalore Karnataka"),
        "crop_type": st.session_state.get("crop_type", "Tomato"),
        "whatsapp_number": st.session_state.get("whatsapp_number", "+919876543210"),
        "farm_acres": st.session_state.get("farm_acres", 3.5),
    }

    with st.spinner("🔬 Running 5-agent analysis pipeline..."):
        results = orchestrator.run_pipeline(
            api_key=api_key,
            model_config=st.session_state.get("model_config", {}),
            sensor_data=sensor_data,
            sensor_history=history,
            farm_profile=farm_profile,
            language=st.session_state.get("language", "en"),
            demo_mode=demo_mode,
        )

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

    import database
    import datetime
    database.save_analysis(st.session_state.get("active_farmer_id"), datetime.datetime.now().isoformat(), results)

    count = st.session_state.get("analyses_run_count", 0) + 1
    st.session_state.analyses_run_count = count
    database.save_setting("analyses_run_count", count)

    # Log alert + WhatsApp if needed
    report_data = results.get("agents", {}).get("report", {}).get("result", {}).get("data", {})
    det_data = results.get("agents", {}).get("detection", {}).get("result", {}).get("data", {})
    diag_data = results.get("agents", {}).get("diagnosis", {}).get("result", {}).get("data", {})

    if report_data.get("alert_required") or det_data.get("alert_level") in ("WARNING", "CRITICAL"):
        alert_logger.log_alert(
            severity=det_data.get("alert_level", "WARNING"),
            pest_name=diag_data.get("primary_pest", "Unknown"),
            action_taken=results.get("agents", {}).get("action", {}).get("result", {}).get("data", {}).get("primary_action", "See app"),
            sensor_data=sensor_data,
        )
        wa_msg = report_data.get("whatsapp_message", f"{farm_profile['farmer_name']}: Pest alert!")
        whatsapp_simulator.send_alert(
            recipient_phone=farm_profile["whatsapp_number"], 
            message_text=wa_msg, 
            farmer_name=farm_profile["farmer_name"],
            pdf_path=results.get("pdf_path")
        )

    if results["pipeline_status"] == "completed":
        st.success(get_str("analysis_complete"))
    else:
        st.warning(get_str("analysis_failed"))

    st.rerun()
