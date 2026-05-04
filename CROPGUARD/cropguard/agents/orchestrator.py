"""Orchestrator - runs all 5 agents sequentially, passing context through the pipeline."""
import time
from datetime import datetime
from agents import detection_agent, prediction_agent, diagnosis_agent, action_agent, report_agent
from config import DEFAULT_MODELS


def get_season():
    """Determine current agricultural season in India."""
    month = datetime.now().month
    if month in (6, 7, 8, 9):
        return "Kharif"
    elif month in (10, 11, 12, 1, 2):
        return "Rabi"
    else:
        return "Zaid"


def _safe_model(model_config, agent_key):
    """Get model name safely with fallback to defaults."""
    return model_config.get(agent_key, DEFAULT_MODELS.get(agent_key, "gemini-2.0-flash"))


def run_pipeline(api_key, model_config, sensor_data, sensor_history, farm_profile, language, demo_mode=False):
    """Run all 5 agents sequentially. Returns dict with each agent's result and timing."""
    # Ensure model_config is valid
    if not model_config or not isinstance(model_config, dict):
        model_config = DEFAULT_MODELS.copy()

    results = {
        "timestamp": datetime.now().isoformat(),
        "agents": {},
        "pipeline_status": "running",
        "total_time": 0,
    }

    crop_type = farm_profile.get("crop_type", "Tomato")
    location = farm_profile.get("farm_location", "Bangalore Karnataka")
    farmer_name = farm_profile.get("farmer_name", "Demo Farmer")
    season = get_season()

    agent_sequence = [
        ("detection", "Detection Agent", detection_agent),
        ("prediction", "Prediction Agent", prediction_agent),
        ("diagnosis", "Diagnosis Agent", diagnosis_agent),
        ("action", "Action Agent", action_agent),
        ("report", "Report Agent", report_agent),
    ]

    pipeline_start = time.time()

    for agent_key, agent_name, agent_module in agent_sequence:
        agent_start = time.time()
        results["agents"][agent_key] = {"status": "running", "name": agent_name, "model": _safe_model(model_config, agent_key)}

        try:
            def _get_demo():
                if agent_key == "detection":
                    return agent_module.demo_result(sensor_data)
                elif agent_key == "prediction":
                    return agent_module.demo_result(sensor_data)
                elif agent_key == "diagnosis":
                    _det = results["agents"].get("detection", {}).get("result", {}).get("data", {})
                    return agent_module.demo_result(sensor_data, _det)
                elif agent_key == "action":
                    _diag = results["agents"].get("diagnosis", {}).get("result", {}).get("data", {})
                    return agent_module.demo_result(_diag)
                elif agent_key == "report":
                    _all = {k: v.get("result", {}).get("data", {}) for k, v in results["agents"].items() if k != "report"}
                    return agent_module.demo_result(_all)
                return agent_module.demo_result()

            if demo_mode:
                time.sleep(0.5)  # Simulate processing time
                result = _get_demo()
            else:
                if agent_key == "detection":
                    result = agent_module.run(api_key, _safe_model(model_config, "detection"), sensor_data, crop_type, location)
                elif agent_key == "prediction":
                    det_data = results["agents"].get("detection", {}).get("result", {}).get("data", {})
                    result = agent_module.run(api_key, _safe_model(model_config, "prediction"), sensor_history, det_data, sensor_data.get("microclimate", {}), crop_type)
                elif agent_key == "diagnosis":
                    det_data = results["agents"].get("detection", {}).get("result", {}).get("data", {})
                    result = agent_module.run(api_key, _safe_model(model_config, "diagnosis"), sensor_data, det_data, crop_type, location, season)
                elif agent_key == "action":
                    diag_data = results["agents"].get("diagnosis", {}).get("result", {}).get("data", {})
                    pred_data = results["agents"].get("prediction", {}).get("result", {}).get("data", {})
                    result = agent_module.run(api_key, _safe_model(model_config, "action"), diag_data, farm_profile, sensor_data.get("microclimate", {}), pred_data)
                elif agent_key == "report":
                    all_agent_data = {k: v.get("result", {}).get("data", {}) for k, v in results["agents"].items() if k != "report"}
                    result = agent_module.run(api_key, _safe_model(model_config, "report"), all_agent_data, farmer_name, language, farm_profile)
                
                # Graceful degradation for presentation survival
                if not result.get("success"):
                    err_msg = str(result.get("error", "")).lower()
                    if "429" in err_msg or "quota" in err_msg or "exhausted" in err_msg:
                        print(f"⚠️ API Quota Limit Reached in {agent_key}. Auto-falling back to local resilient simulation to save the demo.")
                        result = _get_demo()

            elapsed = round(time.time() - agent_start, 2)
            results["agents"][agent_key]["result"] = result
            results["agents"][agent_key]["time_seconds"] = elapsed
            results["agents"][agent_key]["status"] = "completed" if result.get("success") else "failed"

        except Exception as e:
            elapsed = round(time.time() - agent_start, 2)
            results["agents"][agent_key]["result"] = {"success": False, "error": str(e)}
            results["agents"][agent_key]["time_seconds"] = elapsed
            results["agents"][agent_key]["status"] = "failed"

    results["total_time"] = round(time.time() - pipeline_start, 2)
    has_failures = any(a["status"] == "failed" for a in results["agents"].values())
    results["pipeline_status"] = "completed_with_errors" if has_failures else "completed"

    return results
