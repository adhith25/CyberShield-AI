import datetime
import json
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any, Tuple, Optional

try:
    from . import models, schemas
except ImportError:
    import models
    import schemas


# --- USER SERVICES (CRUD) ---

def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
    """Retrieve users from the database."""
    return db.query(models.User).offset(skip).limit(limit).all()

def get_user(db: Session, user_id: str) -> Optional[models.User]:
    """Retrieve a single user by ID."""
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Create a new user record."""
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_or_create_user(db: Session, user_id: str, email: str) -> models.User:
    """Retrieve a user or automatically create one if they do not exist."""
    db_user = get_user(db, user_id)
    if not db_user:
        db_user = models.User(
            id=user_id,
            email=email,
            role="operator",
            is_active=True
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
    return db_user


# --- CYBERSECURITY LOG SERVICES ---

def get_logs(db: Session, skip: int = 0, limit: int = 100) -> List[models.CybersecurityLog]:
    """Retrieve cybersecurity logs from the database, ordered by latest first."""
    return db.query(models.CybersecurityLog).order_by(models.CybersecurityLog.timestamp.desc()).offset(skip).limit(limit).all()

def create_log(db: Session, log: schemas.CybersecurityLogCreate) -> models.CybersecurityLog:
    """Ingest a new cybersecurity telemetry log into the database."""
    # Ensure user exists if user_id is provided
    if log.user_id:
        get_or_create_user(db, log.user_id, f"{log.user_id.lower()}@cybershield.ai")
    
    db_log = models.CybersecurityLog(**log.model_dump())
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


# --- TRANSACTION SERVICES ---

def get_transactions(db: Session, skip: int = 0, limit: int = 100) -> List[models.Transaction]:
    """Retrieve transaction records from the database, ordered by latest first."""
    return db.query(models.Transaction).order_by(models.Transaction.timestamp.desc()).offset(skip).limit(limit).all()

def create_transaction(db: Session, transaction: schemas.TransactionCreate) -> models.Transaction:
    """Record a financial transaction event."""
    # Ensure user exists before inserting to respect foreign key constraint
    get_or_create_user(db, transaction.user_id, f"{transaction.user_id.lower()}@cybershield.ai")
    
    db_tx = models.Transaction(**transaction.model_dump())
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)
    return db_tx


# --- RISK ASSESSMENT SERVICES (AI TRAINING LOGS CRUD) ---

def get_risk_assessments(db: Session, skip: int = 0, limit: int = 100) -> List[models.RiskAssessment]:
    """Retrieve historical risk assessments, sorted newest first."""
    return db.query(models.RiskAssessment).order_by(models.RiskAssessment.timestamp.desc()).offset(skip).limit(limit).all()

def get_risk_assessment(db: Session, assessment_id: int) -> Optional[models.RiskAssessment]:
    """Retrieve a single risk assessment by ID."""
    return db.query(models.RiskAssessment).filter(models.RiskAssessment.id == assessment_id).first()


# --- FRAUD ALERT SERVICES ---

def get_alerts(db: Session, skip: int = 0, limit: int = 100) -> List[models.FraudAlert]:
    """Retrieve all triggered fraud alerts, ordered by latest first."""
    return db.query(models.FraudAlert).order_by(models.FraudAlert.timestamp.desc()).offset(skip).limit(limit).all()

def update_alert_status(db: Session, alert_id: int, status: str, is_false_positive: bool = False) -> models.FraudAlert:
    """Update an alert's status (e.g. ACTIVE, RESOLVED, DISMISSED) and benign overrides."""
    db_alert = db.query(models.FraudAlert).filter(models.FraudAlert.id == alert_id).first()
    if db_alert:
        db_alert.status = status
        db_alert.is_false_positive = is_false_positive
        db.commit()
        db.refresh(db_alert)
    return db_alert


# --- RISK EVALUATION ENGINE (Phase 1 Heuristic + Database Logging for future AI models) ---

