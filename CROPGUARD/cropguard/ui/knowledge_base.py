"""Pest Knowledge Base - Library of common pests, symptoms, and treatments."""
import streamlit as st
from config import get_str

def render():
    st.markdown("### Pest Knowledge Base")
    st.markdown("<p style='color:#6B7280;margin-top:-10px;font-size:14px;'>Reference library for common crop threats, symptoms, and default IPM protocols.</p>", unsafe_allow_html=True)
    
    pests = [
        {
            "name": "Aphids (Aphididae)",
            "crop": "Tomato, Cotton, Wheat",
            "symptoms": "Curling, yellowing, and distorted leaves. Honeydew secretion leading to sooty mold. Stunted plant growth.",
            "chemical": "Imidacloprid (17.8% SL) @ 0.5ml/L OR Neem Oil (1500ppm) @ 5ml/L",
            "biological": "Release Ladybird beetles (Coccinellidae) or Chrysoperla carnea. Spray Verticillium lecanii (2g/L).",
            "prevention": "Avoid excessive nitrogen fertilizers. Plant trap crops like marigold. Maintain field hygiene.",
            "image": "🐞"
        },
        {
            "name": "Fall Armyworm (Spodoptera frugiperda)",
            "crop": "Maize, Sorghum",
            "symptoms": "Ragged holes in leaves, sawdust-like frass (droppings) near the whorl. Complete defoliation in severe cases.",
            "chemical": "Spinetoram (11.7% SC) @ 0.5ml/L OR Emamectin Benzoate (5% SG) @ 0.4g/L",
            "biological": "Trichogramma pretiosum egg parasitoids. Bacillus thuringiensis (Bt) sprays.",
            "prevention": "Deep summer ploughing. Early sowing. Intercropping with legumes (push-pull strategy).",
            "image": "🐛"
        },
        {
            "name": "Whitefly (Bemisia tabaci)",
            "crop": "Cotton, Tomato, Chilli",
            "symptoms": "Chlorotic spots on leaves, yellowing. Vectors for severe viral diseases (e.g., Tomato Leaf Curl Virus).",
            "chemical": "Diafenthiuron (50% WP) @ 1.2g/L OR Spiromesifen (22.9% SC) @ 1ml/L",
            "biological": "Yellow sticky traps (20/acre). Encarsia formosa parasitic wasps. Neem-based botanicals.",
            "prevention": "Weed management (removes alternate hosts). Use reflective mulches.",
            "image": "🦟"
        },
        {
            "name": "Root-knot Nematodes (Meloidogyne spp.)",
            "crop": "Tomato, Potato, Carrot",
            "symptoms": "Galls or knots on roots. Above ground: yellowing, stunting, wilting during mid-day despite adequate moisture.",
            "chemical": "Fluensulfone (2% GR) OR Carbofuran (3% CG) - Use with extreme caution as per local regulations.",
            "biological": "Soil application of Trichoderma viride or Purpureocillium lilacinum.",
            "prevention": "Crop rotation with non-hosts (e.g., marigold, cereals). Soil solarization during summer.",
            "image": "🪱"
        }
    ]
    
    # Search bar
    search = st.text_input("🔍 Search Pests", placeholder="Type pest name or affected crop...")
    
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    
    for pest in pests:
        if search and search.lower() not in pest["name"].lower() and search.lower() not in pest["crop"].lower() and search.lower() not in pest["symptoms"].lower():
            continue
            
        with st.expander(f"{pest['image']} {pest['name']} — {pest['crop']}"):
            st.markdown(f"**Symptoms:** {pest['symptoms']}")
            st.markdown("---")
            
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**🧪 Chemical Control:**")
                st.info(pest['chemical'])
            with c2:
                st.markdown(f"**🌿 Biological Control:**")
                st.success(pest['biological'])
                
            st.markdown(f"**🛡️ Prevention & Cultural Practices:** {pest['prevention']}")
