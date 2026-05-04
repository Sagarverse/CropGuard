"""Sensor Monitor page - 2x2 grid with live readings, stress slider, history chart."""
import streamlit as st
import plotly.graph_objects as go
from config import get_str
from sensors import sensor_manager


def render():
    st.markdown(f"### {get_str('sensor_monitor')}")

    # Stress slider
    stress_labels = [get_str("stress_none"), get_str("stress_mild"), get_str("stress_severe")]
    stress_val = st.select_slider(get_str("stress_level"), options=[0, 1, 2], format_func=lambda x: stress_labels[x], value=0)
    simulate = stress_val > 0

    # Read sensors
    data = sensor_manager.read_all(simulate_pest_event=simulate)

    # If severe, read with full pest mode for more dramatic values
    if stress_val == 2:
        data = sensor_manager.read_all(simulate_pest_event=True)

    # Store in history
    history = st.session_state.get("sensor_history", [])
    history.append(data)
    if len(history) > 20:
        history = history[-20:]
    st.session_state.sensor_history = history

    # 2x2 sensor grid
    row1_l, row1_r = st.columns(2)
    row2_l, row2_r = st.columns(2)

    with row1_l:
        _sensor_card(get_str("voc_sensor"), data["voc"], data["voc"]["stress_index"] > 0.4)
    with row1_r:
        _sensor_card(get_str("hyperspectral_sensor"), data["hyperspectral"], data["hyperspectral"]["ndvi"] < 0.5)
    with row2_l:
        _sensor_card(get_str("microclimate_sensor"), data["microclimate"], data["microclimate"]["humidity_pct"] > 80)
    with row2_r:
        _sensor_card(get_str("image_sensor"), data["image"], data["image"]["pest_visible"])

    # Field stress
    stress = data["field_stress_score"]
    alert_req = data["alert_required"]
    st.markdown(f"""<div style="background:white;border-radius:12px;padding:16px 20px;margin-top:16px;border-left:4px solid {'#DC2626' if alert_req else '#059669'};box-shadow:0 2px 6px rgba(0,0,0,0.06);">
        <span style="font-weight:700;font-size:16px;">{get_str('field_stress')}: </span>
        <span style="font-size:24px;font-weight:800;color:{'#DC2626' if stress > 65 else '#D97706' if stress > 40 else '#059669'};">{stress}</span>
        <span style="font-size:14px;color:#6B7280;">/100</span>
        {"&nbsp;&nbsp;🔴 " + get_str('alert_required') if alert_req else "&nbsp;&nbsp;🟢 " + get_str('normal')}
    </div>""", unsafe_allow_html=True)

    # History chart
    st.markdown(f"### {get_str('sensor_history')}")
    if len(history) > 1:
        _render_history_chart(history)
    else:
        st.info("Collecting sensor data... readings will appear here.")


def _sensor_card(name, readings, is_alert):
    """Render a sensor card with all readings."""
    dot = "🔴" if is_alert else "🟢"
    status = get_str("alert") if is_alert else get_str("normal")
    border = "#DC2626" if is_alert else "#059669"

    rows_html = ""
    for k, v in readings.items():
        if k in ("sensor_id", "timestamp"):
            continue
        rows_html += f'<div style="display:flex;justify-content:space-between;padding:3px 0;"><span style="color:#6B7280;font-size:12px;">{k}</span><span style="font-weight:600;font-size:12px;">{v}</span></div>'

    ts = readings.get("timestamp", "")[:19]
    st.markdown(f"""<div style="background:white;border-radius:12px;padding:16px;border-left:4px solid {border};box-shadow:0 2px 6px rgba(0,0,0,0.06);margin-bottom:12px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:700;font-size:15px;">{dot} {name}</span>
            <span style="font-size:11px;padding:2px 10px;border-radius:12px;background:{'#FEE2E2' if is_alert else '#D1FAE5'};color:{border};font-weight:700;">{status}</span>
        </div>
        {rows_html}
        <div style="font-size:10px;color:#9CA3AF;margin-top:8px;">{get_str('last_updated')}: {ts}</div>
    </div>""", unsafe_allow_html=True)


def _render_history_chart(history):
    """Render line chart of sensor history."""
    fig = go.Figure()
    stress_vals = [h["field_stress_score"] for h in history]
    ndvi_vals = [h["hyperspectral"]["ndvi"] * 100 for h in history]
    voc_vals = [min(h["voc"]["stress_index"] * 100, 100) for h in history]
    x = list(range(1, len(history) + 1))

    fig.add_trace(go.Scatter(x=x, y=stress_vals, name="Field Stress", line=dict(color="#DC2626", width=2), mode="lines+markers"))
    fig.add_trace(go.Scatter(x=x, y=ndvi_vals, name="NDVI (×100)", line=dict(color="#059669", width=2), mode="lines+markers"))
    fig.add_trace(go.Scatter(x=x, y=voc_vals, name="VOC Stress", line=dict(color="#D97706", width=2), mode="lines+markers"))

    fig.update_layout(height=300, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(family="Inter, sans-serif"), legend=dict(orientation="h", y=-0.15))
    fig.update_xaxes(title="Reading #", showgrid=True, gridcolor='rgba(0,0,0,0.05)')
    fig.update_yaxes(showgrid=True, gridcolor='rgba(0,0,0,0.05)')
    st.plotly_chart(fig, use_container_width=True)
