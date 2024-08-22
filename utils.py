import json
import os

def load_last_settings():
    if os.path.exists('last_settings.json'):
        with open('last_settings.json', 'r') as f:
            return json.load(f)
    return {
        "point1": {"lat": 30.368449, "lon": -98.0621764, "height": 2},
        "point2": {"lat": 30.378449, "lon": -98.0721764, "height": 2}
    }

def save_settings(settings):
    with open('last_settings.json', 'w') as f:
        json.dump(settings, f)

