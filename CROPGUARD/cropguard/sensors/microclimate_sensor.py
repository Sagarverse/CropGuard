"""Microclimate sensor simulator."""
import random
from datetime import datetime


def read(simulate_pest_event=False):
    """Return microclimate readings. Fetches real weather if not simulating."""
    import requests
    import streamlit as st
    try:
        if simulate_pest_event:
            temp = round(random.uniform(28.0, 36.0), 1)
            humidity = round(random.uniform(75.0, 95.0), 1)
            soil = round(random.uniform(55.0, 80.0), 1)
            wind = round(random.uniform(2.0, 8.0), 1)
            rain = round(random.uniform(5.0, 25.0), 1)
            vpd = round(random.uniform(0.3, 0.8), 2)
        else:
            # Try to fetch real weather based on farm location
            try:
                location = st.session_state.get("farm_location", "Bangalore")
                # Default coordinates for Bangalore
                lat, lon = 12.9716, 77.5946
                
                # Fetch actual weather
                weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,rain,wind_speed_10m"
                resp = requests.get(weather_url, timeout=3).json()
                current = resp["current"]
                
                temp = current["temperature_2m"]
                humidity = current["relative_humidity_2m"]
                wind = current["wind_speed_10m"]
                rain = current["rain"]
                soil = round(random.uniform(30.0, 55.0), 1) # Not commonly in simple APIs
                vpd = round(random.uniform(1.0, 2.5), 2)
            except Exception as e:
                print(f"Weather API fallback: {e}")
                temp = round(random.uniform(22.0, 30.0), 1)
                humidity = round(random.uniform(45.0, 70.0), 1)
                soil = round(random.uniform(30.0, 55.0), 1)
                wind = round(random.uniform(5.0, 15.0), 1)
                rain = round(random.uniform(0.0, 5.0), 1)
                vpd = round(random.uniform(1.0, 2.5), 2)

        return {
            "sensor_id": "MICRO-001",
            "timestamp": datetime.now().isoformat(),
            "temperature_c": temp,
            "humidity_pct": humidity,
            "soil_moisture_pct": soil,
            "wind_speed_kmh": wind,
            "rainfall_mm": rain,
            "vapor_pressure_deficit": vpd,
        }
    except Exception:
        return {
            "sensor_id": "MICRO-001",
            "timestamp": datetime.now().isoformat(),
            "temperature_c": 26.0,
            "humidity_pct": 60.0,
            "soil_moisture_pct": 40.0,
            "wind_speed_kmh": 10.0,
            "rainfall_mm": 2.0,
            "vapor_pressure_deficit": 1.5,
        }
