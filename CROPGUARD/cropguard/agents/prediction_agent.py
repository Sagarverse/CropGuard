"""Prediction Agent - forecasts 7-day pest migration risk."""
import json
import time
import re
import google.generativeai as genai


SYSTEM_PROMPT = """You are an agricultural pest migration forecasting specialist. Given sensor history and current detection, provide a 7-day pest migration forecast. History: {sensor_history_json}. Detection result: {detection_result}. Microclimate: {microclimate_data}. Crop: {crop_type}. Respond ONLY in JSON with keys: migration_risk (LOW/MEDIUM/HIGH), peak_risk_day (int 1-7), affected_area_estimate_acres (float), spread_direction (string), forecast_by_day (list of 7 strings), weather_influence (string), confidence (float)."""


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


def run(api_key, model_name, sensor_history, detection_result, microclimate_data, crop_type):
    genai.configure(api_key=api_key)
    prompt = SYSTEM_PROMPT.format(
        sensor_history_json=json.dumps(sensor_history[-5:] if sensor_history else [], indent=2),
        detection_result=json.dumps(detection_result, indent=2),
        microclimate_data=json.dumps(microclimate_data, indent=2),
        crop_type=crop_type,
    )
    model = genai.GenerativeModel(model_name)
    last_err = None
    for attempt in range(4):
        try:
            resp = model.generate_content(prompt)
            result = _parse_json(resp.text)
            if result:
                return {"success": True, "data": result}
            return {"success": True, "data": {"migration_risk": "MEDIUM", "peak_risk_day": 3, "affected_area_estimate_acres": 2.0, "spread_direction": "N/A", "forecast_by_day": [resp.text[:100]] + ["Forecast pending"] * 6, "weather_influence": "N/A", "confidence": 0.5}}
        except Exception as e:
            last_err = str(e)
            time.sleep(2 ** attempt)
    return {"success": False, "error": last_err}


def demo_result(sensor_data=None):
    """Return realistic demo data for prediction agent."""
    score = sensor_data.get("field_stress_score", 0.0) if sensor_data else 0.0
    voc_alert = sensor_data.get("voc", {}).get("stress_index", 0.0) > 0.4 if sensor_data else False
    img_alert = sensor_data.get("image", {}).get("pest_visible", False) if sensor_data else False
    pest_present = (score > 45) or voc_alert or img_alert
    
    if not pest_present:
        return {
            "success": True,
            "data": {
                "migration_risk": "LOW",
                "peak_risk_day": 0,
                "affected_area_estimate_acres": 0.0,
                "spread_direction": "None",
                "forecast_by_day": ["Day 1-7: No significant pest migration risk detected. Conditions stable."],
                "weather_influence": "Weather parameters are within normal seasonal variation. No risk-inducing anomalies.",
                "confidence": 0.95
            }
        }

    return {
        "success": True,
        "data": {
            "migration_risk": "HIGH",
            "peak_risk_day": 3,
            "affected_area_estimate_acres": 2.8,
            "spread_direction": "Southeast to Northwest",
            "forecast_by_day": [
                "Day 1: Current infestation zone expanding. Risk 72%.",
                "Day 2: Wind-aided dispersal likely. Risk 78%.",
                "Day 3: PEAK RISK 89%. Maximum spread potential.",
                "Day 4: Risk remains high at 82%.",
                "Day 5: Risk 70% with intervention.",
                "Day 6: Risk 58%. Predators responding.",
                "Day 7: Risk stabilizes at 45% with intervention."
            ],
            "weather_influence": "High humidity and temperatures create optimal aphid reproduction conditions.",
            "confidence": 0.84
        }
    }