def calculate_risk_score(db: Session, request: schemas.RiskEvaluationRequest) -> schemas.RiskEvaluationResponse:
    """
    Evaluates a transaction against known cybersecurity telemetry using a modular,
    production-grade Rule-Based Correlation Engine.
    
    Ties together device IP states, geographical distance mismatches, failed login sessions,
    password changes, and outlay velocity markers.
    
    Logs all execution variables into the `risk_assessments` table to generate high-fidelity training data
    supporting future Unsupervised (Phase 2 Isolation Forest) and Supervised (Phase 3 XGBoost) ML pipeline training.
    """
    try:
        from app.domain.risk_engine import RuleBasedCorrelationEngine
    except ImportError:
        try:
            from .app.domain.risk_engine import RuleBasedCorrelationEngine
        except ImportError:
            import sys
            import os
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            from app.domain.risk_engine import RuleBasedCorrelationEngine

    # Ensure user exists in relational DB before processing
    get_or_create_user(db, request.user_id, f"{request.user_id.lower()}@cybershield.ai")

    # Fetch recent cybersecurity logs/events for this user (telemetry dataset)
    db_logs = db.query(models.CybersecurityLog).filter(
        models.CybersecurityLog.user_id == request.user_id
    ).order_by(models.CybersecurityLog.timestamp.desc()).limit(20).all()

    # Convert database logs to dictionary format for decoupling
    cybersecurity_events = []
    for log in db_logs:
        cybersecurity_events.append({
            "event_type": log.event_type,
            "description": log.description,
            "location": log.location,
            "country": log.country,
            "severity": log.severity,
            "ip_address": log.ip_address
        })

    # Prepare transaction variables
    transaction_data = {
        "user_id": request.user_id,
        "amount": request.amount,
        "merchant": request.merchant,
        "category": request.category,
        "location": request.location,
        "ip_address": request.ip_address,
        "user_agent": request.user_agent,
        "country": request.location.split(",")[-1].strip() if "," in request.location else ""
    }

    # Extract simulator overrides from the API payload
    overrides = {
        "new_device": request.new_device,
        "vpn_used": request.vpn_used,
        "multiple_failed_logins": request.multiple_failed_logins,
        "password_reset_recent": request.password_reset_recent,
        "impossible_travel": request.impossible_travel,
        "large_transaction": request.large_transaction,
        "different_country": request.different_country
    }
    # Clean overrides of None values so the engine can fall back to auto-detection
    overrides = {k: v for k, v in overrides.items() if v is not None}

    # Initialize and execute modular Rule-Based Engine (to extract matched features and heuristic rules list)
    engine = RuleBasedCorrelationEngine()
    results = engine.evaluate(
        transaction_data=transaction_data,
        cybersecurity_events=cybersecurity_events,
        overrides=overrides
    )

    reasons = results["reasons"]
    triggered_rules_data = results["triggered_rules"]

    # --- MACHINE LEARNING UPGRADE ---
    try:
        from ml.pipeline import predict_single, extract_browser
    except ImportError:
        import sys
        import os
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if backend_dir not in sys.path:
            sys.path.append(backend_dir)
        try:
            from ml.pipeline import predict_single, extract_browser
        except ImportError:
            from cybershield_ai.ml.pipeline import predict_single, extract_browser

    # Extract clean inputs for both Isolation Forest & XGBoost pipelines
    # 1. Transaction Amount
    amount = float(request.amount)
    
    # 2. Login Frequency (count of historical/active security logs for this user profile)
    login_frequency = len(cybersecurity_events)
    if login_frequency == 0:
        login_frequency = 1  # Standard default frequency
        
    # 3. VPN Usage (check both payload or historical indicators)
    has_vpn = overrides.get("vpn_used", False)
    if not has_vpn:
        for ev in cybersecurity_events:
            desc = ev.get("description", "").lower()
            ev_type = ev.get("event_type", "").lower()
            if "vpn" in desc or "vpn" in ev_type or "proxy" in desc or "proxy" in ev_type:
                has_vpn = True
                break
    vpn_used = 1 if has_vpn else 0
    
    # 4. Device Changes (new_device flag)
    has_new_device = overrides.get("new_device", False)
    if not has_new_device:
        for ev in cybersecurity_events:
            ev_type = ev.get("event_type", "").lower()
            if "fingerprint mismatch" in ev_type or "new device" in ev_type:
                has_new_device = True
                break
    new_device = 1 if has_new_device else 0

    # 5. Country origin code
    country = request.location.split(",")[-1].strip() if "," in request.location else "US"
    if not country:
        country = "US"

    # 6. Browser client signature
    browser = extract_browser(request.user_agent)

    # 7. Time hour of day (0-23)
    time_hour = datetime.datetime.utcnow().hour

    # 8. Failed Logins (checks both manual triggers or recent brute-force indicators)
    has_failed_logins = overrides.get("multiple_failed_logins", False)
    if not has_failed_logins:
        failed_count = 0
        for ev in cybersecurity_events:
            ev_type = ev.get("event_type", "").lower()
            if "failed login" in ev_type or "unauthorized login" in ev_type or "credential stuffing" in ev_type:
                failed_count += 1
        if failed_count >= 2:
            has_failed_logins = True
    failed_logins = 1 if has_failed_logins else 0

    # Execute ML inferences
    ml_results = predict_single(
        amount=amount,
        login_frequency=login_frequency,
        time=time_hour,
        country=country,
        browser=browser,
        vpn_used=vpn_used,
        new_device=new_device,
        failed_logins=failed_logins
    )

    # Extract ML anomaly score & fraud predictions
    risk_score = ml_results["anomaly_score"]
    fraud_probability = ml_results["fraud_probability"]
    confidence = ml_results["confidence"]

    # Classify decision leveraging both Isolation Forest and XGBoost predictions
    if risk_score >= 75.0 or fraud_probability >= 0.75:
        classification = "HIGH_RISK"
    elif risk_score >= 40.0 or fraud_probability >= 0.40:
        classification = "SUSPICIOUS"
    else:
        classification = "SAFE"

    # Save transaction record automatically to enable dynamic state updates
    tx_status = "APPROVED"
    if classification == "HIGH_RISK":
        tx_status = "DECLINED"
    elif classification == "SUSPICIOUS":
        tx_status = "FLAG_SUSPICIOUS"

    db_tx = models.Transaction(
        user_id=request.user_id,
        amount=request.amount,
        merchant=request.merchant,
        category=request.category,
        location=request.location,
        status=tx_status
    )
    db.add(db_tx)
    db.commit()
    db.refresh(db_tx)

    # Construct clean details string integrating the new machine learning telemetry metrics
    details = f"ML Evaluation: Isolation Forest Anomaly Score: {risk_score:.1f}, XGBoost Fraud Prob: {fraud_probability * 100:.1f}%. Confidence: {confidence:.1f}%."
    if reasons:
        details += " Flags: " + ", ".join(reasons)

    # Serialized rules triggered for feature engineering and AI logs auditing
    rules_serialized = json.dumps(triggered_rules_data)

    # Save complete RiskAssessment record to database for model training
    mismatch_detected = any(r["rule_id"] == "R205" for r in triggered_rules_data)
    
    db_assessment = models.RiskAssessment(
        user_id=request.user_id,
        amount=request.amount,
        merchant=request.merchant,
        category=request.category,
        location=request.location,
        ip_address=request.ip_address,
        user_agent=request.user_agent,
        risk_score=risk_score,
        classification=classification,
        mismatch_detected=mismatch_detected,
        details=details,
        triggered_rules_json=rules_serialized
    )
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)

    # If the transaction is suspicious or risky, automatically save a FraudAlert to the DB
    if classification in ["HIGH_RISK", "SUSPICIOUS"]:
        severity = "high" if classification == "HIGH_RISK" else "medium"
        alert_type = "Extreme Velocity Outlay"
        if any(r["rule_id"] == "R205" for r in triggered_rules_data):
            alert_type = "Impossible Travel"
        elif any(r["rule_id"] == "R202" for r in triggered_rules_data):
            alert_type = "VPN Proxy Detected"
        
        db_alert = models.FraudAlert(
            alert_type=alert_type,
            description=details,
            severity=severity,
            risk_score=risk_score,
            status="ACTIVE",
            transaction_id=db_tx.id,
            log_id=db_logs[0].id if db_logs else None,
            user_id=request.user_id,
            risk_assessment_id=db_assessment.id
        )
        db.add(db_alert)
        db.commit()

    # Convert engine's triggered rules to Pydantic models for Response validation
    triggered_rules = [
        schemas.TriggeredRule(
            rule_id=r["rule_id"],
            name=r["name"],
            weight=r["weight"],
            description=r["description"]
        ) for r in triggered_rules_data
    ]

    return schemas.RiskEvaluationResponse(
        risk_score=risk_score,
        classification=classification,
        triggered_rules=triggered_rules,
        mismatch_detected=mismatch_detected,
        details=details,
        risk_level=classification,
        reasons=reasons,
        confidence=confidence,
        anomaly_score=risk_score,
        fraud_probability=fraud_probability
    )


