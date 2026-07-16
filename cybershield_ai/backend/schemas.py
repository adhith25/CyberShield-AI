import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


# --- USER SCHEMAS ---
class UserBase(BaseModel):
    id: str = Field(..., description="Unique user identifier, e.g. USR_9921")
    email: str = Field(..., description="User's email address")
    role: Optional[str] = Field("operator", description="Operator role: operator, admin, analyst")
    is_active: Optional[bool] = Field(True, description="Whether user account is active")

class UserCreate(UserBase):
    pass

class User(UserBase):
    created_at: datetime.datetime

    class Config:
        from_attributes = True


# --- CYBERSECURITY LOG SCHEMAS ---
class CybersecurityLogBase(BaseModel):
    ip_address: str = Field(..., description="IP Address of the telemetry source")
    event_type: str = Field(..., description="Type of cyber security event")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    description: str = Field(..., description="Detailed description of the signal")
    user_agent: Optional[str] = Field(None, description="Web Client user agent header if applicable")
    location: Optional[str] = Field(None, description="Inferred city or coordinates")
    country: Optional[str] = Field(None, description="Inferred country code")
    status: Optional[str] = Field("BLOCKED", description="Security action status: BLOCKED, ALLOWED, FLAGGED")
    user_id: Optional[str] = Field(None, description="ID of associated user if mapped")

class CybersecurityLogCreate(CybersecurityLogBase):
    pass

