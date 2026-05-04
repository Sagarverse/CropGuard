"""VOC (Volatile Organic Compound) sensor simulator."""
import random
from datetime import datetime


def read(simulate_pest_event=False):
    """Return simulated VOC sensor readings.
    
    Healthy baseline: ethylene ~0.1 ppb.
    Pest event: ethylene >2 ppb with elevated stress markers.
    """
    try:
        if simulate_pest_event:
            ethylene = round(random.uniform(2.5, 8.0), 2)
            methyl_sal = round(random.uniform(1.5, 5.0), 2)
            hexanal = round(random.uniform(0.8, 3.0), 2)
            nonanal = round(random.uniform(0.5, 2.0), 2)
            stress = round(random.uniform(0.6, 0.95), 3)
        else:
            ethylene = round(random.uniform(0.05, 0.2), 3)
            methyl_sal = round(random.uniform(0.01, 0.1), 3)
            hexanal = round(random.uniform(0.01, 0.08), 3)
            nonanal = round(random.uniform(0.005, 0.05), 3)
            stress = round(random.uniform(0.02, 0.15), 3)

        return {
            "sensor_id": "VOC-001",
            "timestamp": datetime.now().isoformat(),
            "ethylene_ppb": ethylene,
            "methyl_salicylate_ppb": methyl_sal,
            "hexanal_ppb": hexanal,
            "nonanal_ppb": nonanal,
            "stress_index": stress,
        }
    except Exception:
        return {
            "sensor_id": "VOC-001",
            "timestamp": datetime.now().isoformat(),
            "ethylene_ppb": 0.1,
            "methyl_salicylate_ppb": 0.02,
            "hexanal_ppb": 0.03,
            "nonanal_ppb": 0.01,
            "stress_index": 0.05,
        }
