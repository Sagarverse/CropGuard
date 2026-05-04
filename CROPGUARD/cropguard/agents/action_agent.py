"""Action Agent - generates IPM intervention plan."""
import json
import time
import re
import google.generativeai as genai

SYSTEM_PROMPT = """You are a certified integrated pest management specialist. Generate a precise intervention plan for a smallholder farmer with limited budget. Diagnosed pest: {diagnosis_result}. Farm: {farm_profile}. Conditions: {microclimate_data}. Forecast: {prediction_result}. Respond ONLY in JSON with keys: urgency (IMMEDIATE/WITHIN_24H/WITHIN_48H/MONITOR), primary_action (string), spray_recommendation (dict with pesticide_name, concentration, volume_per_acre, timing, safety_precautions list), biological_controls (list), gps_zones (list), cost_estimate_inr (float), estimated_yield_loss_inr (float), expected_effectiveness (string), follow_up_actions (list), do_not_do (list)."""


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


def run(api_key, model_name, diagnosis_result, farm_profile, microclimate_data, prediction_result):
    genai.configure(api_key=api_key)
    prompt = SYSTEM_PROMPT.format(
        diagnosis_result=json.dumps(diagnosis_result, indent=2),
        farm_profile=json.dumps(farm_profile, indent=2),
        microclimate_data=json.dumps(microclimate_data, indent=2),
        prediction_result=json.dumps(prediction_result, indent=2),
    )
    model = genai.GenerativeModel(model_name)
    last_err = None
    for attempt in range(4):
        try:
            resp = model.generate_content(prompt)
            result = _parse_json(resp.text)
            if result:
                return {"success": True, "data": result}
            return {"success": True, "data": {"urgency": "WITHIN_24H", "primary_action": resp.text[:200], "spray_recommendation": {}, "biological_controls": [], "gps_zones": [], "cost_estimate_inr": 0, "expected_effectiveness": "N/A", "follow_up_actions": [], "do_not_do": []}}
        except Exception as e:
            last_err = str(e)
            time.sleep(2 ** attempt)
    return {"success": False, "error": last_err}


def demo_result(diag_data=None):
    """Return realistic demo data for action agent."""
    urgency = diag_data.get("severity", "NONE") if diag_data else "NONE"
    
    if urgency == "NONE":
        return {
            "success": True,
            "data": {
                "urgency": "MONITOR",
                "primary_action": "Maintain standard irrigation and nutrient schedule. No immediate pest intervention required.",
                "spray_recommendation": {},
                "biological_controls": ["Continue monitoring yellow sticky traps daily"],
                "gps_zones": [],
                "cost_estimate_inr": 0.0,
                "estimated_yield_loss_inr": 0.0,
                "expected_effectiveness": "N/A",
                "follow_up_actions": ["Routine scouting in 7 days"],
                "do_not_do": ["Do not apply pesticides preemptively"]
            }
        }

    return {
        "success": True,
        "data": {
            "urgency": "IMMEDIATE",
            "primary_action": "Apply neem oil spray immediately.",
            "spray_recommendation": {
                "pesticide_name": "Neem Oil",
                "concentration": "3ml/L",
                "volume_per_acre": "200L",
                "timing": "Evening",
                "safety_precautions": ["Wear gloves"]
            },
            "biological_controls": ["Release Chrysoperla larvae"],
            "gps_zones": [{"zone": "A2-Center", "priority": "CRITICAL", "area_acres": 0.8}],
            "cost_estimate_inr": 2850.0,
            "estimated_yield_loss_inr": 45000.0,
            "expected_effectiveness": "85-90% reduction",
            "follow_up_actions": ["Repeat in 7 days"],
            "do_not_do": ["Do not use synthetic pyrethroids"]
        }
    }
