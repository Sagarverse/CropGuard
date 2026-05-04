"""Super Admin Regional Analytics Dashboard."""
import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import database

def render():
    st.markdown("### 🌍 Regional Analytics (Super Admin)")
    
    farmers = st.session_state.get("farmers", [])
    if not farmers:
        st.info("No farmers registered in the system yet.")
        return

    # Gather aggregated data
    total_acres = sum(f.get("acres", 0) for f in farmers)
    
    # Fetch latest alerts for each farmer to determine status
    all_alerts = []
    farmer_status = {} # farmer_id -> {"status": "NONE", "pest": None}
    
    for f in farmers:
        farmer_status[f["id"]] = {"status": "NONE", "pest": None}
        alerts = database.get_alerts(f["id"], limit=10)
        if alerts:
            latest = alerts[0]
            farmer_status[f["id"]] = {
                "status": latest["severity"],
                "pest": latest["pest_name"]
            }
            all_alerts.extend(alerts)

    # Calculate macro metrics
    critical_count = sum(1 for v in farmer_status.values() if v["status"] == "CRITICAL")
    warning_count = sum(1 for v in farmer_status.values() if v["status"] == "WARNING")
    
    # Find most prevalent pest
    pest_counts = {}
    for a in all_alerts:
        pest = a.get("pest_name", "Unknown")
        pest_counts[pest] = pest_counts.get(pest, 0) + 1
        
    top_pest = max(pest_counts, key=pest_counts.get) if pest_counts else "None Detected"

    # --- Metrics Row ---
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #2563EB;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">Total Network</div>
            <div style="font-size:32px;font-weight:700;color:#1E40AF;">{len(farmers)} <span style="font-size:14px;color:#6B7280;">farms</span></div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #059669;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">Monitored Area</div>
            <div style="font-size:32px;font-weight:700;color:#065F46;">{total_acres:.1f} <span style="font-size:14px;color:#6B7280;">acres</span></div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #DC2626;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">Active Outbreaks</div>
            <div style="font-size:32px;font-weight:700;color:#991B1B;">{critical_count + warning_count}</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div style="background:white;border-radius:12px;padding:20px;border-left:4px solid #7C3AED;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
            <div style="color:#6B7280;font-size:13px;font-weight:500;">Top Regional Threat</div>
            <div style="font-size:18px;font-weight:700;color:#5B21B6;margin-top:10px;">{top_pest}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --- Regional Map ---
    st.markdown("#### 📍 Network Outbreak Map")
    st.markdown("<p style='color:#6B7280;font-size:14px;'>Real-time geospatial view of all registered farms and their current threat levels.</p>", unsafe_allow_html=True)
    
    # Calculate center of map based on average lat/lon
    avg_lat = sum(f.get("latitude", 12.9716) for f in farmers) / len(farmers)
    avg_lon = sum(f.get("longitude", 77.5946) for f in farmers) / len(farmers)
    
    m = folium.Map(location=[avg_lat, avg_lon], zoom_start=6 if len(farmers) > 1 else 12, tiles="CartoDB positron")
    
    for f in farmers:
        lat = f.get("latitude", 12.9716)
        lon = f.get("longitude", 77.5946)
        status = farmer_status[f["id"]]["status"]
        
        # Color logic based on status
        if status == "CRITICAL":
            color = "red"
            icon_type = "exclamation-circle"
        elif status == "WARNING":
            color = "orange"
            icon_type = "exclamation-triangle"
        else:
            color = "green"
            icon_type = "leaf"
            
        folium.CircleMarker(
            location=[lat, lon],
            radius=15 + (f.get("acres", 1) * 2), # Size based on acres
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.3,
            weight=1
        ).add_to(m)
        
        popup_html = f"<b>{f['name']}</b><br>Crop: {f['crop']}<br>Acres: {f['acres']}<br>Status: {status}"
        if farmer_status[f["id"]]["pest"]:
            popup_html += f"<br>Threat: {farmer_status[f['id']]['pest']}"
            
        folium.Marker(
            [lat, lon],
            popup=popup_html,
            tooltip=f"{f['name']} ({f['crop']})",
            icon=folium.Icon(color=color, icon=icon_type, prefix='fa')
        ).add_to(m)
        
    st_folium(m, height=400, width=None, use_container_width=True)
    
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    
    # --- Analytics Charts ---
    c_left, c_right = st.columns(2)
    
    with c_left:
        st.markdown("#### Crop Distribution")
        crop_data = pd.DataFrame([{"Crop": f["crop"], "Acres": f.get("acres", 0)} for f in farmers])
        if not crop_data.empty:
            crop_summary = crop_data.groupby("Crop").sum().reset_index()
            fig = px.pie(crop_summary, values='Acres', names='Crop', hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
            fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=300, showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
            
    with c_right:
        st.markdown("#### Pest Threat Distribution")
        if pest_counts:
            pest_df = pd.DataFrame(list(pest_counts.items()), columns=["Pest", "Incidents"]).sort_values("Incidents", ascending=False)
            fig2 = px.bar(pest_df, x="Pest", y="Incidents", color="Pest", color_discrete_sequence=px.colors.sequential.YlOrRd[::-1])
            fig2.update_layout(margin=dict(t=0, b=0, l=0, r=0), height=300, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No pest incident data available yet.")
