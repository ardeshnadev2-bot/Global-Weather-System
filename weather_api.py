import requests
from datetime import datetime, timedelta

def get_coordinates(city_name):
    """Get latitude and longitude for a city using Open-Meteo Geocoding API."""
    # Handle the "City,Country" format properly
    search_query = city_name.split(",")[0].strip()
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={search_query}&count=1"
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        if "results" in data and len(data["results"]) > 0:
            return data["results"][0]["latitude"], data["results"][0]["longitude"], data["results"][0].get("country", "")
        return None, None, None
    except Exception as e:
        print(f"Error fetching coordinates: {e}")
        return None, None, None

def get_weather_description(code):
    """Convert WMO weather codes to human readable text."""
    weather_codes = {
        0: ("Clear sky", "01d"),
        1: ("Mainly clear", "02d"),
        2: ("Partly cloudy", "03d"),
        3: ("Overcast", "04d"),
        45: ("Fog", "50d"),
        48: ("Depositing rime fog", "50d"),
        51: ("Light drizzle", "09d"),
        53: ("Moderate drizzle", "09d"),
        55: ("Dense drizzle", "09d"),
        61: ("Slight rain", "10d"),
        63: ("Moderate rain", "10d"),
        65: ("Heavy rain", "10d"),
        71: ("Slight snow fall", "13d"),
        73: ("Moderate snow fall", "13d"),
        75: ("Heavy snow fall", "13d"),
        95: ("Thunderstorm", "11d"),
        96: ("Thunderstorm with light hail", "11d"),
        99: ("Thunderstorm with heavy hail", "11d")
    }
    return weather_codes.get(code, ("Unknown", "01d"))

def get_current_weather(city_input):
    """Fetch accurate real-time weather using Open-Meteo."""
    lat, lon, country = get_coordinates(city_input)
    if lat is None:
        return None

    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,cloud_cover,surface_pressure,wind_speed_10m&wind_speed_unit=kmh"
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        
        current = data["current"]
        desc, icon = get_weather_description(current["weather_code"])
        
        # Format as OpenWeatherMap to maintain compatibility with app.py
        return {
            "name": city_input.split(",")[0].capitalize(),
            "sys": {"country": country},
            "weather": [{"main": desc, "description": desc, "icon": icon}],
            "main": {
                "temp": current["temperature_2m"],
                "feels_like": current["apparent_temperature"],
                "pressure": current["surface_pressure"],
                "humidity": current["relative_humidity_2m"]
            },
            "wind": {"speed": current["wind_speed_10m"] / 3.6}, # Convert km/h back to m/s because app.py expects it
            "clouds": {"all": current["cloud_cover"]},
            "aqi": 1, # Mock AQI as Open-Meteo requires a separate Air Quality API
            "coord": {"lat": lat, "lon": lon}
        }
    except Exception as e:
        print(f"Error fetching current weather: {e}")
        return None

def get_forecast(city_input):
    """Fetch accurate forecast using Open-Meteo."""
    lat, lon, _ = get_coordinates(city_input)
    if lat is None:
        return None

    # Get hourly forecast for the next 5 days
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code&wind_speed_unit=kmh"
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        
        hourly = data["hourly"]
        forecast_list = []
        
        # We take every 3rd hour to mimic OpenWeatherMap's 3-hour interval (up to 40 records)
        for i in range(0, min(120, len(hourly["time"])), 3):
            dt_txt = hourly["time"][i].replace("T", " ") + ":00"
            desc, _ = get_weather_description(hourly["weather_code"][i])
            
            forecast_list.append({
                "dt_txt": dt_txt,
                "main": {
                    "temp": hourly["temperature_2m"][i],
                    "humidity": hourly["relative_humidity_2m"][i],
                },
                "weather": [{"main": desc}],
                "wind": {"speed": hourly["wind_speed_10m"][i] / 3.6} # m/s
            })
            
        return {"list": forecast_list, "city": {"name": city_input.split(",")[0].capitalize()}}
    except Exception as e:
        print(f"Error fetching forecast: {e}")
        return None
