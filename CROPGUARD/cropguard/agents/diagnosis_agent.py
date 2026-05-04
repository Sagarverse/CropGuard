"""Diagnosis Agent - identifies pest species and severity."""
import json
import time
import re
import google.generativeai as genai

SYSTEM_PROMPT = """You are an expert entomologist and plant pathologist. Identify the most likely pest threat from these sensor signatures. Sensor data: {sensor_data}. Detection: {detection_result}. Crop: {crop_type}. Region: {location}. Season: {season}. Respond ONLY in JSON with keys: primary_pest (string with English and Hindi name), scientific_name, confidence (float), severity (MILD/MODERATE/SEVERE), damage_type, life_stage, alternative_pests (list max 2), distinctive_markers (list), economic_threshold_breached (bool)."""


def _parse_json(text):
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


def run(api_key, model_name, sensor_data, detection_result, crop_type, location, season):
    genai.configure(api_key=api_key)
    prompt = SYSTEM_PROMPT.format(
        sensor_data=json.dumps(sensor_data, indent=2),
        detection_result=json.dumps(detection_result, indent=2),
        crop_type=crop_type,
        location=location,
        season=season,
    )
    model = genai.GenerativeModel(model_name)
    last_err = None
    for attempt in range(4):
        try:
            resp = model.generate_content(prompt)
            result = _parse_json(resp.text)
            if result:
                return {"success": True, "data": result}
            return {"success": True, "data": {"primary_pest": "Unknown", "scientific_name": "N/A", "confidence": 0.3, "severity": "MILD", "damage_type": "N/A", "life_stage": "N/A", "alternative_pests": [], "distinctive_markers": [], "economic_threshold_breached": False}}
        except Exception as e:
            last_err = str(e)
            time.sleep(2 ** attempt)
    return {"success": False, "error": last_err}


def demo_result(sensor_data=None, det_data=None):
    """Return realistic demo data for diagnosis agent."""
    alert_level = det_data.get("alert_level", "NONE") if det_data else "NONE"
    
    if alert_level == "NONE":
        return {
            "success": True,
            "data": {
                "primary_pest": "No Threat Detected / कोई खतरा नहीं",
                "scientific_name": "N/A",
                "confidence": 0.99,
                "severity": "NONE",
                "damage_type": "None",
                "life_stage": "N/A",
                "alternative_pests": [],
                "distinctive_markers": ["Normal plant morphology", "Healthy VOC profile"],
                "economic_threshold_breached": False
            }
        }

    return {
        "success": True,
        "data": {
            "primary_pest": "Aphid / मोयला (Aphid)",
            "scientific_name": "Aphis gossypii",
            "confidence": 0.88,
            "severity": "SEVERE",
            "damage_type": "Phloem-feeding causing leaf curl and honeydew secretion.",
            "life_stage": "Mixed colony with wingless adults and nymphs.",
            "alternative_pests": [
                {"name": "Whitefly / सफेद मक्खी", "scientific_name": "Bemisia tabaci", "confidence": 0.45}
            ],
            "distinctive_markers": [
                "Clustered colonies on leaf undersides",
                "Honeydew deposits",
                "Leaf curling"
            ],
            "economic_threshold_breached": True
        }
    }
