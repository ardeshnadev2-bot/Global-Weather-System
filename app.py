import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import weather_api
import predictor
import location_utils

# Must be the first Streamlit command
st.set_page_config(page_title="Global Weather System", page_icon="🌤", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for Glassmorphism and Premium Design
st.markdown("""
<style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: white;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 20px;
        margin-bottom: 20px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.3);
    }
    
    /* Text Styles */
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        background: -webkit-linear-gradient(#fff, #a1c4fd);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        font-size: 1rem;
        font-weight: 300;
        color: #b0c4de;
        margin-top: 5px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .city-header {
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 0;
        animation: fadeInDown 1s ease;
    }
    
    .weather-desc {
        font-size: 1.5rem;
        font-weight: 300;
        color: #e0e0e0;
        text-transform: capitalize;
        margin-top: -10px;
        margin-bottom: 30px;
    }
    
    /* Animations */
    @keyframes fadeInDown {
        0% { opacity: 0; transform: translateY(-20px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .alert-card {
        background: rgba(255, 50, 50, 0.2);
        border: 1px solid rgba(255, 50, 50, 0.5);
        animation: pulse 2s infinite;
    }
    
    /* Customization for Streamlit elements */
    .stTextInput > div > div > input {
        background-color: rgba(255, 255, 255, 0.1);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to display glass cards
def display_metric_card(title, value, icon):
    st.markdown(f"""
    <div class="glass-card">
        <h3 style="margin:0; font-size: 2rem;">{icon}</h3>
        <p class="metric-value">{value}</p>
        <p class="metric-label">{title}</p>
    </div>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 🌍 Global Settings")
    
    countries = location_utils.get_all_countries()
    default_country_idx = countries.index("United Kingdom") if "United Kingdom" in countries else 0
    selected_country = st.selectbox("Select Country", options=countries, index=default_country_idx if countries else 0)
    
    states = []
    cities = []
    selected_state = None
    selected_city = None
    
    if selected_country:
        states = location_utils.get_states_for_country(selected_country)
        if states:
            selected_state = st.selectbox("Select State", options=["-- Select State --"] + states)
            if selected_state and selected_state != "-- Select State --":
                cities = location_utils.get_cities_for_state(selected_country, selected_state)
        else:
            cities = location_utils.get_cities_for_country(selected_country)
            
        if cities:
            selected_city = st.selectbox("Select City", options=["-- Select City --"] + cities)
            
    # Determine the final query string
    city_input = None
    if selected_city and selected_city != "-- Select City --":
        city_input = f"{selected_city},{selected_country}"
    elif selected_state and selected_state != "-- Select State --":
        city_input = f"{selected_state},{selected_country}"
    else:
        city_input = selected_country
    
    st.markdown("---")
    st.markdown("### AI Predictions 🤖")
    st.info("The system uses a Random Forest and Linear Regression model trained on historical weather patterns to forecast future trends.")
    
    st.markdown("---")
    st.markdown("### Features")
    st.markdown("- 🌡 Live Weather")
    st.markdown("- 📈 Interactive Charts")
    st.markdown("- 🧠 ML Forecasts")
    st.markdown("- 🚨 Extreme Weather Alerts")

# Fetch Data
if city_input:
    with st.spinner("Fetching real-time atmospheric data..."):
        current_data = weather_api.get_current_weather(city_input)
        forecast_data = weather_api.get_forecast(city_input)

    if current_data and forecast_data:
        # Check for Alerts
        alerts = []
        temp = current_data['main']['temp']
        wind_speed = current_data['wind']['speed'] * 3.6 # km/h
        
        if temp > 35:
            alerts.append("🔥 HEATWAVE WARNING: Temperatures exceeding 35°C.")
        elif temp < 0:
            alerts.append("❄ FREEZE WARNING: Temperatures below 0°C.")
        if wind_speed > 60:
            alerts.append(f"🌪 STORM WARNING: High winds detected ({wind_speed:.1f} km/h).")

        if alerts:
            for alert in alerts:
                st.markdown(f"""
                <div class="glass-card alert-card">
                    <h3 style="margin:0; color: #ffcccc;">{alert}</h3>
                </div>
                """, unsafe_allow_html=True)

        # Main Header
        col1, col2 = st.columns([2, 1])
        with col1:
            city_name = current_data.get('name', city_input)
            country = current_data['sys'].get('country', '')
            desc = current_data['weather'][0]['description']
            icon_code = current_data['weather'][0]['icon']
            icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png" if "mock" not in desc else "☁"
            
            st.markdown(f'<h1 class="city-header">{city_name}, {country}</h1>', unsafe_allow_html=True)
            st.markdown(f'<p class="weather-desc">{desc}</p>', unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"<div style='text-align: right; margin-top: 20px;'><h2 style='font-size: 3rem;'>{datetime.now().strftime('%H:%M')}</h2><p>{datetime.now().strftime('%A, %B %d, %Y')}</p></div>", unsafe_allow_html=True)

        # Metrics Row
        m1, m2, m3, m4, m5 = st.columns(5)
        with m1:
            display_metric_card("Temperature", f"{temp}°C", "🌡")
        with m2:
            display_metric_card("Humidity", f"{current_data['main']['humidity']}%", "💧")
        with m3:
            display_metric_card("Wind Speed", f"{wind_speed:.1f} km/h", "💨")
        with m4:
            display_metric_card("Cloud Cover", f"{current_data['clouds']['all']}%", "☁")
        with m5:
            aqi = current_data.get('aqi', 1)
            aqi_label = ["Good", "Fair", "Moderate", "Poor", "Hazardous"][min(max(aqi-1, 0), 4)]
            display_metric_card("Air Quality", aqi_label, "🌍")

        st.markdown("---")
        
        # Machine Learning Predictions
        st.markdown("### 🧠 AI Future Outlook (Next 24 Hours)")
        col_pred1, col_pred2 = st.columns(2)
        
        next_day_temp, next_day_rain_prob = predictor.predict_future_weather(current_data)
        
        if next_day_temp is not None:
            with col_pred1:
                st.markdown(f"""
                <div class="glass-card" style="border-left: 5px solid #a8ff78;">
                    <h4 style="margin-bottom: 5px; color: #a8ff78;">Predicted Temperature</h4>
                    <h2 style="margin: 0; font-size: 2.5rem;">{next_day_temp}°C</h2>
                    <p style="color: #ccc; margin-top: 5px;">Model: Linear Regression</p>
                </div>
                """, unsafe_allow_html=True)
            with col_pred2:
                st.markdown(f"""
                <div class="glass-card" style="border-left: 5px solid #78ffd6;">
                    <h4 style="margin-bottom: 5px; color: #78ffd6;">Rain Probability</h4>
                    <h2 style="margin: 0; font-size: 2.5rem;">{next_day_rain_prob}%</h2>
                    <p style="color: #ccc; margin-top: 5px;">Model: Random Forest Regressor</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("Prediction models not found. Please run the training script first.")
        
        st.markdown("---")

        # Charts Section
        st.markdown("### 📊 Atmospheric Forecast Trends")
        
        # Process forecast data
        forecast_df = pd.DataFrame([
            {
                "Date": item["dt_txt"],
                "Temperature (°C)": item["main"]["temp"],
                "Humidity (%)": item["main"]["humidity"],
                "Wind Speed (km/h)": item["wind"]["speed"] * 3.6
            } for item in forecast_data["list"]
        ])
        
        tab1, tab2 = st.tabs(["🌡 Temperature Trend", "💧 Humidity & Wind"])
        
        with tab1:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=forecast_df['Date'], y=forecast_df['Temperature (°C)'],
                                mode='lines+markers',
                                name='Temperature',
                                line=dict(color='#ff9966', width=3),
                                marker=dict(size=8, color='#ff5e62')))
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(showgrid=False, color='white'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', color='white'),
                margin=dict(l=0, r=0, t=30, b=0),
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
            
        with tab2:
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=forecast_df['Date'], y=forecast_df['Humidity (%)'],
                                name='Humidity',
                                marker_color='rgba(54, 219, 219, 0.6)'))
            fig2.add_trace(go.Scatter(x=forecast_df['Date'], y=forecast_df['Wind Speed (km/h)'],
                                mode='lines+markers',
                                name='Wind Speed',
                                yaxis='y2',
                                line=dict(color='#ffd900', width=3)))
            
            fig2.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(showgrid=False, color='white'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)', color='white'),
                yaxis2=dict(overlaying='y', side='right', color='white'),
                barmode='group',
                margin=dict(l=0, r=0, t=30, b=0),
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig2, use_container_width=True)
            
        # Map
        st.markdown("### 🗺 Geographic Location")
        # Since we might not have lat/lon from mock data properly formatted for st.map, we will use geopy if needed or OpenWeatherMap coords.
        lat = current_data.get("coord", {}).get("lat", None)
        lon = current_data.get("coord", {}).get("lon", None)
        
        if lat and lon:
            map_data = pd.DataFrame({"lat": [lat], "lon": [lon]})
            st.map(map_data, zoom=10, use_container_width=True)
        else:
            # Fallback mock map data
            st.info("Displaying geographical region (Mock Coordinates).")
            map_data = pd.DataFrame({"lat": [51.5074], "lon": [-0.1278]}) # London default
            st.map(map_data, zoom=10, use_container_width=True)

    else:
        st.error("Failed to retrieve weather data. Please try another city.")
