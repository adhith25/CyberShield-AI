from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

try:
    from . import schemas, services, database
except ImportError:
    import schemas
    import services
    import database

router = APIRouter(prefix="/api")


# --- USER ROUTERS ---

@router.get("/users", response_model=List[schemas.User], summary="Get Users")
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """
    Retrieve all registered or automatically bootstrapped users under monitoring.
    """
    return services.get_users(db, skip=skip, limit=limit)


@router.post("/users", response_model=schemas.User, status_code=status.HTTP_201_CREATED, summary="Create User")
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    """
    Manually register a new user/monitored account.
    """
    db_user = services.get_user(db, user_id=user.id)
    if db_user:
        raise HTTPException(status_code=400, detail="User already registered")
    return services.create_user(db, user=user)


# --- CYBERSECURITY LOG ROUTERS ---

@router.get("/logs", response_model=List[schemas.CybersecurityLog], summary="Get Cybersecurity Logs")
def read_logs(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """
    Retrieve cybersecurity logs parsed from firewall, proxy, and auth nodes.
    Sorted by newest first.
    """
    return services.get_logs(db, skip=skip, limit=limit)


@router.post("/logs", response_model=schemas.CybersecurityLog, status_code=status.HTTP_201_CREATED, summary="Ingest Security Log")
def create_log(log: schemas.CybersecurityLogCreate, db: Session = Depends(database.get_db)):
    """
    Ingest a new raw cybersecurity telemetry signal.
    """
    return services.create_log(db, log=log)


# --- TRANSACTION ROUTERS ---

@router.get("/transactions", response_model=List[schemas.Transaction], summary="Get Financial Transactions")
def read_transactions(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """
    Retrieve financial transactions ledger.
    Sorted by newest first.
    """
    return services.get_transactions(db, skip=skip, limit=limit)


@router.post("/transactions", response_model=schemas.Transaction, status_code=status.HTTP_201_CREATED, summary="Ingest Financial Transaction")
def create_transaction(transaction: schemas.TransactionCreate, db: Session = Depends(database.get_db)):
    """
    Ingest a financial transaction record manually.
    """
    return services.create_transaction(db, transaction=transaction)


# --- RISK ASSESSMENT ROUTERS ---

@router.post("/risk/evaluate", response_model=schemas.RiskEvaluationResponse, summary="Calculate Risk Score")
def evaluate_risk(request: schemas.RiskEvaluationRequest, db: Session = Depends(database.get_db)):
    """
    Core Risk Assessment API.
    Evaluates incoming transaction characteristics dynamically against active device IPs,
    unusual outlays, and physical impossibility of travel.
    Persists risk inputs and scores as historical `RiskAssessment` logs for future AI/ML modeling.
    If highly suspicious, auto-triggers a Fraud Alert.
    """
    return services.calculate_risk_score(db, request=request)


@router.get("/risk/assessments", response_model=List[schemas.RiskAssessment], summary="Get Risk Assessments")
def read_risk_assessments(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """
    Retrieve historical risk evaluations logged for model training features and target labels.
    """
    return services.get_risk_assessments(db, skip=skip, limit=limit)


# --- FRAUD ALERT ROUTERS ---

@router.get("/alerts", response_model=List[schemas.FraudAlert], summary="Get Fraud Alerts")
def read_alerts(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    """
    Retrieve a list of triggered security and fraud alerts.
    Sorted by newest first.
    """
    return services.get_alerts(db, skip=skip, limit=limit)


@router.put("/alerts/{alert_id}/resolve", response_model=schemas.FraudAlert, summary="Resolve Fraud Alert")
def resolve_alert(alert_id: int, status: str = "RESOLVED", is_false_positive: bool = False, db: Session = Depends(database.get_db)):
    """
    Resolve, dismiss, or tag an alert (e.g. override false positives) within active queues.
    """
    db_alert = services.update_alert_status(db, alert_id=alert_id, status=status, is_false_positive=is_false_positive)
    if not db_alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return db_alert


# --- DASHBOARD SUMMARY ROUTER ---

@router.get("/dashboard/summary", response_model=schemas.DashboardSummary, summary="Get Dashboard Summary")
def get_dashboard_summary(db: Session = Depends(database.get_db)):
    """
    Compile high-level KPIs, severity aggregates, and transaction mismatch rates for dashboard displays.
    """
    return services.get_dashboard_summary(db)
