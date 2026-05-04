"""Settings page - API key, model config, language, farmer profile."""
import streamlit as st
import database
from config import get_str, DEFAULT_MODELS, MODEL_OPTIONS, CROP_OPTIONS


def render():
    st.markdown(f"## {get_str('settings_title')}")

    # --- API Key ---
    st.markdown(f"### {get_str('api_key_label')}")
    current_key = st.session_state.get("api_key", "")
    key_input = st.text_input(
        get_str("api_key_label"),
        value=current_key,
        type="password",
        placeholder=get_str("api_key_placeholder"),
        label_visibility="collapsed",
    )
    if st.button(get_str("save_key")):
        st.session_state.api_key = key_input
        database.save_setting("api_key", key_input)
        if key_input:
            st.success(get_str("key_saved"))
        else:
            st.warning(get_str("key_missing"))
        import time
        time.sleep(0.5)
        st.rerun()

    if current_key:
        st.markdown(f'<div style="color:#059669;font-size:13px;font-weight:600;">✅ API key is set ({len(current_key)} chars)</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div style="color:#DC2626;font-size:13px;font-weight:600;">⚠️ {get_str("key_missing")}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # --- Demo Mode ---
    st.markdown(f"### {get_str('demo_mode')}")
    demo = st.toggle(get_str("demo_mode_desc"), value=st.session_state.get("demo_mode", False))
    if demo != st.session_state.get("demo_mode"):
        st.session_state.demo_mode = demo
        database.save_setting("demo_mode", demo)
        
        # If demo mode is turned OFF, clear stale demo alerts and simulations
        if not demo:
            database.clear_alerts()
            farmers = database.get_farmers()
            for f in farmers:
                if f.get("simulate_pest"):
                    f["simulate_pest"] = False
                    database.save_farmer(f)
            # Clear analysis history to reset health scores
            conn = database._get_conn()
            c = conn.cursor()
            c.execute("DELETE FROM analysis_history")
            conn.commit()
            conn.close()
            
        st.rerun()

    st.markdown("---")

    # --- Language ---
    st.markdown(f"### {get_str('language_label')}")
    lang_options = {"English": "en", "हिन्दी": "hi"}
    current_lang = st.session_state.get("language", "en")
    display_lang = "English" if current_lang == "en" else "हिन्दी"
    selected = st.radio(get_str("language_label"), list(lang_options.keys()), index=0 if current_lang == "en" else 1, horizontal=True, label_visibility="collapsed")
    if lang_options[selected] != current_lang:
        st.session_state.language = lang_options[selected]
        database.save_setting("language", lang_options[selected])
        st.rerun()

    st.markdown("---")

    # --- Model Configuration ---
    st.markdown(f"### {get_str('model_config')}")
    model_config = st.session_state.get("model_config", DEFAULT_MODELS.copy())

    agents_info = [
        ("detection", get_str("detection_agent"), get_str("detection_desc"), "#2563EB"),
        ("prediction", get_str("prediction_agent"), get_str("prediction_desc"), "#7C3AED"),
        ("diagnosis", get_str("diagnosis_agent"), get_str("diagnosis_desc"), "#DB2777"),
        ("action", get_str("action_agent"), get_str("action_desc"), "#D97706"),
        ("report", get_str("report_agent"), get_str("report_desc"), "#059669"),
    ]

    for agent_key, name, desc, color in agents_info:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(f"""<div style="background:white;border-radius:10px;padding:12px 16px;border-left:4px solid {color};margin-bottom:4px;box-shadow:0 1px 3px rgba(0,0,0,0.05);">
                <span style="font-weight:700;font-size:14px;">{name}</span>
                <span style="background:{color}20;color:{color};padding:2px 8px;border-radius:10px;font-size:11px;margin-left:8px;font-weight:600;">AI Agent</span>
                <div style="font-size:12px;color:#6B7280;margin-top:4px;">{desc}</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            current_model = model_config.get(agent_key, DEFAULT_MODELS[agent_key])
            idx = MODEL_OPTIONS.index(current_model) if current_model in MODEL_OPTIONS else 0
            selected_model = st.selectbox(f"Model for {name}", MODEL_OPTIONS, index=idx, key=f"model_{agent_key}", label_visibility="collapsed")
            model_config[agent_key] = selected_model

    if model_config != st.session_state.get("model_config"):
        st.session_state.model_config = model_config
        database.save_setting("model_config", model_config)

    st.markdown("---")

    # --- Twilio Configuration ---
    st.markdown(f"### Twilio WhatsApp Settings (Optional)")
    t_sid = st.text_input("Twilio Account SID", value=st.session_state.get("twilio_sid", ""), type="password")
    t_tok = st.text_input("Twilio Auth Token", value=st.session_state.get("twilio_token", ""), type="password")
    t_frm = st.text_input("Twilio WhatsApp Number (e.g. whatsapp:+14155238886)", value=st.session_state.get("twilio_from", ""))

    if st.button("💾 Save Twilio Settings"):
        st.session_state.twilio_sid = t_sid
        st.session_state.twilio_token = t_tok
        st.session_state.twilio_from = t_frm
        database.save_setting("twilio_sid", t_sid)
        database.save_setting("twilio_token", t_tok)
        database.save_setting("twilio_from", t_frm)
        st.success("Twilio settings saved!")

    st.markdown("---")

    # --- Farmer Profile ---
    st.markdown(f"### {get_str('farmer_profile')}")
    
    farmers = st.session_state.get("farmers", [])
    active_id = st.session_state.get("active_farmer_id", "1")
    
    farmer_options = {f["id"]: f"{f['name']} ({f['crop']} - {f['location']})" for f in farmers}
    farmer_options["new"] = "+ Add New Farmer"
    
    selected_farmer_id = st.selectbox(
        "Select Farmer", 
        options=list(farmer_options.keys()), 
        format_func=lambda x: farmer_options[x],
        index=list(farmer_options.keys()).index(active_id) if active_id in farmer_options else 0
    )

    if selected_farmer_id != st.session_state.get("active_farmer_id") and selected_farmer_id != "new":
        st.session_state.active_farmer_id = selected_farmer_id
        database.save_setting("active_farmer_id", selected_farmer_id)
        active_f = next((f for f in farmers if f["id"] == selected_farmer_id), None)
        if active_f:
            st.session_state.farmer_name = active_f["name"]
            st.session_state.farm_location = active_f["location"]
            st.session_state.crop_type = active_f["crop"]
            st.session_state.whatsapp_number = active_f["phone"]
            st.session_state.farm_acres = active_f["acres"]
        st.rerun()

    is_new = (selected_farmer_id == "new")
    
    current_f = next((f for f in farmers if f["id"] == active_id), None) if not is_new else None
    
    c1, c2 = st.columns(2)
    with c1:
        if current_f:
            st.markdown(f"**Farmer ID:** `{current_f['id']}`")
        elif is_new:
            st.markdown("**Farmer ID:** `(Auto-generated)`")
            
        fname = st.text_input(get_str("farmer_name"), value="" if is_new else current_f["name"] if current_f else st.session_state.get("farmer_name"))
        floc = st.text_input(get_str("farm_location"), value="" if is_new else current_f["location"] if current_f else st.session_state.get("farm_location"))
        
        current_crop = "Tomato" if is_new else current_f["crop"] if current_f else st.session_state.get("crop_type")
        crop_idx = CROP_OPTIONS.index(current_crop) if current_crop in CROP_OPTIONS else 2
        crop = st.selectbox(get_str("crop_type"), CROP_OPTIONS, index=crop_idx)
        lat = st.number_input("Latitude", value=12.9716 if is_new else current_f.get("latitude", 12.9716) if current_f else 12.9716, format="%.4f")
        growth = st.selectbox("Growth Stage", ["Seedling", "Vegetative", "Flowering", "Fruiting", "Harvesting"], index=1 if is_new else ["Seedling", "Vegetative", "Flowering", "Fruiting", "Harvesting"].index(current_f.get("growth_stage", "Vegetative")) if current_f and current_f.get("growth_stage") in ["Seedling", "Vegetative", "Flowering", "Fruiting", "Harvesting"] else 1)
    with c2:
        phone = st.text_input(get_str("whatsapp_number"), value="" if is_new else current_f["phone"] if current_f else st.session_state.get("whatsapp_number"))
        acres = st.number_input(get_str("farm_acres"), value=3.5 if is_new else current_f["acres"] if current_f else st.session_state.get("farm_acres"), min_value=0.1, max_value=100.0, step=0.5)
        lon = st.number_input("Longitude", value=77.5946 if is_new else current_f.get("longitude", 77.5946) if current_f else 77.5946, format="%.4f")
        sow_date = st.date_input("Sowing Date") # We won't strictly enforce default matching for simplicity
        notes = st.text_area("Farm Notes", value="" if is_new else current_f.get("notes", "") if current_f else "")

    if st.button(get_str("save_profile")):
        if is_new:
            import uuid
            new_id = f"FRM-{str(uuid.uuid4())[:4].upper()}"
            new_f = {
                "id": new_id,
                "name": fname,
                "location": floc,
                "crop": crop,
                "phone": phone,
                "acres": acres,
                "latitude": lat,
                "longitude": lon,
                "growth_stage": growth,
                "sowing_date": sow_date.strftime("%Y-%m-%d"),
                "notes": notes,
                "simulate_pest": False
            }
            farmers.append(new_f)
            st.session_state.farmers = farmers
            st.session_state.active_farmer_id = new_id
            database.save_setting("active_farmer_id", new_id)
            database.save_farmer(new_f)
        else:
            for f in farmers:
                if f["id"] == active_id:
                    f["name"] = fname
                    f["location"] = floc
                    f["crop"] = crop
                    f["phone"] = phone
                    f["acres"] = acres
                    f["latitude"] = lat
                    f["longitude"] = lon
                    f["growth_stage"] = growth
                    f["sowing_date"] = sow_date.strftime("%Y-%m-%d")
                    f["notes"] = notes
                    # Preserve simulate_pest flag
                    if "simulate_pest" not in f:
                        f["simulate_pest"] = False
                    database.save_farmer(f)
                    break
            st.session_state.farmers = farmers
            
        st.session_state.farmer_name = fname
        st.session_state.farm_location = floc
        st.session_state.crop_type = crop
        st.session_state.whatsapp_number = phone
        st.session_state.farm_acres = acres
        st.success(get_str("profile_saved"))
        if is_new:
            st.rerun()
