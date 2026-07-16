# CyberShield AI

An AI-powered fraud detection platform that correlates cybersecurity telemetry with financial transaction behaviour to detect account takeover (ATO) attacks and fraudulent transactions.

## Architecture Blueprint

This project follows **Clean Architecture** principles. The architecture is decoupled into separate layers to isolate the core business rules from external frameworks like databases, web frameworks, or ML pipelines.

```
┌────────────────────────────────────────────────────────┐
│                   Infrastructure Layer                 │
│      (FastAPI, Streamlit, SQLAlchemy, PostgreSQL)      │
│  ┌──────────────────────────────────────────────────┐  │
│  │                 Adapters Layer                   │  │
│  │      (Gateways, Presenters, DB Repositories)     │  │
│  │  ┌────────────────────────────────────────────┐  │  │
│  │  │              Use Cases Layer               │  │  │
│  │  │   (Risk Correlation, Rule Engines, ML)     │  │  │
│  │  │  ┌──────────────────────────────────────┐  │  │  │
│  │  │  │             Domain Layer             │  │  │  │
│  │  │  │ (Entities: Transactions, Telemetry)  │  │  │  │
│  │  │  └──────────────────────────────────────┘  │  │  │
│  │  └────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

---

## 📂 Complete Folder Structure

```
cybershield_ai/
├── README.md                          # Project overview and architecture blueprint
├── requirements.txt                   # Production Python dependencies
├── requirements-dev.txt               # Development/testing dependencies
├── docker-compose.yml                 # Service configuration for local development (PostgreSQL, Redis)
├── .env.example                       # Template for environment configurations
├── frontend/                          # Streamlit visual dashboard
│   ├── app.py                         # Frontend entry point
│   ├── config.py                      # Frontend state & theme configurations
│   ├── components/                    # Reusable custom dashboard widgets
│   │   ├── __init__.py
│   │   ├── auth.py                    # Session authorization and JWT handlers
│   │   ├── charts.py                  # Interactive Plotly chart builders
│   │   └── metrics.py                 # Core KPI display widgets
│   └── pages/                         # Multi-page navigation dashboard
│       ├── 1_dashboard.py             # Active alerts and live telemetry stream
│       ├── 2_analytics.py             # In-depth behavioral feature explorer
│       └── 3_settings.py              # Threshold settings and engine selector
├── backend/                           # FastAPI server application
│   ├── main.py                        # FastAPI entry point
│   ├── config.py                      # Pydantic Settings implementation
│   └── app/
│       ├── __init__.py
│       ├── domain/                    # Clean core entities (framework-free)
│       │   ├── __init__.py
│       │   ├── alert.py               # Risk alert structures and classification
│       │   ├── telemetry.py           # IP, User-Agent, Session, and device fingerprint entities
│       │   └── transaction.py         # Financial transaction metadata and payment parameters
│       ├── use_cases/                 # Business logic orchestrators
│       │   ├── __init__.py
│       │   ├── risk_assessment.py     # Telemetry + transaction correlation logic
│       │   └── rule_engine.py         # Rule evaluation algorithm (Phase 1)
│       ├── adapters/                  # Interface translators between DB/ML and application
│       │   ├── __init__.py
│       │   ├── database.py            # DB Gateway repository interface
│       │   └── ml_client.py           # Interface for Phase 2/3 model interaction
│       └── infrastructure/            # Concrete database, APIs, and frameworks implementations
│           ├── __init__.py
│           ├── api/                   # API routes and request validators
│           │   ├── router.py          # Unified central router
│           │   └── v1/                # Endpoint versions
│           │       ├── alert.py       # Alerts query API
│           │       ├── telemetry.py   # Telemetry ingestion API
│           │       └── transaction.py # Transaction validation API
│           ├── database/              # PostgreSQL & SQLite repositories
│           │   ├── connection.py      # Connection manager (PostgreSQL/SQLite fallback)
│           │   ├── models.py          # SQLAlchemy ORM schemas
│           │   └── repository.py      # Concrete DB Repository implementations
│           └── ml/                    # Concrete bindings for machine learning
│               └── predictor.py       # Joblib inference loader and prediction layer
├── ml/                                # Machine learning pipelines and training scripts
│   ├── __init__.py
│   ├── pipeline.py                    # Preprocessing, training, and artifact packaging runner
│   ├── features/                      # Behavioral and contextual feature engineering
│   │   ├── __init__.py
│   │   ├── cyber_features.py          # Network, geographical, and browser heuristics
│   │   └── financial_features.py      # RFM (Recency, Frequency, Monetary) indicators
│   ├── models/                        # Multi-stage model architectures
│   │   ├── __init__.py
│   │   ├── base.py                    # Abstract base classifier interface
│   │   ├── phase1_rules.py            # Deterministic business rule engine
│   │   ├── phase2_isolation_forest.py # Anomaly detection implementation
│   │   └── phase3_xgboost.py          # Supervised gradient boosted classifier
│   └── training/                      # Pipeline training orchestrators
│       ├── __init__.py
│       └── train.py                   # Iterative training loop and artifact compiler
├── models/                            # Saved model artifact binaries (Serialized)
│   ├── .gitkeep
│   ├── phase1_rules.json              # Config rules list
│   ├── phase2_isolation_forest.joblib # Serialized Isolation Forest model (Phase 2)
│   └── phase3_xgboost.json            # Serialized XGBoost model (Phase 3)
├── data/                              # Database migrations, raw snapshots, and feature tables
│   ├── db_schema.sql                  # Primary PostgreSQL tables definition
│   ├── migrations/                    # Alembic migrations history
│   │   └── env.py
│   ├── raw/                           # Raw JSON/CSV telemetry logs for development
│   │   └── .gitkeep
│   └── processed/                     # Engineered feature arrays for training
│       └── .gitkeep
└── utils/                             # Shared utility layer
    ├── __init__.py
    ├── logger.py                      # Formatted json-structured logging
    ├── crypto.py                      # Data obfuscation and hashing
    └── time_helpers.py                # Timezone and window-interval sync helpers