# --- DASHBOARD SUMMARY SERVICE ---

def get_dashboard_summary(db: Session) -> schemas.DashboardSummary:
    """Compile aggregated KPI operational metrics and stats for the security dashboard."""
    
    total_logs = db.query(models.CybersecurityLog).count()
    total_tx = db.query(models.Transaction).count()
    
    # Calculate average risk score of fraud alerts
    avg_score_query = db.query(func.avg(models.FraudAlert.risk_score)).scalar()
    average_risk_score = float(avg_score_query) if avg_score_query is not None else 0.0
    
    # Active alerts
    active_alerts_count = db.query(models.FraudAlert).filter(models.FraudAlert.status == "ACTIVE").count()
    
    # Severe alerts (high, critical)
    severe_alerts_count = db.query(models.FraudAlert).filter(
        models.FraudAlert.status == "ACTIVE",
        models.FraudAlert.severity.in_(["high", "critical"])
    ).count()

    # Alerts by severity breakdown
    severity_counts = db.query(models.FraudAlert.severity, func.count(models.FraudAlert.id)).group_by(models.FraudAlert.severity).all()
    severity_dict = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for sev, count in severity_counts:
        if sev in severity_dict:
            severity_dict[sev] = count

    # Calculate mismatch rate: Transactions with matching high alerts over total transactions
    total_mismatch = db.query(models.FraudAlert).filter(models.FraudAlert.alert_type == "Impossible Travel").count()
    mismatch_rate = (total_mismatch / total_tx * 100.0) if total_tx > 0 else 0.0

    return schemas.DashboardSummary(
        total_logs=total_logs,
        total_transactions=total_tx,
        average_risk_score=round(average_risk_score, 1),
        active_alerts_count=active_alerts_count,
        severe_alerts_count=severe_alerts_count,
        alerts_by_severity=schemas.SeverityDistribution(**severity_dict),
        mismatch_rate=round(mismatch_rate, 1)
    )
