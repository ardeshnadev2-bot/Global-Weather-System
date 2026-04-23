import requests
import streamlit as st

@st.cache_data(ttl=86400) # Cache for 1 day
def get_all_countries():
    """Fetch all countries."""
    url = "https://countriesnow.space/api/v0.1/countries/states"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json().get('data', [])
            return [item['name'] for item in data]
        return []
    except Exception as e:
        print(f"Error fetching countries: {e}")
        return []

@st.cache_data(ttl=86400)
def get_states_for_country(country_name):
    """Fetch states for a specific country."""
    url = "https://countriesnow.space/api/v0.1/countries/states"
    try:
        response = requests.post(url, json={"country": country_name})
        if response.status_code == 200:
            data = response.json().get('data', {}).get('states', [])
            return [item['name'] for item in data]
        return []
    except Exception as e:
        print(f"Error fetching states: {e}")
        return []

@st.cache_data(ttl=86400)
def get_cities_for_state(country_name, state_name):
    """Fetch cities for a specific state in a country."""
    url = "https://countriesnow.space/api/v0.1/countries/state/cities"
    try:
        response = requests.post(url, json={"country": country_name, "state": state_name})
        if response.status_code == 200:
            return response.json().get('data', [])
        return []
    except Exception as e:
        print(f"Error fetching cities: {e}")
        return []

@st.cache_data(ttl=86400)
def get_cities_for_country(country_name):
    """Fallback: Fetch all cities for a country if state is not provided."""
    url = "https://countriesnow.space/api/v0.1/countries/cities"
    try:
        response = requests.post(url, json={"country": country_name})
        if response.status_code == 200:
            return response.json().get('data', [])
        return []
    except Exception as e:
        return []
