import streamlit as st

def render():
    st.markdown("""
    <style>
    .pres-hero {
        background: linear-gradient(135deg, #0F4C35 0%, #1D9E75 100%);
        padding: 40px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 40px;
        box-shadow: 0 10px 30px rgba(29, 158, 117, 0.3);
    }
    .pres-card {
        background: rgba(255, 255, 255, 0.95);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 25px;
        border-radius: 20px;
        margin-bottom: 20px;
        height: 100%;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
    }
    .pres-card h3 {
        color: #0F4C35;
        margin-top: 0;
        font-weight: 800;
    }
    .pres-card p, .pres-card li, .pres-card strong {
        color: #000000 !important;
        font-weight: 500;
    }
    .pres-number {
        background: #1D9E75;
        color: white;
        width: 32px;
        height: 32px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        font-weight: bold;
        margin-right: 12px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    .arch-layer {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 15px;
        position: relative;
    }
    .arch-title {
        color: #1D9E75;
        font-weight: 800;
        font-size: 14px;
        text-transform: uppercase;
        margin-bottom: 10px;
        display: block;
    }
    .arch-node {
        background: white;
        color: #0F4C35;
        padding: 8px 12px;
        border-radius: 8px;
        display: inline-block;
        margin: 4px;
        font-size: 12px;
        font-weight: 700;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .arch-connector {
        text-align: center;
        color: #1D9E75;
        font-size: 20px;
        margin: -5px 0;
        line-height: 1;
    }
    .arch-layer-row {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 14px 18px;
        border-radius: 14px;
        margin-bottom: 4px;
    }
    .arch-badge {
        flex: 0 0 160px;
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 14px;
        border-radius: 10px;
        font-size: 11px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: white;
        line-height: 1.4;
    }
    .arch-chip {
        padding: 7px 14px;
        border-radius: 8px;
        font-size: 12px;
        font-weight: 700;
        display: inline-block;
        margin: 4px;
    }
    .arch-chip-light {
        background: rgba(255,255,255,0.95);
        color: #0F4C35;
    }
    .arch-chip-dark {
        background: #0F4C35;
        color: white;
        border: 1px solid rgba(255,255,255,0.2);
    }
    .arch-conn-row {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 2px 18px;
        margin: 2px 0;
    }
    .arch-conn-arrow {
        flex: 0 0 160px;
        text-align: center;
        color: #50fa7b;
        font-size: 18px;
    }
    .arch-conn-label {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: #50fa7b;
        border-left: 3px solid #50fa7b;
        padding-left: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="pres-hero">
        <h1 style="font-size: 48px; margin-bottom: 10px; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">🌾 CropGuard Platform</h1>
        <h3 style="font-weight: 300; opacity: 0.9;">Autonomous AI Predictive Pest Management</h3>
        <p style="font-size: 18px; margin-top: 20px; max-width: 800px; margin-left: auto; margin-right: auto; opacity: 0.9;">
            <strong>For Judges & Users:</strong> CropGuard is a hardware-to-cloud agricultural assistant. It constantly monitors farm conditions using smart sensors and cameras. Instead of waiting for crops to die, it uses a team of 5 Artificial Intelligence "Agents" to detect diseases early, predict future outbreaks, and instantly text farmers actionable solutions in their local language via WhatsApp.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## 1. Hardware: The Eyes & Ears of the Farm")
    st.markdown("Before our AI can diagnose a farm, it needs highly accurate, continuous data. We use a network of specialized IoT (Internet of Things) sensors placed both in the soil and above the canopy. Here are the exact telemetry readings we collect and why they matter:")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="pres-card" style="margin-bottom: 20px;">
            <h3 style="font-size: 20px;">💨 VOC Sensor (Volatile Organic Compounds)</h3>
            <p style="font-size: 15px; color: #a0aec0; margin-bottom: 5px;"><strong>What it measures:</strong> Trace chemical distress gases emitted by plants.</p>
            <p style="font-size: 14px; color: #cbd5e1; margin-top: 0; margin-bottom: 8px;"><strong>Biological Meaning:</strong> Plants cannot scream, so they release chemical cries for help <em>days before</em> physical damage appears. We measure:</p>
            <ul style="font-size: 13px; color: #cbd5e1; margin-top: 0;">
                <li><strong>ethylene_ppb:</strong> The "aging" hormone. High levels indicate early fungal infection or rapid decay.</li>
                <li><strong>methyl_salicylate_ppb:</strong> The plant's "painkiller." Released specifically during pest attacks.</li>
                <li><strong>hexanal / nonanal_ppb:</strong> Green Leaf Volatiles (GLVs) released when cell walls are actively being chewed by insects.</li>
                <li><strong>stress_index:</strong> An aggregate score determining overall chemical stress.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="pres-card">
            <h3 style="font-size: 20px;">🌈 Hyperspectral Sensor</h3>
            <p style="font-size: 15px; color: #a0aec0; margin-bottom: 5px;"><strong>What it measures:</strong> Light wavelengths invisible to the human eye.</p>
            <p style="font-size: 14px; color: #cbd5e1; margin-top: 0; margin-bottom: 8px;"><strong>Biological Meaning:</strong> Analyzes the internal chemistry and nutrient flow of the leaves:</p>
            <ul style="font-size: 13px; color: #cbd5e1; margin-top: 0;">
                <li><strong>ndvi (Normalized Difference Vegetation Index):</strong> Calculates the density of green on a patch of land. A drop indicates dying crops.</li>
                <li><strong>chlorophyll_content:</strong> Direct measure of nutrient starvation (Nitrogen deficiency).</li>
                <li><strong>red_edge_ci:</strong> Indicates physiological stress before it causes visual yellowing.</li>
                <li><strong>moisture_stress_index:</strong> Determines if the plant is internally dehydrated.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="pres-card" style="margin-bottom: 20px;">
            <h3 style="font-size: 20px;">🌡️ Microclimate Sensor</h3>
            <p style="font-size: 15px; color: #a0aec0; margin-bottom: 5px;"><strong>What it measures:</strong> Hyper-local environmental triggers.</p>
            <p style="font-size: 14px; color: #cbd5e1; margin-top: 0; margin-bottom: 8px;"><strong>Biological Meaning:</strong> Pathogens don't strike randomly; they wait for perfect weather:</p>
            <ul style="font-size: 13px; color: #cbd5e1; margin-top: 0;">
                <li><strong>temperature_c & humidity_pct:</strong> High humidity + specific warmth is the trigger for fungal spores to hatch.</li>
                <li><strong>soil_moisture_pct:</strong> Overwatered soil drowns roots, creating a breeding ground for Root Rot.</li>
                <li><strong>vapor_pressure_deficit (VPD):</strong> Measures how easily plants can "sweat" (transpire). Low VPD causes fungal explosion.</li>
                <li><strong>wind_speed / rainfall:</strong> Helps predict how fast airborne spores will spread to neighboring farms.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="pres-card">
            <h3 style="font-size: 20px;">📷 Image Analysis Sensor</h3>
            <p style="font-size: 15px; color: #a0aec0; margin-bottom: 5px;"><strong>What it measures:</strong> Computer Vision object detection and area mapping.</p>
            <p style="font-size: 14px; color: #cbd5e1; margin-top: 0; margin-bottom: 8px;"><strong>Biological Meaning:</strong> The digital inspector tracking physical symptoms:</p>
            <ul style="font-size: 13px; color: #cbd5e1; margin-top: 0;">
                <li><strong>lesion_count & leaf_damage_pct:</strong> Calculates the exact surface area destroyed by pests/diseases.</li>
                <li><strong>discoloration_detected:</strong> Flags yellowing (chlorosis) or browning (necrosis) patterns.</li>
                <li><strong>pest_visible:</strong> Uses YOLO/CNN models to identify actual insects (e.g., aphids, locusts) on the camera feed.</li>
                <li><strong>crop_health_score:</strong> The final physical grading of the crop's appearance.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><hr><br>", unsafe_allow_html=True)

    st.markdown("## 2. Distributed Cognitive Infrastructure")
    
    # Layered Schematics
    st.markdown("""
<div style="background: linear-gradient(145deg, #0a1a14, #0d2318, #0a1a14); padding: 32px; border-radius: 24px; border: 1px solid rgba(29,158,117,0.35); box-shadow: 0 20px 60px rgba(0,0,0,0.5);">
<div style="display:flex; align-items:center; gap:16px; padding:14px 18px; border-radius:14px; margin-bottom:6px; background:rgba(29,158,117,0.12); border:1px solid rgba(29,158,117,0.3);">
<div style="flex:0 0 155px; background:#1D9E75; color:white; padding:12px 14px; border-radius:10px; font-size:11px; font-weight:900; text-transform:uppercase; letter-spacing:0.5px; line-height:1.5;">Perception<br>Layer</div>
<div style="display:flex; gap:8px; flex-wrap:wrap;">
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.95); color:#0F4C35; display:inline-block;">Multi-Spectral IoT Array</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.95); color:#0F4C35; display:inline-block;">Edge-ML VOC Sensor</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.95); color:#0F4C35; display:inline-block;">Microclimate Flux Nodes</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.95); color:#0F4C35; display:inline-block;">CV Image Pipeline</div>
</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:4px 18px; margin:2px 0;">
<div style="flex:0 0 155px; text-align:center; color:white; font-size:18px;">↕</div>
<div style="font-size:11px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:white; border-left:3px solid white; padding-left:10px;">Secure MQTT Tunnel &middot; TLS 1.3 Encryption</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:14px 18px; border-radius:14px; margin-bottom:6px; background:rgba(15,76,53,0.4); border:1px solid rgba(29,158,117,0.2);">
<div style="flex:0 0 155px; background:#0F4C35; color:white; padding:12px 14px; border-radius:10px; font-size:11px; font-weight:900; text-transform:uppercase; letter-spacing:0.5px; line-height:1.5; border:1px solid rgba(29,158,117,0.4);">Cloud<br>Backbone</div>
<div style="display:flex; gap:8px; flex-wrap:wrap;">
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Distributed SQLite Master</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Time-Series Data Lake</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">API Load Balancer</div>
</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:4px 18px; margin:2px 0;">
<div style="flex:0 0 155px; text-align:center; color:white; font-size:18px;">↕</div>
<div style="font-size:11px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:white; border-left:3px solid white; padding-left:10px;">Real-time Orchestration Loop &middot; Event-Driven Processing</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:14px 18px; border-radius:14px; margin-bottom:6px; background:rgba(29,158,117,0.2); border:2px solid #1D9E75; box-shadow:0 0 20px rgba(29,158,117,0.15);">
<div style="flex:0 0 155px; background:linear-gradient(135deg,#1D9E75,#0F4C35); color:white; padding:12px 14px; border-radius:10px; font-size:11px; font-weight:900; text-transform:uppercase; letter-spacing:0.5px; line-height:1.5; box-shadow:0 4px 12px rgba(29,158,117,0.4);">Cognitive<br>Brain &middot; AI</div>
<div style="display:flex; gap:8px; flex-wrap:wrap;">
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:#0F4C35; color:white; display:inline-block; border:1px solid rgba(255,255,255,0.2);">5x Gemini Multi-Agent Core</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:#0F4C35; color:white; display:inline-block; border:1px solid rgba(255,255,255,0.2);">Neural Knowledge Retrieval</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:#0F4C35; color:white; display:inline-block; border:1px solid rgba(255,255,255,0.2);">Contextual Action Engine</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:#0F4C35; color:white; display:inline-block; border:1px solid rgba(255,255,255,0.2);">Resilient Failover System</div>
</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:4px 18px; margin:2px 0;">
<div style="flex:0 0 155px; text-align:center; color:white; font-size:18px;">↕</div>
<div style="font-size:11px; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:white; border-left:3px solid white; padding-left:10px;">Decoupled Output Events &middot; Async Delivery Queue</div>
</div>
<div style="display:flex; align-items:center; gap:16px; padding:14px 18px; border-radius:14px; background:rgba(15,76,53,0.4); border:1px solid rgba(29,158,117,0.2);">
<div style="flex:0 0 155px; background:#0F4C35; color:white; padding:12px 14px; border-radius:10px; font-size:11px; font-weight:900; text-transform:uppercase; letter-spacing:0.5px; line-height:1.5; border:1px solid rgba(29,158,117,0.4);">Delivery<br>Framework</div>
<div style="display:flex; gap:8px; flex-wrap:wrap;">
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Twilio WhatsApp API</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Webhooks &amp; Alerts</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Dynamic PDF Reports</div>
<div style="padding:7px 14px; border-radius:8px; font-size:12px; font-weight:700; background:rgba(255,255,255,0.9); color:#0F4C35; display:inline-block;">Live Dashboard</div>
</div>
</div>
</div>
""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    col_inf1, col_inf2 = st.columns(2)
    with col_inf1:
        st.markdown("""
        <div style="background: rgba(255, 255, 255, 0.95); padding: 20px; border-radius: 15px; color: black; box-shadow: 0 4px 15px rgba(0,0,0,0.1); height: 100%;">
            <h3 style="color: #0F4C35; border-bottom: 2px solid #1D9E75; display: inline-block;">System Scale & Reliability</h3>
            <ul style="color: black; list-style-type: square; font-weight: 500;">
                <li><strong>Scalable Edge Computing:</strong> Supports thousands of simultaneous IoT nodes.</li>
                <li><strong>Fault-Tolerant AI Pipeline:</strong> Auto-failover to localized models ensures 100% uptime.</li>
                <li><strong>Data Integrity:</strong> Provincial-scale trend analysis via Time-Series Data Lake.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with col_inf2:
        st.markdown("""
        <div style="background: rgba(255, 255, 255, 0.95); padding: 20px; border-radius: 15px; color: black; box-shadow: 0 4px 15px rgba(0,0,0,0.1); height: 100%;">
            <h3 style="color: #0F4C35; border-bottom: 2px solid #1D9E75; display: inline-block;">The Multi-Agent Advantage</h3>
            <ol style="color: black; font-weight: 500;">
                <li><strong>Detection:</strong> Autonomous symptom screening.</li>
                <li><strong>Prediction:</strong> Incubation and spread simulation.</li>
                <li><strong>Diagnosis:</strong> Expert biological causal analysis.</li>
                <li><strong>Action:</strong> Treatment optimization & ROI.</li>
                <li><strong>Report:</strong> High-impact multilingual delivery.</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><hr><br>", unsafe_allow_html=True)

    st.markdown("## 3. The Brain: The 5-Agent AI Pipeline")
    st.markdown("We don't use just one AI. We use a **Multi-Agent System** powered by Google Gemini. This means 5 separate 'AI brains' work together in a chain, passing their findings to the next. This prevents hallucinations and ensures highly accurate advice.")
    
    st.markdown("""
    <div class="pres-card" style="margin-bottom: 10px;">
        <h3><span class="pres-number">1</span> Detection Agent 🕵️‍♂️</h3>
        <p><strong>What it does:</strong> Analyzes raw telemetry (VOC spikes, humidity thresholds, spectral anomalies).<br>
        <strong>Simple terms:</strong> The triage doctor. It continuously screens the farm's vital signs to identify if the crop is in a "stagnant" or "threat" state.</p>
    </div>
    
    <div class="pres-card" style="margin-bottom: 10px;">
        <h3><span class="pres-number">2</span> Prediction Agent 🔮</h3>
        <p><strong>What it does:</strong> Processes temporal data patterns using a 7-day sliding window.<br>
        <strong>Simple terms:</strong> The forecaster. It identifies the exact incubation window for pathogens, predicting an outbreak *before* it becomes irreversible.</p>
    </div>
    
    <div class="pres-card" style="margin-bottom: 10px;">
        <h3><span class="pres-number">3</span> Diagnosis Agent 🔬</h3>
        <p><strong>What it does:</strong> Cross-references symptoms with the neural agricultural knowledge base.<br>
        <strong>Simple terms:</strong> The specialist. It precisely identifies the specific pest or pathogen (e.g., Late Blight, Aphids) causing the stress.</p>
    </div>
    
    <div class="pres-card" style="margin-bottom: 10px;">
        <h3><span class="pres-number">4</span> Action Agent 🛠️</h3>
        <p><strong>What it does:</strong> Generates a precision agricultural treatment plan (chemical/biological).<br>
        <strong>Simple terms:</strong> The pharmacist. It prescribes the exact solution, dosage, and safety protocols for the farmer to follow.</p>
    </div>
    
    <div class="pres-card" style="margin-bottom: 10px;">
        <h3><span class="pres-number">5</span> Report Agent 📝</h3>
        <p><strong>What it does:</strong> Synthesizes multilingual delivery payloads for SMS and WhatsApp.<br>
        <strong>Simple terms:</strong> The communicator. It translates complex technical data into clear, actionable advice in the farmer's native language.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br><hr><br>", unsafe_allow_html=True)
    
    st.markdown("## 4. Why This Matters (Impact)")
    st.success("""
    **Global Food Security:** By catching diseases *before* they spread, we prevent massive crop failures and stabilize the global supply chain.
    
    **Precision Agriculture:** Farmers stop blanket-spraying. They only apply treatments where and when the AI prescribes, reducing chemical usage by up to 60%.
    
    **Zero-Threshold Access:** Because the system works via WhatsApp in local languages, we bridge the digital divide, empowering rural farmers with elite-level agronomy.
    """)
