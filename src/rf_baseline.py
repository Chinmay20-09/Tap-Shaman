import pandas as pd
import joblib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def train_baseline_model():
    """Train a Random Forest baseline model for LST prediction.

    Returns:
        tuple: (model, metrics_dict) or raises FileNotFoundError.
    """
    print("🧠 Initializing AI Climate Doctor: ML Baseline...")

    # 1. Load the Data
    data_path = DATA_DIR / "raw" / "california_lst_features.csv"

    if not data_path.exists():
        raise FileNotFoundError(
            f"Could not find data at {data_path}. "
            "Download the CSV from Google Drive and put it in data/raw/."
        )

    print("Loading satellite data...")
    df = pd.read_csv(data_path)
    
    # 2. Clean the Data
    # GEE sometimes exports pixels outside the exact boundary as NaN
    initial_rows = len(df)
    df = df.dropna(subset=["LST_Celsius", "NDVI", "NDBI"])
    print(f"Cleaned data: Kept {len(df)} valid pixels out of {initial_rows}.")

    # 3. Define Features (X) and Target (y)
    X = df[["NDVI", "NDBI"]]
    y = df["LST_Celsius"]

    # 4. Split into Training and Testing sets (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    print(f"Training AI on {len(X_train)} data points...")

    # 5. Train the Random Forest
    rf_model = RandomForestRegressor(
        n_estimators=100, max_depth=10, random_state=42, n_jobs=-1
    )
    rf_model.fit(X_train, y_train)

    # 6. Save the Model
    model_dir = DATA_DIR / "processed"
    model_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(rf_model, model_dir / "rf_model.joblib")

    # 7. Evaluate the Model
    predictions = rf_model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    importances = rf_model.feature_importances_

    metrics = {
        "mse": mse,
        "r2": r2,
        "ndvi_importance": importances[0],
        "ndbi_importance": importances[1],
    }

    print("\n📊 --- DIAGNOSIS RESULTS ---")
    print(f"Mean Squared Error: {mse:.2f} °C (Lower is better)")
    print(f"Accuracy (R2 Score): {r2:.2f} (1.0 is perfect)")
    print("\n🌳 vs 🏢 --- WHAT DRIVES THE HEAT? ---")
    print(f"Impact of Trees (NDVI): {importances[0]*100:.1f}%")
    print(f"Impact of Concrete (NDBI): {importances[1]*100:.1f}%")
    print("\n✅ Baseline Model Complete! Ready to connect to the dashboard.")

    return rf_model, metrics


if __name__ == "__main__":
    train_baseline_model()