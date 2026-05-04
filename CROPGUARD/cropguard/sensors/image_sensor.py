"""Image analysis sensor simulator."""
import random
from datetime import datetime


def read(simulate_pest_event=False):
    """Return simulated image analysis readings."""
    try:
        if simulate_pest_event:
            leaf_dmg = round(random.uniform(15.0, 45.0), 1)
            discolor = True
            lesions = random.randint(8, 30)
            pest_vis = True
            conf = round(random.uniform(0.7, 0.95), 2)
            health = round(random.uniform(25.0, 50.0), 1)
        else:
            leaf_dmg = round(random.uniform(0.0, 5.0), 1)
            discolor = False
            lesions = random.randint(0, 2)
            pest_vis = False
            conf = round(random.uniform(0.1, 0.3), 2)
            health = round(random.uniform(75.0, 98.0), 1)

        return {
            "sensor_id": "IMG-001",
            "timestamp": datetime.now().isoformat(),
            "leaf_damage_pct": leaf_dmg,
            "discoloration_detected": discolor,
            "lesion_count": lesions,
            "pest_visible": pest_vis,
            "confidence_score": conf,
            "crop_health_score": health,
        }
    except Exception:
        return {
            "sensor_id": "IMG-001",
            "timestamp": datetime.now().isoformat(),
            "leaf_damage_pct": 2.0,
            "discoloration_detected": False,
            "lesion_count": 0,
            "pest_visible": False,
            "confidence_score": 0.15,
            "crop_health_score": 90.0,
        }
