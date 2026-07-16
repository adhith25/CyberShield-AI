import os
import random
import datetime
import numpy as np
import pandas as pd
import joblib
from typing import Dict, Any, List, Optional, Tuple

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder, MinMaxScaler
from sklearn.ensemble import IsolationForest
import xgboost as xgb

# File directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "ml", "models")
DATA_DIR = os.path.join(BASE_DIR, "data")
RAW_DATA_DIR = os.path.join(DATA_DIR, "raw")

# Feature order
FEATURES_ORDER = ['amount', 'login_frequency', 'time', 'country', 'browser', 'vpn_used', 'new_device', 'failed_logins']

def generate_synthetic_data(num_samples: int = 1200) -> pd.DataFrame:
    """
    Generates a high-fidelity synthetic dataset mimicking typical transaction patterns and
    malicious security anomalies for training.
    """
    np.random.seed(42)
    random.seed(42)

    records = []
    
    # Countries and browser pools
    countries_normal = ["US", "DE", "UK", "FR", "CA", "JP", "AU"]
    countries_anomalous = ["RU", "CN", "KP", "US", "DE", "UA"]
    
    browsers_normal = ["Chrome", "Safari", "Firefox"]
    browsers_anomalous = ["Python-Requests", "Nmap", "Chrome", "Firefox"]

    # Let's generate about 90% normal transactions and 10% anomalous/fraudulent
    num_fraud = int(num_samples * 0.10)
    num_normal = num_samples - num_fraud

    # 1. Normal Transactions
    for _ in range(num_normal):
        amount = round(float(np.random.exponential(scale=80.0) + 5.0), 2)
        amount = min(amount, 4500.0) # cap normal transactions
        login_frequency = int(np.random.poisson(lam=1.8) + 1)
        vpn_used = 1 if random.random() < 0.05 else 0
        new_device = 1 if random.random() < 0.08 else 0
        country = random.choice(countries_normal)
        browser = random.choice(browsers_normal)
        
        # Hours: peak during daytime hours (9 AM - 9 PM)
        time = int(np.clip(np.random.normal(loc=14.0, scale=4.0), 0, 23))
        failed_logins = 1 if random.random() < 0.03 else 0
        
        records.append({
            "amount": amount,
            "login_frequency": login_frequency,
            "vpn_used": vpn_used,
            "new_device": new_device,
            "country": country,
            "browser": browser,
            "time": time,
            "failed_logins": failed_logins,
            "is_fraud": 0
        })

    # 2. Fraudulent/Anomalous Transactions
    for _ in range(num_fraud):
        amount = round(float(np.random.uniform(5000.0, 35000.0)), 2)
        login_frequency = int(np.random.poisson(lam=6.5) + 2)
        vpn_used = 1 if random.random() < 0.85 else 0
        new_device = 1 if random.random() < 0.75 else 0
        country = random.choice(countries_anomalous)
        browser = random.choice(browsers_anomalous)
        
        # Off-hours: evening or early morning
        time = random.choice([0, 1, 2, 3, 4, 5, 21, 22, 23])
        failed_logins = 1 if random.random() < 0.70 else 0
        
        records.append({
            "amount": amount,
            "login_frequency": login_frequency,
            "vpn_used": vpn_used,
            "new_device": new_device,
            "country": country,
            "browser": browser,
            "time": time,
            "failed_logins": failed_logins,
            "is_fraud": 1
        })

    df = pd.DataFrame(records)
    # Shuffle the dataset
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df