class CybersecurityLog(CybersecurityLogBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        from_attributes = True


# --- TRANSACTION SCHEMAS ---
class TransactionBase(BaseModel):
    user_id: str = Field(..., description="Unique ID of the account holder initiating the charge")
    amount: float = Field(..., gt=0, description="Monetary value of the transaction")
    merchant: str = Field(..., description="Name of the receiving vendor/receiver")
    category: str = Field(..., description="Product category: travel, retail, financial, electronics")
    location: str = Field(..., description="Physical or logical purchase city/country")
    status: Optional[str] = Field("APPROVED", description="In-flight status: APPROVED, DECLINED, FLAG_SUSPICIOUS")

class TransactionCreate(TransactionBase):
    pass

class Transaction(TransactionBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        from_attributes = True


# --- RISK EVALUATION SCHEMAS (API REQUESTS) ---
class RiskEvaluationRequest(BaseModel):
    user_id: str = Field(..., description="Account identifier")
    amount: float = Field(..., gt=0, description="Financial outlay value")
    merchant: str = Field(..., description="Merchant name")
    category: str = Field(..., description="Transaction industry sector")
    location: str = Field(..., description="Transaction execution location")
    ip_address: str = Field(..., description="Network IP address of the client device")
    user_agent: Optional[str] = Field(None, description="Device user agent string")
    
    # Optional direct rule override triggers for precise simulation controls
    new_device: Optional[bool] = Field(None, description="Simulate new device detection")
    vpn_used: Optional[bool] = Field(None, description="Simulate VPN or proxy detected")
    multiple_failed_logins: Optional[bool] = Field(None, description="Simulate multiple failed logins")
    password_reset_recent: Optional[bool] = Field(None, description="Simulate recent password reset")
    impossible_travel: Optional[bool] = Field(None, description="Simulate impossible physical travel")
    large_transaction: Optional[bool] = Field(None, description="Simulate abnormal outlying outlay value")
    different_country: Optional[bool] = Field(None, description="Simulate transaction in a different country")

class TriggeredRule(BaseModel):
    rule_id: str
    name: str
    weight: float
    description: str

class RiskEvaluationResponse(BaseModel):
    risk_score: float = Field(..., description="Correlated security risk index (0.0 - 100.0)")
    classification: str = Field(..., description="Class: SAFE, SUSPICIOUS, HIGH_RISK")
    triggered_rules: List[TriggeredRule] = Field(default_factory=list, description="List of expert rules triggered by this context")
    mismatch_detected: bool = Field(..., description="Flag indicating geographical or device fingerprint anomalies")
    details: str = Field(..., description="Text summary outlining why the score was produced")
    
    # Specific fields matching modular engine spec
    risk_level: str = Field(..., description="Calculated Risk Level: SAFE, SUSPICIOUS, HIGH_RISK")
    reasons: List[str] = Field(default_factory=list, description="Text reasons detailing rule triggers")
    confidence: float = Field(..., description="Fidelity confidence index of threat classification (50.0 - 99.0)")

    # New Machine Learning model predictions (FastAPI compatibility)
    anomaly_score: Optional[float] = Field(None, description="Isolation Forest anomaly score (0.0 - 100.0)")
    fraud_probability: Optional[float] = Field(None, description="XGBoost predicted fraud probability (0.0 - 1.0)")


# --- RISK ASSESSMENT RECORD SCHEMAS (DATABASE LOGS FOR AI TRAINING) ---
class RiskAssessmentBase(BaseModel):
    user_id: str = Field(..., description="User ID of the account holder")
    amount: float = Field(..., description="Financial outlay value")
    merchant: str = Field(..., description="Merchant name")
    category: str = Field(..., description="Transaction industry sector")
    location: str = Field(..., description="Transaction execution location")
    ip_address: str = Field(..., description="Network IP address of the client device")
    user_agent: Optional[str] = Field(None, description="Device user agent string")
    risk_score: float = Field(..., description="Correlated security risk score (0.0 - 100.0)")
    classification: str = Field(..., description="SAFE, SUSPICIOUS, HIGH_RISK")
    mismatch_detected: bool = Field(..., description="Flag indicating geographical anomalies")
    details: Optional[str] = Field(None, description="Trigger reasons description")
    triggered_rules_json: Optional[str] = Field(None, description="JSON array of rules triggered for ML features parsing")

class RiskAssessmentCreate(RiskAssessmentBase):
    pass

class RiskAssessment(RiskAssessmentBase):
    id: int
    timestamp: datetime.datetime

    class Config:
        from_attributes = True


# --- FRAUD ALERT SCHEMAS ---
class FraudAlertBase(BaseModel):
    alert_type: str = Field(..., description="Category of fraud, e.g., Impossible Travel, Extreme Velocity")
    description: str = Field(..., description="Text summary detailing the warning details")
    severity: str = Field(..., description="Alert gravity: low, medium, high, critical")
    risk_score: float = Field(..., description="Risk score mapping at generation time")
    is_false_positive: Optional[bool] = Field(False, description="Whether an operator flagged this as benign")
    status: Optional[str] = Field("ACTIVE", description="Alert lifecycle state: ACTIVE, RESOLVED, DISMISSED")
    transaction_id: Optional[int] = Field(None, description="ID of the associated financial event")
    log_id: Optional[int] = Field(None, description="ID of the initiating security signal")
    user_id: Optional[str] = Field(None, description="ID of the associated user identity")
    risk_assessment_id: Optional[int] = Field(None, description="ID of the initiating risk evaluation run")

class FraudAlertCreate(FraudAlertBase):
    pass

class FraudAlert(FraudAlertBase):
    id: int
    timestamp: datetime.datetime
    transaction: Optional[Transaction] = None
    log: Optional[CybersecurityLog] = None
    user: Optional[User] = None
    risk_assessment: Optional[RiskAssessment] = None

    class Config:
        from_attributes = True


# --- DASHBOARD SUMMARY SCHEMAS ---
class SeverityDistribution(BaseModel):
    low: int
    medium: int
    high: int
    critical: int

class DashboardSummary(BaseModel):
    total_logs: int = Field(..., description="Total cybersecurity telemetry logs ingested")
    total_transactions: int = Field(..., description="Total financial transactions processed")
    average_risk_score: float = Field(..., description="Average calculated risk score across all events")
    active_alerts_count: int = Field(..., description="Total number of active, unresolved fraud alerts")
    severe_alerts_count: int = Field(..., description="Count of alerts marked as high or critical severity")
    alerts_by_severity: SeverityDistribution = Field(..., description="Breakdown of alerts by gravity")
    mismatch_rate: float = Field(..., description="Percentage rate of transactions with geographical telemetry mismatches")
