"""Hyperspectral imaging sensor simulator."""
import random
from datetime import datetime


def read(simulate_pest_event=False):
    """Return simulated hyperspectral readings.
    
    Healthy NDVI: 0.6-0.9. Stressed: 0.2-0.5.
    """
    try:
        if simulate_pest_event:
            ndvi = round(random.uniform(0.2, 0.45), 3)
            red_edge = round(random.uniform(0.3, 0.6), 3)
            moisture_stress = round(random.uniform(0.5, 0.9), 3)
            chlorophyll = round(random.uniform(15.0, 30.0), 1)
            anomaly = True
        else:
            ndvi = round(random.uniform(0.65, 0.88), 3)
            red_edge = round(random.uniform(1.0, 2.5), 3)
            moisture_stress = round(random.uniform(0.05, 0.25), 3)
            chlorophyll = round(random.uniform(35.0, 55.0), 1)
            anomaly = False

        return {
            "sensor_id": "HYPER-001",
            "timestamp": datetime.now().isoformat(),
            "ndvi": ndvi,
            "red_edge_ci": red_edge,
            "moisture_stress_index": moisture_stress,
            "chlorophyll_content": chlorophyll,
            "reflectance_anomaly": anomaly,
        }
    except Exception:
        return {
            "sensor_id": "HYPER-001",
            "timestamp": datetime.now().isoformat(),
            "ndvi": 0.75,
            "red_edge_ci": 1.8,
            "moisture_stress_index": 0.1,
            "chlorophyll_content": 45.0,
            "reflectance_anomaly": False,
        }