def train_models() -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Loads/generates training dataset, preprocesses features, trains Isolation Forest and XGBoost Classifier,
    and saves both models and preprocessors.
    """
    print("🤖 Starting Model Training Pipeline...")
    
    # 1. Load training dataset (generate and save if not already existing)
    csv_path = os.path.join(RAW_DATA_DIR, "training_data.csv")
    if os.path.exists(csv_path):
        print(f"📂 Loading existing training dataset from {csv_path}...")
        df = pd.read_csv(csv_path)
    else:
        print("🌱 Creating a new high-fidelity synthetic training dataset...")
        df = generate_synthetic_data()
        os.makedirs(RAW_DATA_DIR, exist_ok=True)
        df.to_csv(csv_path, index=False)
        print(f"💾 Saved training dataset to {csv_path}")

    # Separate features and target
    X = df[FEATURES_ORDER]
    y = df['is_fraud']

    # 2. Preprocess features
    # Standardizer for numerical features and OneHotEncoder for categoricals
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), ['amount', 'login_frequency', 'time']),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), ['country', 'browser']),
            ('bin', 'passthrough', ['vpn_used', 'new_device', 'failed_logins'])
        ]
    )
    
    X_processed = preprocessor.fit_transform(X)

    # 3. Train Isolation Forest (unsupervised anomaly detection)
    print("🌲 Training Isolation Forest...")
    iso_forest = IsolationForest(contamination=0.10, random_state=42)
    iso_forest.fit(X_processed)

    # Fit MinMaxScaler on the negative score_samples to translate them to [0, 100]
    raw_scores = -iso_forest.score_samples(X_processed)  # higher means more anomalous
    anomaly_scaler = MinMaxScaler(feature_range=(0.0, 100.0))
    anomaly_scaler.fit(raw_scores.reshape(-1, 1))

    # 4. Train XGBoost (supervised classification)
    print("🚀 Training XGBoost Classifier...")
    xgb_classifier = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.1,
        random_state=42,
        eval_metric='logloss'
    )
    xgb_classifier.fit(X_processed, y)

    # 5. Save all models and preprocessors
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    joblib.dump(preprocessor, os.path.join(MODELS_DIR, "preprocessor.joblib"))
    joblib.dump(iso_forest, os.path.join(MODELS_DIR, "isolation_forest.joblib"))
    joblib.dump(anomaly_scaler, os.path.join(MODELS_DIR, "anomaly_scaler.joblib"))
    joblib.dump(xgb_classifier, os.path.join(MODELS_DIR, "xgboost.joblib"))
    
    print("🎉 All models, scaler, and preprocessors saved successfully!")
    return {"status": "success"}, {"status": "success"}

# Global cache for loaded models
_models_cache = {}

def load_models() -> Dict[str, Any]:
    """
    Loads trained models and preprocessors from the models directory.
    If they do not exist, runs the training pipeline first.
    """
    global _models_cache
    if _models_cache:
        return _models_cache

    required_files = [
        "preprocessor.joblib",
        "isolation_forest.joblib",
        "anomaly_scaler.joblib",
        "xgboost.joblib"
    ]
    
    missing = False
    for filename in required_files:
        if not os.path.exists(os.path.join(MODELS_DIR, filename)):
            missing = True
            break
            
    if missing:
        print("⚠️ Missing some trained models. Re-training from pipeline...")
        train_models()

    try:
        _models_cache = {
            "preprocessor": joblib.load(os.path.join(MODELS_DIR, "preprocessor.joblib")),
            "iso_forest": joblib.load(os.path.join(MODELS_DIR, "isolation_forest.joblib")),
            "anomaly_scaler": joblib.load(os.path.join(MODELS_DIR, "anomaly_scaler.joblib")),
            "xgb_classifier": joblib.load(os.path.join(MODELS_DIR, "xgboost.joblib"))
        }
        print("✅ Models loaded successfully into memory cache.")
    except Exception as e:
        print(f"❌ Error loading models: {e}. Triggering re-train fallback...")
        train_models()
        _models_cache = {
            "preprocessor": joblib.load(os.path.join(MODELS_DIR, "preprocessor.joblib")),
            "iso_forest": joblib.load(os.path.join(MODELS_DIR, "isolation_forest.joblib")),
            "anomaly_scaler": joblib.load(os.path.join(MODELS_DIR, "anomaly_scaler.joblib")),
            "xgb_classifier": joblib.load(os.path.join(MODELS_DIR, "xgboost.joblib"))
        }
        
    return _models_cache

def extract_browser(ua_str: Optional[str]) -> str:
    """
    Helper function to parse standard/programmatic browser agent classes.
    """
    if not ua_str:
        return "Chrome"
    ua_lower = str(ua_str).lower()
    if "nmap" in ua_lower:
        return "Nmap"
    elif "python" in ua_lower or "urllib" in ua_lower or "requests" in ua_lower:
        return "Python-Requests"
    elif "iphone" in ua_lower or "ipad" in ua_lower:
        return "Safari"
    elif "android" in ua_lower:
        return "Chrome"
    elif "firefox" in ua_lower:
        return "Firefox"
    elif "safari" in ua_lower:
        return "Safari"
    else:
        return "Chrome"

def predict_single(
    amount: float,
    login_frequency: int,
    time: int,
    country: str,
    browser: str,
    vpn_used: int,
    new_device: int,
    failed_logins: int
) -> Dict[str, Any]:
    """
    Runs both Isolation Forest (anomaly detection) and XGBoost (fraud probability/confidence)
    predictions on a single pre-extracted and cleaned input vector.
    """
    models = load_models()
    
    # 1. Create pandas DataFrame representing the single sample
    sample_df = pd.DataFrame([{
        "amount": amount,
        "login_frequency": login_frequency,
        "time": time,
        "country": country,
        "browser": browser,
        "vpn_used": vpn_used,
        "new_device": new_device,
        "failed_logins": failed_logins
    }], columns=FEATURES_ORDER)

    # 2. Transform features
    X_processed = models["preprocessor"].transform(sample_df)

    # 3. Isolation Forest Prediction (Anomaly Score)
    raw_anomaly_score = -models["iso_forest"].score_samples(X_processed)[0]
    anomaly_score = float(models["anomaly_scaler"].transform([[raw_anomaly_score]])[0][0])
    anomaly_score = min(max(anomaly_score, 0.0), 100.0)

    # 4. XGBoost Prediction (Fraud Probability & Confidence)
    prob_fraud = float(models["xgb_classifier"].predict_proba(X_processed)[0][1])
    
    # Calculate classifier confidence: certainty centered around 0.5 boundary
    # range: [50.0, 99.0]
    confidence = max(prob_fraud, 1.0 - prob_fraud) * 100.0
    confidence = min(max(confidence, 50.0), 99.0)

    return {
        "anomaly_score": round(anomaly_score, 1),
        "fraud_probability": round(prob_fraud, 3),
        "confidence": round(confidence, 1)
    }
