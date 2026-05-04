"""Alert logger - stores alert history in session state."""
from datetime import datetime
import streamlit as st


def log_alert(severity, pest_name, action_taken, sensor_data=None):
    """Log an alert entry to database."""
    import database
    farmer_id = st.session_state.get("active_farmer_id")
    
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "severity": severity,
        "pest_name": pest_name,
        "action_taken": action_taken,
        "field_stress": sensor_data.get("field_stress_score", 0) if sensor_data else 0,
    }
    database.save_alert(farmer_id, entry["timestamp"], severity, pest_name, action_taken, sensor_data)
    return entry


def get_history():
    """Return alert history for active farmer."""
    import database
    farmer_id = st.session_state.get("active_farmer_id")
    return database.get_alerts(farmer_id=farmer_id)


def get_stats():
    """Return alert statistics for active farmer."""
    history = get_history()
    return {
        "total": len(history),
        "critical": sum(1 for a in history if a["severity"] == "CRITICAL"),
        "warning": sum(1 for a in history if a["severity"] == "WARNING"),
        "watch": sum(1 for a in history if a["severity"] == "WATCH"),
    }
