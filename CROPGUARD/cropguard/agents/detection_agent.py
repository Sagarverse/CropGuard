"""Detection Agent - analyzes sensor data for pest signatures."""
import json
import time
import re
import google.generativeai as genai


SYSTEM_PROMPT = """You are a precision agricultural sensor analysis expert. Analyze this multimodal sensor data and determine early warning signatures of pest infestation. Sensor data: {sensor_data_json}. Crop: {crop_type}. Location: {location}. Respond ONLY in JSON with keys: alert_level (NONE/WATCH/WARNING/CRITICAL), anomalies_detected (list), voc_analysis (string), visual_analysis (string), spectral_analysis (string), confidence (float 0-1), reasoning (string)."""


def _parse_json(text):
    """Extract JSON from agent response text."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return None


def run(api_key, model_name, sensor_data, crop_type, location):
    """Run detection agent with exponential backoff."""
    genai.configure(api_key=api_key)
    prompt = SYSTEM_PROMPT.format(
        sensor_data_json=json.dumps(sensor_data, indent=2),
        crop_type=crop_type,
        location=location,
    )

    model = genai.GenerativeModel(model_name)
    last_err = None
    for attempt in range(4):
        try:
            resp = model.generate_content(prompt)
            result = _parse_json(resp.text)
            if result:
                return {"success": True, "data": result}
            return {"success": True, "data": {"alert_level": "WATCH", "anomalies_detected": ["Parse error - raw response available"], "voc_analysis": resp.text[:200], "visual_analysis": "N/A", "spectral_analysis": "N/A", "confidence": 0.5, "reasoning": resp.text[:300]}}
        except Exception as e:
            last_err = str(e)
            time.sleep(2 ** attempt)

    return {"success": False, "error": last_err}


def demo_result(sensor_data=None):
    """Return realistic demo data for demo mode based on sensors."""
    import random
    conf = round(random.uniform(0.82, 0.96), 2)
    
    # Robust check: trigger alert if score > 40 OR if key sensors show high stress
    score = sensor_data.get("field_stress_score", 0.0) if sensor_data else 0.0
    voc_alert = sensor_data.get("voc", {}).get("stress_index", 0.0) > 0.4 if sensor_data else False
    img_alert = sensor_data.get("image", {}).get("pest_visible", False) if sensor_data else False
    
    pest_present = (score > 45) or voc_alert or img_alert
    
    if not pest_present:
        return {
            "success": True,
            "data": {
                "alert_level": "NONE",
                "anomalies_detected": [],
                "voc_analysis": "VOC signatures are within healthy baseline parameters. No significant ethylene or salicylate spikes detected.",
                "visual_analysis": "Leaf canopy appearing healthy. No visible lesions or pest signatures detected.",
                "spectral_analysis": "NDVI values are optimal (0.82), indicating high chlorophyll content and healthy photosynthetic activity.",
                "confidence": conf,
                "reasoning": "Sensor readings across all modalities indicate a healthy crop with no significant anomalies detected."
            }
        }

    return {
        "success": True,
        "data": {
            "alert_level": "CRITICAL",
            "anomalies_detected": [
                "Elevated ethylene emissions (6.2 ppb) indicating plant stress response",
                "NDVI drop to 0.32 suggesting chlorophyll degradation",
                "Visual confirmation of pest presence with 87% confidence",
                "Methyl salicylate spike indicating active herbivory defense"
            ],
            "voc_analysis": "Ethylene levels at 6.2 ppb are 60x above healthy baseline (0.1 ppb), strongly indicating active pest-induced stress.",
            "visual_analysis": "Image analysis shows 28% leaf damage with curling patterns consistent with sucking pest damage.",
            "spectral_analysis": "NDVI at 0.32 is well below the healthy range (0.6-0.9).",
            "confidence": conf,
            "reasoning": "Multiple sensor modalities confirm active pest infestation. High VOCs and spectral anomalies indicate a CRITICAL alert level."
        }
    }
