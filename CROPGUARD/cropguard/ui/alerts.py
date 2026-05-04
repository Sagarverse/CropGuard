"""Alerts & WhatsApp page - alert table, chat bubbles, statistics."""
import streamlit as st
import pandas as pd
from config import get_str
from utils import whatsapp_simulator, alert_logger


def render():
    st.markdown(f"### {get_str('alerts_whatsapp')}")

    # --- Alert Statistics ---
    st.markdown(f"#### {get_str('alert_stats')}")
    stats = alert_logger.get_stats()
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div style="background:white;border-radius:10px;padding:16px;text-align:center;border-left:4px solid #2563EB;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
            <div style="font-size:28px;font-weight:800;color:#1E40AF;">{stats['total']}</div>
            <div style="font-size:12px;color:#6B7280;">{get_str('total_alerts')}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div style="background:white;border-radius:10px;padding:16px;text-align:center;border-left:4px solid #DC2626;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
            <div style="font-size:28px;font-weight:800;color:#DC2626;">{stats['critical']}</div>
            <div style="font-size:12px;color:#6B7280;">{get_str('critical_alerts')}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div style="background:white;border-radius:10px;padding:16px;text-align:center;border-left:4px solid #D97706;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
            <div style="font-size:28px;font-weight:800;color:#D97706;">{stats['warning']}</div>
            <div style="font-size:12px;color:#6B7280;">{get_str('warning_alerts')}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div style="background:white;border-radius:10px;padding:16px;text-align:center;border-left:4px solid #2563EB;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
            <div style="font-size:28px;font-weight:800;color:#2563EB;">{stats['watch']}</div>
            <div style="font-size:12px;color:#6B7280;">{get_str('watch_alerts')}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --- Alert History Table ---
    st.markdown(f"#### {get_str('alert_history')}")
    history = alert_logger.get_history()
    if history:
        rows = []
        for a in reversed(history):
            sev = a["severity"]
            color = {"CRITICAL": "#DC2626", "WARNING": "#D97706", "WATCH": "#2563EB"}.get(sev, "#059669")
            rows.append({
                get_str("timestamp"): a["timestamp"],
                get_str("severity"): sev,
                get_str("pest_name"): a["pest_name"],
                get_str("action_taken"): a["action_taken"][:60] + "..." if len(a.get("action_taken", "")) > 60 else a.get("action_taken", ""),
            })
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info(get_str("no_alerts"))

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --- WhatsApp Chat ---
    st.markdown(f"#### {get_str('whatsapp_chat')}")

    # Actions row
    wa_log = whatsapp_simulator.get_log()
    c_resend, c_clear = st.columns([1, 1])
    
    with c_resend:
        if wa_log:
            if st.button(get_str("resend_alert"), use_container_width=True):
                last = wa_log[-1]
                whatsapp_simulator.send_alert(last["recipient_phone"], last["message_text"], last["farmer_name"])
                st.rerun()
                
    with c_clear:
        if history or wa_log:
            if st.button("🗑️ Clear All History", use_container_width=True, type="secondary"):
                import database
                active_id = st.session_state.get("active_farmer_id")
                database.clear_alerts(active_id)
                whatsapp_simulator.clear_log()
                st.success("History cleared!")
                st.rerun()

    if wa_log:
        # WhatsApp header
        st.markdown("""<div style="background:#075E54;border-radius:12px 12px 0 0;padding:12px 16px;color:white;display:flex;align-items:center;gap:10px;">
            <span style="font-size:20px;">📱</span>
            <div>
                <div style="font-weight:600;font-size:14px;">CropGuard Alerts</div>
                <div style="font-size:11px;opacity:0.8;">WhatsApp Simulation</div>
            </div>
        </div>""", unsafe_allow_html=True)

        # Chat area
        st.markdown('<div style="background:#ECE5DD;border-radius:0 0 12px 12px;padding:16px;min-height:200px;">', unsafe_allow_html=True)
        for entry in wa_log:
            st.markdown(whatsapp_simulator.render_chat_bubble(entry), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info(get_str("no_whatsapp"))
