import joblib
import os
import pandas as pd
import numpy as np

def load_models():
    """Load the trained machine learning models."""
    temp_model_path = 'models/temp_model.pkl'
    rain_model_path = 'models/rain_model.pkl'
    
    if os.path.exists(temp_model_path) and os.path.exists(rain_model_path):
        temp_model = joblib.load(temp_model_path)
        rain_model = joblib.load(rain_model_path)
        return temp_model, rain_model
    else:
        return None, None

def predict_future_weather(current_weather_data):
    """
    Predict next day's temperature and rain probability using current weather.
    Expected features: 'Temperature_C', 'Humidity_pct', 'Cloud_Coverage_pct', 'Wind_Speed_kmh', 'Pressure_hPa'
    """
    temp_model, rain_model = load_models()
    
    if not temp_model or not rain_model:
        return None, None
        
    # Extract features from the current weather dictionary
    # OpenWeatherMap current weather format or our mock format
    temp_c = current_weather_data['main']['temp']
    humidity = current_weather_data['main']['humidity']
    cloud_coverage = current_weather_data['clouds']['all']
    wind_speed = current_weather_data['wind']['speed'] * 3.6 # Convert m/s to km/h
    pressure = current_weather_data['main']['pressure']
    
    features = pd.DataFrame([{
        'Temperature_C': temp_c,
        'Humidity_pct': humidity,
        'Cloud_Coverage_pct': cloud_coverage,
        'Wind_Speed_kmh': wind_speed,
        'Pressure_hPa': pressure
    }])
    
    # Predict next day
    next_day_temp = temp_model.predict(features)[0]
    next_day_rain_prob = rain_model.predict(features)[0]
    
    return round(next_day_temp, 2), round(max(0, min(100, next_day_rain_prob)), 2)
