# ===================================================================
# CropGuard — Multi-Agent AI Pest Detection System
# Unisys Innovation Program 17 Hackathon
# ===================================================================
# RUN INSTRUCTIONS:
#   1. cd cropguard
#   2. pip install -r requirements.txt
#   3. streamlit run app.py
#   4. Open browser at http://localhost:8501
#   5. Go to Settings → paste Gemini API key → Save
#      (Or enable Demo Mode for no-API demo)
#   6. Go to Dashboard → click Run Analysis
# ===================================================================

import streamlit as st
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import get_str, DEFAULT_MODELS

# --- Page Config ---
st.set_page_config(
    page_title="CropGuard — AI Pest Detection",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state():
    """Initialize all session state keys with defaults from database."""
    import database
    
    saved_farmers = database.get_farmers()
    if not saved_farmers:
        default_farmer = {
            "id": "1",
            "name": "Demo Farmer",
            "location": "Bangalore Karnataka",
            "crop": "Tomato",
            "phone": "+919876543210",
            "acres": 3.5,
            "simulate_pest": False,
        }
        database.save_farmer(default_farmer)
        saved_farmers = [default_farmer]

    active_id = database.load_setting("active_farmer_id", "1")
    active_f = next((f for f in saved_farmers if f["id"] == active_id), saved_farmers[0])

    defaults = {
        "api_key": database.load_setting("api_key", ""),
        "language": database.load_setting("language", "en"),
        "farmers": saved_farmers,
        "active_farmer_id": active_id,
        "farmer_name": active_f["name"],
        "farm_location": active_f["location"],
        "crop_type": active_f["crop"],
        "whatsapp_number": active_f["phone"],
        "farm_acres": active_f["acres"],
        "twilio_sid": database.load_setting("twilio_sid", ""),
        "twilio_token": database.load_setting("twilio_token", ""),
        "twilio_from": database.load_setting("twilio_from", ""),
        "model_config": database.load_setting("model_config", DEFAULT_MODELS.copy()),
        "demo_mode": database.load_setting("demo_mode", False),
        "current_page": "Dashboard",
        "simulate_pest": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _inject_css():
    """Inject custom CSS for the agricultural green theme."""
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global */
    .stApp { background-color: #f8faf8; font-family: 'Inter', sans-serif; }
    header[data-testid="stHeader"] { background: linear-gradient(90deg, #0F4C35 0%, #1D9E75 100%); }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F4C35 0%, #134E3A 50%, #1A5C42 100%);
    }
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3,
    section[data-testid="stSidebar"] .stMarkdown h4,
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label p,
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label span {
        color: white !important;
    }
    section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        color: white !important;
        font-weight: 500;
    }

    /* Primary button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #1D9E75 0%, #15803D 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 12px 24px;
        font-weight: 700;
        font-size: 15px;
        box-shadow: 0 4px 12px rgba(29,158,117,0.3);
        transition: all 0.2s;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(29,158,117,0.4);
    }

    /* Cards / expanders */
    .stExpander { border-radius: 12px; border: 1px solid #E5E7EB; }

    /* Dataframe */
    .stDataFrame { border-radius: 10px; overflow: hidden; }

    /* Hide default streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Metric cards animation */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    </style>""", unsafe_allow_html=True)


def _render_sidebar():
    """Render sidebar navigation."""
    lang = st.session_state.get("language", "en")

    with st.sidebar:
        st.markdown(f"# 🌾 CropGuard")
        st.markdown(f"<p style='color:rgba(255,255,255,0.7);font-size:12px;margin-top:-10px;'>AI Pest Detection System</p>", unsafe_allow_html=True)
        st.markdown("---")

        pages = {
            get_str("dashboard"): "Dashboard",
            get_str("sensor_monitor"): "Sensor Monitor",
            get_str("agent_analysis"): "Agent Analysis",
            "Regional Analytics": "Regional Analytics",
            "Pest Library": "Knowledge Base",
            get_str("alerts_whatsapp"): "Alerts & WhatsApp",
            get_str("settings"): "Settings",
            "How It Works": "Presentation",
        }

        labels = list(pages.keys())
        # To maintain the selected page state
        current_page_name = st.session_state.get("current_page", "Dashboard")
        current_label = next((k for k, v in pages.items() if v == current_page_name), labels[0])
        
        selected_label = st.radio("Navigation", labels, label_visibility="collapsed", index=labels.index(current_label))

        # Extract page from label
        st.session_state.current_page = pages[selected_label]

        st.markdown("---")

        # Demo mode badge
        if st.session_state.get("demo_mode"):
            st.markdown(f"""<div style="background:rgba(217,119,6,0.2);border:1px solid #D97706;border-radius:8px;padding:8px 12px;text-align:center;margin-bottom:12px;">
                <span style="color:#FBBF24;font-weight:700;font-size:13px;">🎭 {get_str('demo_badge')}</span>
            </div>""", unsafe_allow_html=True)

        # Farm info / Active Farmer Switcher
        st.markdown(f"<div style='color:rgba(255,255,255,0.6);font-size:12px;font-weight:600;margin-bottom:4px;'>👨‍🌾 {get_str('farmer_profile')}</div>", unsafe_allow_html=True)
        
        farmers = st.session_state.get("farmers", [])
        active_id = st.session_state.get("active_farmer_id", "1")
        
        if farmers:
            search_term = st.text_input("Search Farmers", placeholder="Type name or crop...", key="farmer_search_input")
            
            if search_term:
                filtered_farmers = [f for f in farmers if search_term.lower() in f['name'].lower() or search_term.lower() in f['crop'].lower() or search_term.lower() in f['location'].lower()]
                if not filtered_farmers:
                    st.warning("No farmers found.")
                    filtered_farmers = farmers # fallback
            else:
                filtered_farmers = farmers

            farmer_options = {f["id"]: f"[{f['id']}] {f['name']} - {f['crop']}" for f in filtered_farmers}
            
            # Re-evaluate active_id based on filtered list
            if active_id not in farmer_options and farmer_options:
                active_id = list(farmer_options.keys())[0]
            
            selected_farmer_id = st.selectbox(
                "Select Farmer", 
                options=list(farmer_options.keys()), 
                format_func=lambda x: farmer_options[x],
                index=list(farmer_options.keys()).index(active_id) if active_id in farmer_options else 0,
                label_visibility="collapsed"
            )
            
            if selected_farmer_id != active_id:
                st.session_state.active_farmer_id = selected_farmer_id
                import database
                database.save_setting("active_farmer_id", selected_farmer_id)
                active_f = next((f for f in farmers if f["id"] == selected_farmer_id), None)
                if active_f:
                    st.session_state.farmer_name = active_f["name"]
                    st.session_state.farm_location = active_f["location"]
                    st.session_state.crop_type = active_f["crop"]
                    st.session_state.whatsapp_number = active_f["phone"]
                    st.session_state.farm_acres = active_f["acres"]
                st.rerun()

        st.markdown(f"""<div style="background:rgba(255,255,255,0.08);border-radius:10px;padding:12px;margin-top:4px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <span style="color:rgba(255,255,255,0.9);font-size:13px;font-weight:700;">{st.session_state.get('farmer_name', 'Farmer')}</span>
                <span style="background:rgba(0,0,0,0.3);padding:2px 6px;border-radius:4px;font-family:monospace;font-size:10px;color:rgba(255,255,255,0.7);">{st.session_state.get('active_farmer_id', '1')}</span>
            </div>
            <div style="color:rgba(255,255,255,0.8);font-size:12px;">🌱 {st.session_state.get('crop_type', 'Tomato')} • {st.session_state.get('farm_acres', 3.5)} acres</div>
            <div style="color:rgba(255,255,255,0.6);font-size:11px;margin-top:4px;">📍 {st.session_state.get('farm_location', 'Bangalore')}</div>
        </div>""", unsafe_allow_html=True)


def _render_login():
    """Render a stunning, modern glassmorphism login screen."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    /* Global Font Override */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif !important;
    }

    /* Premium dark green background with animated glowing orbs */
    .stApp {
        background: #061911 !important;
        overflow: hidden;
    }
    
    /* Animated Glowing Orbs Background */
    .stApp::after {
        content: "";
        position: fixed;
        top: -20vh;
        left: -10vw;
        width: 60vw;
        height: 60vw;
        background: radial-gradient(circle, rgba(29, 158, 117, 0.15) 0%, rgba(0,0,0,0) 70%);
        border-radius: 50%;
        animation: pulseOrb 12s ease-in-out infinite alternate;
        z-index: 0;
        pointer-events: none;
    }
    .stApp::before {
        content: "";
        position: fixed;
        bottom: -20vh;
        right: -10vw;
        width: 50vw;
        height: 50vw;
        background: radial-gradient(circle, rgba(15, 76, 53, 0.2) 0%, rgba(0,0,0,0) 70%);
        border-radius: 50%;
        animation: pulseOrb 8s ease-in-out infinite alternate-reverse;
        z-index: 0;
        pointer-events: none;
        display: block !important;
    }
    
    @keyframes pulseOrb {
        0% { transform: scale(1) translate(0, 0); opacity: 0.6; }
        100% { transform: scale(1.2) translate(50px, 30px); opacity: 1; }
    }

    /* Bring content above the overlay */
    .block-container {
        position: relative;
        z-index: 10;
    }

    /* Hide layout elements not needed on login */
    section[data-testid="stSidebar"] { display: none !important; }
    header[data-testid="stHeader"] { display: none !important; }

    /* Target the right column containing the login form directly */
    div[data-testid="column"]:nth-of-type(2) {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 28px;
        padding: 50px 45px;
        box-shadow: 0 10px 40px 0 rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255,255,255,0.1);
        backdrop-filter: blur(25px);
        -webkit-backdrop-filter: blur(25px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        animation: slideUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        margin-top: 8vh;
        position: relative;
        overflow: hidden;
    }
    
    /* Glow line top of card */
    div[data-testid="column"]:nth-of-type(2)::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0; height: 2px;
        background: linear-gradient(90deg, transparent, rgba(29, 158, 117, 0.8), transparent);
        opacity: 0.8;
    }
    
    @keyframes slideUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .login-logo {
        font-size: 72px;
        margin-bottom: 5px;
        animation: float 4s ease-in-out infinite;
        display: inline-block;
        filter: drop-shadow(0 8px 16px rgba(29, 158, 117, 0.3));
    }
    
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-15px); }
        100% { transform: translateY(0px); }
    }

    .login-title {
        color: #ffffff;
        font-weight: 800;
        font-size: 52px;
        margin-bottom: 12px;
        letter-spacing: -1px;
        text-shadow: 0 4px 15px rgba(0,0,0,0.5);
    }

    .login-subtitle {
        color: rgba(255, 255, 255, 0.8);
        font-size: 19px;
        line-height: 1.7;
        margin-bottom: 35px;
        font-weight: 300;
        max-width: 95%;
        text-shadow: 0 2px 5px rgba(0,0,0,0.3);
    }

    /* Custom Input Fields */
    div[data-testid="stTextInput"] > div > div > input {
        background: rgba(255, 255, 255, 0.95) !important;
        border: 2px solid transparent !important;
        border-radius: 16px !important;
        padding: 18px 20px !important;
        font-size: 16px !important;
        color: #000000 !important;
        font-weight: 800 !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.15) !important;
        transition: all 0.3s ease !important;
    }
    div[data-testid="stTextInput"] > div > div > input::placeholder {
        color: rgba(0, 0, 0, 0.4) !important;
        font-weight: 400 !important;
    }
    div[data-testid="stTextInput"] > div > div > input:focus {
        border-color: #1D9E75 !important;
        box-shadow: 0 0 0 4px rgba(29, 158, 117, 0.3) !important;
        background: #ffffff !important;
        outline: none !important;
    }

    /* Custom Login Button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #10B981 0%, #047857 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 20px 24px !important;
        font-weight: 800 !important;
        font-size: 16px !important;
        width: 100% !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4) !important;
        transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1) !important;
        margin-top: 20px !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button[kind="primary"]::after {
        content: '';
        position: absolute;
        top: 0; left: -100%;
        width: 50%; height: 100%;
        background: linear-gradient(to right, transparent, rgba(255,255,255,0.3), transparent);
        transform: skewX(-25deg);
        animation: shine 4s infinite;
    }
    
    @keyframes shine {
        0% { left: -100%; }
        20% { left: 200%; }
        100% { left: 200%; }
    }
    
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-4px) scale(1.02) !important;
        box-shadow: 0 15px 35px rgba(16, 185, 129, 0.6) !important;
    }
    
    /* Error box styling */
    div[data-testid="stNotification"] {
        border-radius: 14px;
        background: rgba(220, 38, 38, 0.95);
        color: white;
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 20px rgba(220, 38, 38, 0.3);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Empty column left, content middle, form right
    st.markdown("<div style='height:8vh;'></div>", unsafe_allow_html=True)
    col_text, col_form = st.columns([1.2, 1], gap="large")
    
    with col_text:
        st.markdown("<div style='padding-top:10vh; padding-left:4rem;'>", unsafe_allow_html=True)
        st.markdown("<div class='login-logo'>🌾</div>", unsafe_allow_html=True)
        st.markdown("<div class='login-title'>CropGuard</div>", unsafe_allow_html=True)
        st.markdown("<div class='login-subtitle'>AI Predictive Pest Management Platform.<br><br>Empowering modern agriculture with autonomous monitoring, intelligent diagnosis, and precision analytics to secure global food supplies.</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_form:
        st.markdown("<div style='text-align:center; margin-bottom:25px;'><span style='color:white; font-size:24px; font-weight:700;'>Welcome Back</span><br><span style='color:rgba(255,255,255,0.7); font-size:14px;'>Please enter your credentials to continue</span></div>", unsafe_allow_html=True)
        
        username = st.text_input("Username", placeholder="Enter Username", label_visibility="collapsed")
        password = st.text_input("Password", type="password", placeholder="Enter Password", label_visibility="collapsed")
        
        if st.button("Access Platform", use_container_width=True, type="primary"):
            if username == "admin" and password == "6202":
                st.session_state.authenticated = True
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Access Denied: Invalid credentials.")


def main():
    _init_session_state()
    _inject_css()

    if not st.session_state.get("authenticated", False):
        _render_login()
        return

    _render_sidebar()

    # Top bar with title, username, and language toggle
    col_title, col_user, col_lang = st.columns([3, 1, 1])
    with col_title:
        st.markdown(f"## {get_str('app_title')}")
        st.markdown(f"<p style='color:#6B7280;margin-top:-10px;font-size:14px;'>{get_str('app_subtitle')}</p>", unsafe_allow_html=True)
    with col_user:
        st.markdown(f"<div style='text-align:right;padding-top:10px;color:#4B5563;font-weight:600;'>👤 {st.session_state.get('username', 'User')}</div>", unsafe_allow_html=True)
    with col_lang:
        lang = st.session_state.get("language", "en")
        btn_label = "हिन्दी" if lang == "en" else "English"
        if st.button(f"🌐 {btn_label}", key="lang_toggle"):
            st.session_state.language = "hi" if lang == "en" else "en"
            st.rerun()

    # Demo mode watermark
    if st.session_state.get("demo_mode"):
        st.markdown("""<div style="position:fixed;top:80px;right:20px;z-index:999;background:rgba(217,119,6,0.15);border:2px solid #D97706;border-radius:12px;padding:6px 16px;pointer-events:none;">
            <span style="color:#D97706;font-weight:700;font-size:14px;">🎭 DEMO MODE</span>
        </div>""", unsafe_allow_html=True)

    # Route to page
    page = st.session_state.get("current_page", "Dashboard")

    if page == "Dashboard":
        from ui import dashboard
        dashboard.render()
    elif page == "Sensor Monitor":
        from ui import sensor_view
        sensor_view.render()
    elif page == "Agent Analysis":
        from ui import agent_view
        agent_view.render()
    elif page == "Knowledge Base":
        from ui import knowledge_base
        knowledge_base.render()
    elif page == "Regional Analytics":
        from ui import admin_dashboard
        admin_dashboard.render()
    elif page == "Alerts & WhatsApp":
        from ui import alerts
        alerts.render()
    elif page == "Settings":
        from ui import settings
        settings.render()
    elif page == "Presentation":
        from ui import presentation
        presentation.render()


# Initialize Background Scanner
try:
    from utils import realtime_scanner
    realtime_scanner.start_daemon()
except Exception as e:
    print(f"Failed to start scanner daemon: {e}")

if __name__ == "__main__":
    main()
