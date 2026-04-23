import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

def train_models():
    data_path = 'historical_weather.csv'
    if not os.path.exists(data_path):
        print("Data file not found. Please run data_generator.py first.")
        return
        
    df = pd.read_csv(data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Feature Engineering: 
    # Let's predict tomorrow's values based on today's values
    df['Next_Day_Temp'] = df['Temperature_C'].shift(-1)
    df['Next_Day_Rain_Prob'] = df['Rain_Probability_pct'].shift(-1)
    
    df = df.dropna()
    
    features = ['Temperature_C', 'Humidity_pct', 'Cloud_Coverage_pct', 'Wind_Speed_kmh', 'Pressure_hPa']
    
    X = df[features]
    y_temp = df['Next_Day_Temp']
    y_rain = df['Next_Day_Rain_Prob']
    
    # Split data
    X_train, X_test, y_temp_train, y_temp_test = train_test_split(X, y_temp, test_size=0.2, random_state=42)
    _, _, y_rain_train, y_rain_test = train_test_split(X, y_rain, test_size=0.2, random_state=42)
    
    print("Training Temperature Model (Linear Regression)...")
    temp_model = LinearRegression()
    temp_model.fit(X_train, y_temp_train)
    
    temp_preds = temp_model.predict(X_test)
    print(f"Temperature Model MSE: {mean_squared_error(y_temp_test, temp_preds):.2f}")
    print(f"Temperature Model R2: {r2_score(y_temp_test, temp_preds):.2f}")
    
    print("\nTraining Rain Probability Model (Random Forest)...")
    rain_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rain_model.fit(X_train, y_rain_train)
    
    rain_preds = rain_model.predict(X_test)
    print(f"Rain Model MSE: {mean_squared_error(y_rain_test, rain_preds):.2f}")
    print(f"Rain Model R2: {r2_score(y_rain_test, rain_preds):.2f}")
    
    # Save models
    os.makedirs('models', exist_ok=True)
    joblib.dump(temp_model, 'models/temp_model.pkl')
    joblib.dump(rain_model, 'models/rain_model.pkl')
    print("\nModels saved to 'models/' directory.")

if __name__ == "__main__":
    train_models()
