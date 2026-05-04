# 🌾 CropGuard: Multi-Agent AI Pest Detection System

**CropGuard** is a state-of-the-art, predictive pest management platform designed specifically for smallholder farmers. Developed for the **Unisys Innovation Program 17**, it leverages a sophisticated multi-agent AI architecture to transform raw sensor data into actionable agricultural intelligence, helping farmers secure their crops and optimize yields.

---

## 🌟 Project Vision
Smallholder farmers often lack access to timely, expert advice on pest management, leading to significant crop losses and the overuse of harmful pesticides. **CropGuard** bridges this gap by providing an autonomous, 24/7 monitoring and diagnostic system that acts as a digital agronomist.

---

## 🚀 Key Features

### 1. Multi-Agent AI Pipeline
CropGuard utilizes a "divide and conquer" approach using five specialized AI agents powered by the **Google Gemini** model family:
*   **🔍 Detection Agent**: Monitors real-time streams from VOC (Volatile Organic Compounds), Hyperspectral, and Microclimate sensors to identify early-stage pest signatures.
*   **🔮 Prediction Agent**: Forecasts pest migration risks over a 7-day horizon by analyzing regional weather patterns and historical data.
*   **🧬 Diagnosis Agent**: Precisely identifies the pest species (e.g., Fall Armyworm, Aphids) and assesses the severity of the infestation.
*   **⚡ Action Agent**: Generates tailored Integrated Pest Management (IPM) intervention plans, including biological controls, organic treatments, and precision chemical application.
*   **📄 Report Agent**: Synthesizes the pipeline's findings into clear, bilingual (English/Hindi) reports that are delivered directly to the farmer.

### 2. Intelligent Sensor Fusion
The system integrates diverse data sources for a holistic view of field health:
*   **VOC Sensors**: Detecting "plant cries" (stress chemicals like Ethylene and Methyl Salicylate).
*   **Hyperspectral Data**: Monitoring NDVI and Chlorophyll levels for physiological stress.
*   **Microclimate Monitoring**: Tracking temperature, humidity, and soil moisture to identify ideal pest breeding conditions.
*   **Computer Vision**: Analyzing leaf damage and visible pest presence.

### 3. Bilingual Farmer Interface
*   **Localized Communication**: Full support for English and Hindi, ensuring accessibility for rural communities.
*   **WhatsApp Integration**: Real-time critical alerts and reports sent via WhatsApp for instant notification.
*   **Interactive Dashboard**: A premium, glassmorphism-inspired UI providing clear visualizations of field health and risk forecasts.

---

## 🛠️ Technology Stack
*   **Frontend**: Streamlit (with custom CSS/Glassmorphism)
*   **AI Engine**: Google Gemini API (2.0 Flash, 1.5 Pro, 1.5 Flash)
*   **Backend**: Python
*   **Database**: SQLite (for farmer profiles and alert history)
*   **Messaging**: Twilio API / WhatsApp Simulator
*   **Visualization**: Plotly and Pandas

---

## 🛤️ How It Works
1.  **Ingestion**: IoT sensors in the field transmit data to the CropGuard cloud.
2.  **Analysis**: The **Detection Agent** identifies anomalies. If a threat is found, it triggers the full multi-agent pipeline.
3.  **Synthesis**: Agents collaborate to diagnose the problem and determine the best course of action.
4.  **Alerting**: The system sends an urgent WhatsApp notification to the farmer with a summary and a link to the full bilingual report.
5.  **Forecasting**: The dashboard updates the 7-day risk map, allowing for proactive rather than reactive management.
