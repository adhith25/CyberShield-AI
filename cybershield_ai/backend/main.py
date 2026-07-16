import datetime
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

try:
    from .database import engine, Base, SessionLocal
    from .routes import router
    from . import models
except ImportError:
    from database import engine, Base, SessionLocal
    from routes import router
    import models

# Create database tables in SQLite/PostgreSQL
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CyberShield AI Backend",
    description="REST API service for the CyberShield AI clean architecture fraud evaluation platform.",
    version="1.0.0"
)

# CORS middleware config to allow interactive streaming with frontends/Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seeding script to populate realistic, high-fidelity security data on startup
def seed_database_if_empty():
    db = SessionLocal()
    try:
        # Check if database is already seeded
        if db.query(models.User).first() is not None:
            return
        
        print("🌱 Seeding database with high-fidelity cybersecurity and financial telemetry data...")
        
        # 1. Add Monitored Users
        u1 = models.User(
            id="USR_9921",
            email="usr_9921@cybershield.ai",
            role="operator",
            is_active=True
        )
        u2 = models.User(
            id="USR_4082",
            email="usr_4082@cybershield.ai",
            role="analyst",
            is_active=True
        )
        u3 = models.User(
            id="USR_3110",
            email="usr_3110@cybershield.ai",
            role="operator",
            is_active=True
        )
        db.add_all([u1, u2, u3])
        db.commit() # Commit users first so foreign keys succeed
        
        # 2. Add Cybersecurity Logs
        log1 = models.CybersecurityLog(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=45),
            ip_address="198.51.100.42",
            event_type="Credential Stuffing Detected",
            severity="medium",
            description="Automated login burst blocked by Rule ID: 404-X on cloud proxy gateway.",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
            location="Frankfurt, Germany",
            country="DE",
            status="BLOCKED",
            user_id="USR_9921"
        )
        
        log2 = models.CybersecurityLog(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=20),
            ip_address="203.0.113.88",
            event_type="Unauthorized Login Attempt",
            severity="critical",
            description="High Correlation: Swift credentials entered from anomalous IP block.",
            user_agent="Python-urllib/3.10",
            location="Shanghai, China",
            country="CN",
            status="BLOCKED",
            user_id=None
        )
        
        log3 = models.CybersecurityLog(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=15),
            ip_address="192.168.1.4",
            event_type="Device Fingerprint Mismatch",
            severity="high",
            description="Impossible Travel Flag: Authenticated device fingerprint mismatch in 15 min window.",
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X)",
            location="New York, USA",
            country="US",
            status="ALLOWED",
            user_id="USR_4082"
        )
        
        db.add_all([log1, log2, log3])
        db.commit()

        # 3. Add Transactions
        tx1 = models.Transaction(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=40),
            user_id="USR_9921",
            amount=150.00,
            merchant="Amazon Superstore",
            category="retail",
            location="Frankfurt, Germany",
            status="APPROVED"
        )
        
        tx2 = models.Transaction(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=5),
            user_id="USR_4082",
            amount=12400.00,
            merchant="Luxury Watches Ltd",
            category="financial",
            location="London, UK", # Geographical travel mismatch with New York US log
            status="DECLINED"
        )
        
        tx3 = models.Transaction(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=2),
            user_id="USR_3110",
            amount=42.50,
            merchant="Downtown Coffee",
            category="dining",
            location="New York, USA",
            status="APPROVED"
        )
        
        db.add_all([tx1, tx2, tx3])
        db.commit()

        # 4. Add Historical Risk Assessments (Dataset for future AI Model Training)
        assessment1 = models.RiskAssessment(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=5),
            user_id="USR_4082",
            amount=12400.00,
            merchant="Luxury Watches Ltd",
            category="financial",
            location="London, UK",
            ip_address="192.168.1.4",
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X)",
            risk_score=84.2,
            classification="HIGH_RISK",
            mismatch_detected=True,
            details="Threat indicators triggered: Outsize Financial Outlay, Impossible Travel Displacement.",
            triggered_rules_json=json.dumps([
                {"rule_id": "R101", "name": "Outsize Financial Outlay", "weight": 30.0, "description": "Transaction value of $12,400.00 exceeds standard limits."},
                {"rule_id": "R102", "name": "Impossible Travel Displacement", "weight": 45.0, "description": "Discrepancy: Account authenticated in New York, USA but transacting in London, UK within a 1-hour window."}
            ])
        )

        assessment2 = models.RiskAssessment(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=40),
            user_id="USR_9921",
            amount=150.00,
            merchant="Amazon Superstore",
            category="retail",
            location="Frankfurt, Germany",
            ip_address="198.51.100.42",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
            risk_score=15.0,
            classification="SAFE",
            mismatch_detected=False,
            details="All safety indicators conform to standard baseline patterns.",
            triggered_rules_json="[]"
        )
        db.add_all([assessment1, assessment2])
        db.commit()

        # 5. Add Fraud Alerts (linked to Risk Assessments)
        alert1 = models.FraudAlert(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=5),
            alert_type="Impossible Travel",
            description="Discrepancy: Account authenticated in New York, USA but transacting in London, UK ($12,400.00) within 15 mins.",
            severity="critical",
            risk_score=84.2,
            status="ACTIVE",
            transaction_id=tx2.id,
            log_id=log3.id,
            user_id="USR_4082",
            risk_assessment_id=assessment1.id
        )
        
        alert2 = models.FraudAlert(
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(minutes=18),
            alert_type="Velocity Spike",
            description="Automated login burst blocked by Rule ID: 404-X.",
            severity="medium",
            risk_score=52.5,
            status="ACTIVE",
            transaction_id=None,
            log_id=log1.id,
            user_id="USR_9921",
            risk_assessment_id=None
        )
        
        db.add_all([alert1, alert2])
        db.commit()
        print("🎉 Database seeded successfully with new PostgreSQL design entities!")
        
    except Exception as e:
        db.rollback()
        print(f"⚠️ Error occurred during database seeding: {e}")
    finally:
        db.close()

# Execute seed on application start
@app.on_event("startup")
def startup_event():
    seed_database_if_empty()

# Include router
app.include_router(router)

@app.get("/", summary="Health Status API")
def read_root():
    """
    Returns API status operational check and service specifications.
    """
    return {
        "status": "online",
        "service": "CyberShield AI Backend Service",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "documentation": "/docs"
    }
