import os
import sys

# Ensure cybershield_ai is in the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from ml.pipeline import train_models, load_models, predict_single
except ImportError:
    from pipeline import train_models, load_models, predict_single

if __name__ == "__main__":
    print("--------------------------------------------------")
    print("🛡️  CyberShield AI - Training & Validation CLI  🛡️")
    print("--------------------------------------------------")
    
    # Train both Isolation Forest & XGBoost Models
    train_models()
    
    # Load and test
    print("\n🔍 Validating loaded model predictions on test vectors...")
    models = load_models()
    
    # Test case 1: normal transaction
    test_normal = predict_single(
        amount=15.50,
        login_frequency=1,
        time=12,
        country="US",
        browser="Chrome",
        vpn_used=0,
        new_device=0,
        failed_logins=0
    )
    print(f"✅ Normal purchase test prediction: {test_normal}")
    
    # Test case 2: extreme fraud anomaly
    test_fraud = predict_single(
        amount=15000.00,
        login_frequency=12,
        time=3,
        country="RU",
        browser="Python-Requests",
        vpn_used=1,
        new_device=1,
        failed_logins=1
    )
    print(f"🚨 Anomalous fraud test prediction: {test_fraud}")
    print("--------------------------------------------------")
    print("🎉 Training CLI execution completed successfully!")
