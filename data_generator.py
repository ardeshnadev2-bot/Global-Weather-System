import pandas as pd
import numpy as np
import os

def generate_synthetic_weather_data(filename="historical_weather.csv", days=3650):
    """
    Generate synthetic historical weather data for ML model training.
    Produces roughly 10 years of daily data.
    """
    np.random.seed(42)
    
    dates = pd.date_range(end=pd.Timestamp.today(), periods=days)
    
    # Base temperature varies by season (using a sine wave over the year)
    day_of_year = dates.dayofyear
    seasonal_temp = 15 + 15 * np.sin(2 * np.pi * (day_of_year - 100) / 365)
    
    # Adding daily noise
    temp_noise = np.random.normal(0, 3, days)
    temperature = seasonal_temp + temp_noise
    
    # Humidity tends to be negatively correlated with temperature, plus noise
    humidity = np.clip(80 - (temperature - 10) * 1.5 + np.random.normal(0, 10, days), 20, 100)
    
    # Cloud coverage: higher humidity -> more clouds
    cloud_coverage = np.clip(humidity + np.random.normal(0, 20, days), 0, 100)
    
    # Rain Probability: heavily dependent on humidity and cloud coverage
    rain_prob = np.clip((humidity * 0.5 + cloud_coverage * 0.5) + np.random.normal(0, 10, days), 0, 100)
    
    # Precipitation (mm) if it rains
    precipitation = np.where(rain_prob > 50, np.random.exponential(5, days), 0)
    
    # Wind Speed
    wind_speed = np.random.lognormal(mean=2, sigma=0.5, size=days)
    
    # Pressure
    pressure = np.random.normal(1013, 5, days)
    
    data = pd.DataFrame({
        'Date': dates,
        'Temperature_C': temperature,
        'Humidity_pct': humidity,
        'Cloud_Coverage_pct': cloud_coverage,
        'Wind_Speed_kmh': wind_speed,
        'Pressure_hPa': pressure,
        'Rain_Probability_pct': rain_prob,
        'Precipitation_mm': precipitation
    })
    
    data.to_csv(filename, index=False)
    print(f"Synthetic data saved to {filename} ({len(data)} records).")
    return data

if __name__ == "__main__":
    generate_synthetic_weather_data()
