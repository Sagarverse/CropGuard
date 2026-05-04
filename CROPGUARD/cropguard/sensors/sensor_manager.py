"""Sensor manager - aggregates all sensor readings."""
from datetime import datetime
from sensors import voc_sensor, hyperspectral_sensor, microclimate_sensor, image_sensor


def read_all(simulate_pest_event=False):
    """Read all 4 sensors and return unified dict with field_stress_score."""
    voc = voc_sensor.read(simulate_pest_event)
    hyper = hyperspectral_sensor.read(simulate_pest_event)
    micro = microclimate_sensor.read(simulate_pest_event)
    img = image_sensor.read(simulate_pest_event)

    # Weighted stress score (0-100)
    voc_stress = min(voc["stress_index"] * 100, 100)
    spectral_stress = max(0, (1 - hyper["ndvi"]) * 100)
    img_stress = img["leaf_damage_pct"] + (30 if img["pest_visible"] else 0)
    micro_stress = max(0, (micro["humidity_pct"] - 60) * 1.5) if micro["humidity_pct"] > 60 else 0

    field_stress = round(
        voc_stress * 0.30 + spectral_stress * 0.25 + img_stress * 0.30 + micro_stress * 0.15, 1
    )
    field_stress = min(max(field_stress, 0), 100)

    return {
        "timestamp": datetime.now().isoformat(),
        "voc": voc,
        "hyperspectral": hyper,
        "microclimate": micro,
        "image": img,
        "field_stress_score": field_stress,
        "alert_required": field_stress > 65,
        "active_sensors": 4,
    }
