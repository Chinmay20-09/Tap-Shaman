import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import os

def train_baseline_model():
    print("🧠 Initializing AI Climate Doctor: ML Baseline...")
    
    # 1. Load the Data
    data_path = os.path.join('data', 'raw', 'mumbai_lst_features.csv')
    
    if not os.path.exists(data_path):
        print(f"❌ Error: Could not find data at {data_path}")
        print("Did you download the CSV from Google Drive and put it in data/raw/?")
        return

    print("Loading satellite data...")
    df = pd.read_csv(data_path)
    
    # 2. Clean the Data
    # GEE sometimes exports pixels outside the exact boundary as NaN (Not a Number)
    initial_rows = len(df)
    df = df.dropna(subset=['LST_Celsius', 'NDVI', 'NDBI'])
    print(f"Cleaned data: Kept {len(df)} valid pixels out of {initial_rows}.")

    # 3. Define Features (X) and Target (y)
    # The AI learns how Trees (NDVI) and Concrete (NDBI) affect Heat (LST)
    X = df[['NDVI', 'NDBI']]
    y = df['LST_Celsius']

    # 4. Split into Training and Testing sets (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Training AI on {len(X_train)} data points...")

    # 5. Train the Random Forest
    rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)

    os.makedirs(os.path.join('data', 'processed'), exist_ok=True)
    joblib.dump(rf_model, os.path.join('data', 'processed', 'rf_model.joblib'))

    # 6. Evaluate the Model
    predictions = rf_model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    print("\n📊 --- DIAGNOSIS RESULTS ---")
    print(f"Mean Squared Error: {mse:.2f} °C (Lower is better)")
    print(f"Accuracy (R2 Score): {r2:.2f} (1.0 is perfect)")

    # 7. Feature Importance (The cool part!)
    importances = rf_model.feature_importances_
    print("\n🌳 vs 🏢 --- WHAT DRIVES THE HEAT? ---")
    print(f"Impact of Trees (NDVI): {importances[0]*100:.1f}%")
    print(f"Impact of Concrete (NDBI): {importances[1]*100:.1f}%")
    
    print("\n✅ Baseline Model Complete! Ready to connect to the dashboard.")

if __name__ == "__main__":
    train_baseline_model()