```

---

## 🚀 Architectural Layers

### 1. Domain Layer (`backend/app/domain`)
Contains the absolute core definitions. These are pure Python data structures (dataclasses/Pydantic models) without knowledge of database drivers, fastapi, or ML libraries. 

*   `telemetry.py`: Represents the cybersecurity signal (IP, geo, device_fingerprint, browser_integrity).
*   `transaction.py`: Represents the financial payload (amount, recipient, payment_method, category).
*   `alert.py`: Synthesized risk judgment correlating the two inputs.

### 2. Use Cases Layer (`backend/app/use_cases`)
Coordinates data flow to perform operations. Contains core business logic, e.g. correlating user-telemetry stream with a sudden transaction from an unfamiliar location.

*   `risk_assessment.py`: The cross-referencing brain that requests telemetry records matching a transaction's timestamp, computes proximity windows, and assigns a preliminary risk classification.
*   `rule_engine.py`: Phase 1 implementation containing custom boolean rules (e.g., *IP changed within 5 minutes across 2 countries* + *Transaction value > 90% of user historical daily average*).

### 3. Adapters Layer (`backend/app/adapters`)
Acts as a bridge. Translates database operations, model scoring requests, and telemetry feeds into domain entities.

*   `database.py`: Interface defining how domain objects can be saved/retrieved.
*   `ml_client.py`: Abstract client that returns fraud probability without knowing if it's running XGBoost, Isolation Forest, or an external API mock.

### 4. Infrastructure Layer (`backend/app/infrastructure`)
All concrete framework implementation details. This is where FastAPI handles requests, SQLAlchemy queries PostgreSQL, and ML predictors load serialized models from disk.

*   `api/`: REST routes that expose telemetry ingestion and real-time transaction screening.
*   `database/`: Handles database engines. Automatically uses SQLite if `DB_PROVIDER=sqlite` in `.env`, making local setup simple, and hooks to high-performance PostgreSQL in production.
*   `ml/`: The code that executes prediction algorithms, loads `.joblib` models, and returns probabilities.

---

## 🧠 Core Fraud Detection Engines (Phase 1, 2, and 3)

The project leverages a progressive multi-phase analytical engine designed to evolve with your data:

| Phase | Engine Type | Goal | Input Features | Implementation File |
|---|---|---|---|---|
| **Phase 1** | **Rule-Based Engine** | Immediate protection, deterministic expert checks, deterministic thresholds | Hardcoded risk limits (e.g. Velocity, Impossible Travel) | `ml/models/phase1_rules.py` |
| **Phase 2** | **Isolation Forest** | Zero-day threat detection, profile deviation (unsupervised) | Reconstruction anomaly score on user feature profile | `ml/models/phase2_isolation_forest.py` |
| **Phase 3** | **XGBoost Classifier** | High precision fraud detection (supervised training) | Contextual, network-risk, and transactional aggregates | `ml/models/phase3_xgboost.py` |

---

## 🛠️ Tech Stack & Setup Configurations

### 📦 Production Dependencies (`requirements.txt`)
```toml
fastapi>=0.110.0
uvicorn>=0.28.0
pydantic-settings>=2.2.1
streamlit>=1.32.0
plotly>=5.19.0
sqlalchemy>=2.0.28
psycopg2-binary>=2.9.9
alembic>=1.13.1
numpy>=1.26.4
pandas>=2.2.1
scikit-learn>=1.4.1.post1
xgboost>=2.0.3
joblib>=1.3.2
python-dotenv>=1.0.1
```

### 💻 Local Run Instructions
1. **Initialize Environments**:
   ```bash
   cp .env.example .env
   # Customize DB parameters if PostgreSQL is used, or leave as default for SQLite
   ```
2. **Start Backend**:
   ```bash
   cd backend
   pip install -r ../requirements.txt
   uvicorn main:app --reload --port 8000
   ```
3. **Start Streamlit Dashboard**:
   ```bash
   cd frontend
   streamlit run app.py --server.port 8501
   ```
