import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship

try:
    from .database import Base
except ImportError:
    from database import Base


class User(Base):
    """
    SQLAlchemy model representing security operators or accounts monitored
    within the CyberShield AI workspace.
    """
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)  # e.g. "USR_9921"
    email = Column(String, unique=True, index=True, nullable=False)
    role = Column(String, default="operator")  # operator, admin, analyst
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    logs = relationship("CybersecurityLog", back_populates="user", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")
    risk_assessments = relationship("RiskAssessment", back_populates="user", cascade="all, delete-orphan")
    fraud_alerts = relationship("FraudAlert", back_populates="user", cascade="all, delete-orphan")


class CybersecurityLog(Base):
    """
    SQLAlchemy model representing security telemetry signals harvested from
    firewalls, proxies, and authentication entry points.
    """
    __tablename__ = "cybersecurity_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    ip_address = Column(String, index=True)
    event_type = Column(String, index=True)  # e.g., "Unauthorized Login", "Credential Stuffing", "Impossible Travel"
    severity = Column(String)  # low, medium, high, critical
    description = Column(String)
    user_agent = Column(String)
    location = Column(String)  # e.g., "New York, USA"
    country = Column(String)  # e.g., "US"
    status = Column(String, default="BLOCKED")  # BLOCKED, ALLOWED, FLAGGED

    # Association to User to map context to specific monitored accounts
    user_id = Column(String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    # Relationships
    user = relationship("User", back_populates="logs")
    fraud_alerts = relationship("FraudAlert", back_populates="log", cascade="all, delete-orphan")


class Transaction(Base):
    """
    SQLAlchemy model representing core financial events (credit/debit outlays).
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    amount = Column(Float)
    merchant = Column(String)
    category = Column(String)  # e.g., travel, retail, financial, electronics
    location = Column(String)  # e.g., "London, UK"
    status = Column(String, default="APPROVED")  # APPROVED, DECLINED, FLAG_SUSPICIOUS

    # Foreign Key linking transaction back to the User identity
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Relationships
    user = relationship("User", back_populates="transactions")
    fraud_alerts = relationship("FraudAlert", back_populates="transaction", cascade="all, delete-orphan")


class RiskAssessment(Base):
    """
    SQLAlchemy model representing historical risk evaluations.
    Essential for holding high-fidelity feature inputs and targets to train 
    unsupervised profile models (Phase 2) and supervised classifiers (Phase 3 XGBoost).
    """
    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    amount = Column(Float, nullable=False)
    merchant = Column(String, nullable=False)
    category = Column(String, nullable=False)
    location = Column(String, nullable=False)
    ip_address = Column(String, nullable=False)
    user_agent = Column(String, nullable=True)
    risk_score = Column(Float, nullable=False)  # target labels (0 - 100)
    classification = Column(String, nullable=False)  # SAFE, SUSPICIOUS, HIGH_RISK
    mismatch_detected = Column(Boolean, default=False)
    details = Column(String, nullable=True)
    triggered_rules_json = Column(String, nullable=True)  # Serialized list of triggered rules for features profiling

    # Foreign Key
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Relationships
    user = relationship("User", back_populates="risk_assessments")
    fraud_alert = relationship("FraudAlert", back_populates="risk_assessment", uselist=False, cascade="all, delete-orphan")


class FraudAlert(Base):
    """
    SQLAlchemy model representing compiled correlation outcomes flagging highly suspicious 
    behavior or clear compromise profiles.
    """
    __tablename__ = "fraud_alerts"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    alert_type = Column(String, index=True)  # e.g., "Account Takeover", "Impossible Travel", "Velocity Spike"
    description = Column(String)
    severity = Column(String)  # low, medium, high, critical
    risk_score = Column(Float)  # Numerical risk representation (0.0 to 100.0)
    is_false_positive = Column(Boolean, default=False)
    status = Column(String, default="ACTIVE")  # ACTIVE, RESOLVED, DISMISSED
    
    # Optional associations to tie alerts back to raw events, users, and evaluations
    transaction_id = Column(Integer, ForeignKey("transactions.id", ondelete="CASCADE"), nullable=True, index=True)
    log_id = Column(Integer, ForeignKey("cybersecurity_logs.id", ondelete="SET NULL"), nullable=True, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    risk_assessment_id = Column(Integer, ForeignKey("risk_assessments.id", ondelete="CASCADE"), nullable=True, index=True)

    # SQLAlchemy Relationships
    transaction = relationship("Transaction", back_populates="fraud_alerts")
    log = relationship("CybersecurityLog", back_populates="fraud_alerts")
    user = relationship("User", back_populates="fraud_alerts")
    risk_assessment = relationship("RiskAssessment", back_populates="fraud_alert")
