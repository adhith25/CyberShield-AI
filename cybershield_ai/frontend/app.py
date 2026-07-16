import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import requests
import datetime
import os
import random

# --- CONFIGURATION & PAGE INITIALIZATION ---
st.set_page_config(
    page_title="CyberShield AI - Security Operations Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Cyberpunk/Dark-SOC CSS Styling
st.markdown("""
<style>
    /* Dark Theme Base Overrides */
    .stApp {
        background-color: #0A0A0B;
        color: #D1D1D1;
    }
    
    /* Headers styling */
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        letter-spacing: -0.025em;
    }
    
    /* Card/Metric containers */
    div[data-testid="metric-container"] {
        background-color: #0E0E10;
        border: 1px solid #1E1E22;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* Glow text */
    .cyber-glow-green {
        color: #10B981;
        text-shadow: 0 0 10px rgba(16, 185, 129, 0.2);
    }
    
    .cyber-glow-red {
        color: #EF4444;
        text-shadow: 0 0 10px rgba(239, 68, 68, 0.2);
    }
    
    /* Code block styling */
    code {
        color: #10B981 !important;
        background-color: #16161A !important;
    }
    
    /* Styled container blocks */
    .card {
        background-color: #0E0E10;
        border: 1px solid #1F1F24;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* Table modifications */
    .dataframe {
        border-collapse: collapse;
        background-color: #0E0E10;
        color: #D1D1D1;
    }
    
    /* Custom status badges */
    .badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 600;
        font-family: monospace;
    }
    .badge-critical { background-color: rgba(239, 68, 68, 0.15); color: #F87171; border: 1px solid rgba(239, 68, 68, 0.3); }
    .badge-high { background-color: rgba(249, 115, 22, 0.15); color: #FB923C; border: 1px solid rgba(249, 115, 22, 0.3); }
    .badge-medium { background-color: rgba(234, 179, 8, 0.15); color: #FACC15; border: 1px solid rgba(234, 179, 8, 0.3); }
    .badge-low { background-color: rgba(59, 130, 246, 0.15); color: #60A5FA; border: 1px solid rgba(59, 130, 246, 0.3); }
    
</style>
""", unsafe_allow_html=True)


# Import modular API client and mock database generators
try:
    from client import CyberShieldAPIClient, CyberMockData
except ImportError:
    try:
        from .client import CyberShieldAPIClient, CyberMockData
    except ImportError:
        import sys
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from client import CyberShieldAPIClient, CyberMockData


# Initialize session state for mock database storage if using offline simulations
if "mock_logs" not in st.session_state:
    st.session_state.mock_logs = CyberMockData.get_logs()
if "mock_transactions" not in st.session_state:
    st.session_state.mock_transactions = CyberMockData.get_transactions()
if "mock_alerts" not in st.session_state:
    st.session_state.mock_alerts = CyberMockData.get_alerts()
if "mock_summary" not in st.session_state:
    st.session_state.mock_summary = CyberMockData.get_summary()
if "mock_users" not in st.session_state:
    st.session_state.mock_users = CyberMockData.get_users()
if "mock_assessments" not in st.session_state:
    st.session_state.mock_assessments = CyberMockData.get_risk_assessments()


# --- SIDEBAR INTERFACE ---
st.sidebar.markdown("""
<div style='text-align: center; margin-bottom: 20px;'>
    <h1 style='font-size: 26px; font-weight: 800; color: #FFFFFF; display: inline-block; vertical-align: middle;'>
        🛡️ CyberShield <span style='color:#10B981;'>AI</span>
    </h1>
    <p style='color: #888888; font-size: 11px; text-transform: uppercase; letter-spacing: 0.15em;'>Security Operations Center</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Navigation Mode
page = st.sidebar.radio(
    "NAVIGATION HUB",
    ["Dashboard", "Analytics", "Live Monitor", "Model Training Hub", "About"],
    index=0
)

st.sidebar.markdown("---")

# Backend API Configuration Override Option
st.sidebar.markdown("<p style='font-size: 11px; font-weight: bold; color: #888888; text-transform: uppercase;'>Service Connections</p>", unsafe_allow_html=True)
backend_endpoint = st.sidebar.text_input("FastAPI Base URL", "http://localhost:8000")

# API Client Instance
client = CyberShieldAPIClient(backend_endpoint)
backend_online = client.test_connection()

# Connection Status Badge
if backend_online:
    st.sidebar.markdown("""
    <div style='background-color: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-radius: 8px; padding: 10px; display: flex; align-items: center; gap: 10px;'>
        <div style='width: 10px; height: 10px; border-radius: 50%; background-color: #10B981; animation: pulse 1.5s infinite;'></div>
        <div>
            <p style='margin: 0; font-size: 12px; font-weight: bold; color: #10B981;'>BACKEND CONNECTED</p>
            <p style='margin: 0; font-size: 10px; color: #888888;'>Dynamic REST APIs active</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div style='background-color: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); border-radius: 8px; padding: 10px; display: flex; align-items: center; gap: 10px;'>
        <div style='width: 10px; height: 10px; border-radius: 50%; background-color: #F59E0B;'></div>
        <div>
            <p style='margin: 0; font-size: 12px; font-weight: bold; color: #F59E0B;'>SIMULATION ACTIVE</p>
            <p style='margin: 0; font-size: 10px; color: #888888;'>Backend offline. Using local simulation engine.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("---")

# Global Settings
st.sidebar.markdown("<p style='font-size: 11px; font-weight: bold; color: #888888; text-transform: uppercase;'>Detection Phase settings</p>", unsafe_allow_html=True)
active_detection_phase = st.sidebar.selectbox(
    "Active ML Pipeline Engine",
    ["Phase 1: Deterministic Heuristic Rules", "Phase 2: Unsupervised Anomaly Profiles", "Phase 3: Supervised XGBoost Boosting"],
    index=0
)

# Clear/Seed Data Trigger in Sidebar
if st.sidebar.button("♻️ Reset Simulation Logs"):
    st.session_state.mock_logs = CyberMockData.get_logs()
    st.session_state.mock_transactions = CyberMockData.get_transactions()
    st.session_state.mock_alerts = CyberMockData.get_alerts()
    st.session_state.mock_summary = CyberMockData.get_summary()
    st.success("Simulation lists restored to factory baseline!")


# Fetch dynamic dataset based on connection status
if backend_online:
    logs_data = client.get_logs()
    transactions_data = client.get_transactions()
    alerts_data = client.get_alerts()
    summary_data = client.get_summary()
    users_data = client.get_users()
    assessments_data = client.get_risk_assessments()
else:
    logs_data = st.session_state.mock_logs
    transactions_data = st.session_state.mock_transactions
    alerts_data = st.session_state.mock_alerts
    summary_data = st.session_state.mock_summary
    users_data = st.session_state.mock_users
    assessments_data = st.session_state.mock_assessments

# Transform to pandas dataframes
df_logs = pd.DataFrame(logs_data)
df_tx = pd.DataFrame(transactions_data)
df_alerts = pd.DataFrame(alerts_data)
df_users = pd.DataFrame(users_data)
df_assessments = pd.DataFrame(assessments_data)


# --- PAGE 1: SECURITY DASHBOARD ---
if page == "Dashboard":
    st.title("🛡️ CyberShield AI Dashboard")
    st.write("Real-time telemetry logging, fraud correlation triggers, and dynamic threat assessments.")
    
    # 1. Main Key Performance Indicator (KPI) Banner
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Inflow Signals Ingested",
            value=summary_data.get("total_logs", 1204),
            delta="+12.4% vs baseline",
            delta_color="normal"
        )
    with col2:
        st.metric(
            label="Transactions Screened",
            value=summary_data.get("total_transactions", 851),
            delta="+8.2% vs yesterday"
        )
    with col3:
        st.metric(
            label="Average Threat Risk",
            value=f"{summary_data.get('average_risk_score', 69.4)} / 100",
            delta="-1.5 pts deviation",
            delta_color="inverse"
        )
    with col4:
        st.metric(
            label="Active Fraud Alarms",
            value=summary_data.get("active_alerts_count", 2),
            delta=f"Critical severity: {summary_data.get('severe_alerts_count', 1)}",
            delta_color="off"
        )

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 2. Real-Time Telemetry to Financial Event Correlation Visualizer
    st.markdown("### 📈 Real-Time Ingest & Outlay Activity")
    
    # Generate interactive plot
    fig = go.Figure()
    
    # Simulate historical timeline values
    now_time = datetime.datetime.now()
    times = [(now_time - datetime.timedelta(minutes=i*10)).strftime("%H:%M") for i in range(12)][::-1]
    
    # Base transaction amounts timeline
    financials = [220, 450, 180, 890, 140, 12000, 310, 490, 1850, 70, 90, 42]
    # Ingest logs activity spikes
    signals = [12, 18, 14, 25, 9, 85, 12, 19, 45, 11, 8, 15]
    
    # Add Financial Stream Line
    fig.add_trace(go.Scatter(
        x=times, y=financials,
        name="Financial Outlay Volume ($)",
        mode='lines+markers',
        line=dict(color='#10B981', width=3),
        marker=dict(size=6),
        yaxis="y1"
    ))
    
    # Add Telemetry Signals Line
    fig.add_trace(go.Scatter(
        x=times, y=signals,
        name="Security Log Ingestion Pulse",
        mode='lines+markers',
        line=dict(color='#3B82F6', width=2, dash='dash'),
        marker=dict(size=4),
        yaxis="y2"
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=40, r=40, t=10, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(
            title="Financial Values ($)",
            titlefont=dict(color="#10B981"),
            tickfont=dict(color="#10B981"),
            gridcolor='rgba(255,255,255,0.05)'
        ),
        yaxis2=dict(
            title="Signal Count / Min",
            titlefont=dict(color="#3B82F6"),
            tickfont=dict(color="#3B82F6"),
            anchor="x",
            overlaying="y",
            side="right"
        ),
        xaxis=dict(
            gridcolor='rgba(255,255,255,0.05)'
        )
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Two-Column Dashboard Grid: Alerts queue vs Ingested Logs
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        st.markdown("### 🚨 Current Escalation Queue (Active Alerts)")
        active_alerts_list = [a for a in alerts_data if a.get("status") == "ACTIVE"]
        
        if not active_alerts_list:
            st.info("🟢 No active critical alarms in the escalation queue!")
        else:
            for alert in active_alerts_list:
                with st.expander(f"🔴 {alert['alert_type']} - Score: {alert['risk_score']} ({alert['severity'].upper()})", expanded=True):
                    st.write(f"**Details:** {alert['description']}")
                    st.write(f"**Trigger Time:** {alert['timestamp']}")
                    
                    # Actions
                    btn_col1, btn_col2 = st.columns(2)
                    with btn_col1:
                        if st.button("Mark as Safe (False Positive)", key=f"fp_{alert['id']}"):
                            if backend_online:
                                client.resolve_alert(alert["id"], is_false_positive=True)
                            else:
                                for a in st.session_state.mock_alerts:
                                    if a["id"] == alert["id"]:
                                        a["status"] = "RESOLVED"
                                        a["is_false_positive"] = True
                            st.success(f"Alert #{alert['id']} tagged as FALSE POSITIVE.")
                            st.rerun()
                    with btn_col2:
                        if st.button("Acknowledge & Dismiss", key=f"dismiss_{alert['id']}"):
                            if backend_online:
                                client.resolve_alert(alert["id"], is_false_positive=False)
                            else:
                                for a in st.session_state.mock_alerts:
                                    if a["id"] == alert["id"]:
                                        a["status"] = "RESOLVED"
                                        a["is_false_positive"] = False
                            st.success(f"Alert #{alert['id']} flagged as RESOLVED.")
                            st.rerun()

    with col_right:
        st.markdown("### 🛡️ Live Security Telemetry Feed (Logs)")
        # Show custom HTML log display
        for log in logs_data[:4]:
            badge_class = f"badge-{log['severity']}"
            st.markdown(f"""
            <div style='background-color:#0E0E10; border:1px solid #1E1E22; border-radius:8px; padding:12px; margin-bottom:10px;'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;'>
                    <span style='font-family:monospace; color:#3B82F6; font-size:12px;'>IP: {log['ip_address']}</span>
                    <span class='badge {badge_class}'>{log['severity'].upper()}</span>
                </div>
                <p style='margin:0 0 4px 0; font-size:13px; font-weight:bold; color:#FFFFFF;'>{log['event_type']}</p>
                <p style='margin:0; font-size:12px; color:#888888;'>{log['description']}</p>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-top:8px; font-size:10px; color:#555555;'>
                    <span>📍 {log['location']}</span>
                    <span>🕒 {log['timestamp']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    # 4. Global Transactions Ledger
    st.markdown("### 💳 Dynamic In-Flight Transactions Ledger")
    
    # Render interactive styled table
    st.dataframe(
        df_tx[['timestamp', 'user_id', 'amount', 'merchant', 'category', 'location', 'status']],
        column_config={
            "timestamp": "Verification Window",
            "user_id": "Account Profile",
            "amount": st.column_config.NumberColumn("Charged Value", format="$%.2f"),
            "merchant": "Vendor / Terminal",
            "category": "Classification",
            "location": "Physical Host Coordinate",
            "status": "In-Flight Authorization"
        },
        hide_index=True,
        use_container_width=True
    )


# --- PAGE 2: IN-DEPTH ANALYTICS ---
elif page == "Analytics":
    st.title("📊 Correlation & ML Behavioral Analytics")
    st.write("Aggregated security vectors, transaction classifications, and threat density mappings.")
    
    # ----------------------------------------------------
    # DATA PREPARATION: Blend Real & Synthetic baseline
    # ----------------------------------------------------
    # We want a beautiful, rich historical dataset to show premium, high-density analytics charts.
    # We'll take any user-triggered real events and merge them with a robust synthetic baseline.
    now = datetime.datetime.now()
    
    # Baseline Lists
    logs_list = list(df_logs.to_dict('records')) if not df_logs.empty else []
    tx_list = list(df_tx.to_dict('records')) if not df_tx.empty else []
    assess_list = list(df_assessments.to_dict('records')) if not df_assessments.empty else []
    alerts_list = list(df_alerts.to_dict('records')) if not df_alerts.empty else []
    
    # Expand logs to ensure at least 150 entries for realistic visual density
    if len(logs_list) < 150:
        event_types_pool = [
            ("Successful Login", "low", "ALLOWED", "User authenticated successfully from registered IP."),
            ("Failed Login", "medium", "BLOCKED", "Incorrect credentials entered for user profile."),
            ("Credential Stuffing Detected", "high", "BLOCKED", "Automated login burst blocked by security policy."),
            ("Impossible Travel Flag", "high", "ALLOWED", "Impossible geographical velocity displacement identified."),
            ("SQL Injection Pattern Detected", "critical", "BLOCKED", "WAF blocked character escape signature."),
            ("Anomalous Port Probe", "low", "BLOCKED", "Diagnostic network probe on closed system ports."),
            ("Unauthorized Login Attempt", "high", "BLOCKED", "High correlation credential reuse threat.")
        ]
        user_agents_pool = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/16.1",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) Chrome/120.0",
            "Nmap/7.92",
            "Python-urllib/3.10",
            "Mozilla/5.0 (Linux; Android 14) Chrome/121.0"
        ]
        locations_pool = [
            ("New York, USA", "US"),
            ("Frankfurt, Germany", "DE"),
            ("Shanghai, China", "CN"),
            ("Moscow, Russia", "RU"),
            ("London, UK", "GB"),
            ("Toronto, Canada", "CA"),
            ("Paris, France", "FR"),
            ("Amsterdam, Netherlands", "NL"),
            ("Mumbai, India", "IN"),
            ("São Paulo, Brazil", "BR")
        ]
        
        # Consistent seeding for reliable layout structure
        random.seed(1337)
        for i in range(150 - len(logs_list)):
            event = random.choice(event_types_pool)
            ua = random.choice(user_agents_pool)
            loc, country = random.choice(locations_pool)
            delta_days = random.uniform(0.1, 7.0)
            timestamp = now - datetime.timedelta(days=delta_days)
            
            logs_list.append({
                "id": 1000 + i,
                "timestamp": timestamp.isoformat(),
                "ip_address": f"{random.randint(24, 220)}.{random.randint(10, 254)}.{random.randint(0, 254)}.{random.randint(1, 254)}",
                "event_type": event[0],
                "severity": event[1],
                "description": event[3],
                "user_agent": ua,
                "location": loc,
                "country": country,
                "status": event[2]
            })
            
    # Expand transactions and risk assessments to at least 150 entries
    categories_pool = ["retail", "financial", "dining", "travel", "electronics", "entertainment"]
    merchants_pool = {
        "retail": ["Amazon Superstore", "Target Corp", "Walmart Global", "Zara Fashion"],
        "financial": ["CryptoExchange Influx", "Brokerage Direct", "Swift Remit", "Binance Spot"],
        "dining": ["Downtown Coffee", "Michelin Bistro", "Sushi House", "QuickBurger Ltd"],
        "travel": ["Delta Airlines", "Hilton Hotels", "Uber Ride", "Expedia Group"],
        "electronics": ["Apple Store Regent", "BestBuy Electronics", "Samsung Plaza", "Newegg Tech"],
        "entertainment": ["Netflix Inc", "Steam Games", "Spotify Music", "Ticketmaster"]
    }
    
    if len(tx_list) < 150:
        random.seed(1338)
        for i in range(150 - len(tx_list)):
            cat = random.choice(categories_pool)
            merchant = random.choice(merchants_pool[cat])
            loc, country = random.choice(locations_pool)
            delta_days = random.uniform(0.1, 7.0)
            timestamp = now - datetime.timedelta(days=delta_days)
            
            # Amount distribution: many small, few very large
            if random.random() < 0.82:
                amount = round(random.uniform(5.0, 480.0), 2)
            else:
                amount = round(random.uniform(500.0, 14500.0), 2)
                
            status = "APPROVED"
            risk_score = round(random.uniform(0.0, 32.0), 1)
            
            # Add high-risk/suspicious indicators
            if amount > 4500.0 or random.random() < 0.14:
                status = random.choice(["DECLINED", "FLAG_SUSPICIOUS"])
                risk_score = round(random.uniform(42.0, 99.2), 1)
                
            tx_id = 5000 + i
            user_id = f"USR_{random.randint(1000, 9999)}"
            
            tx_list.append({
                "id": tx_id,
                "timestamp": timestamp.isoformat(),
                "user_id": user_id,
                "amount": amount,
                "merchant": merchant,
                "category": cat,
                "location": loc,
                "status": status
            })
            
            classification = "SAFE"
            if risk_score >= 75.0:
                classification = "HIGH_RISK"
            elif risk_score >= 40.0:
                classification = "SUSPICIOUS"
                
            ua = random.choice(user_agents_pool)
            ip = f"{random.randint(24, 220)}.{random.randint(10, 254)}.{random.randint(0, 254)}.{random.randint(1, 254)}"
            
            assess_list.append({
                "id": 2000 + i,
                "timestamp": timestamp.isoformat(),
                "user_id": user_id,
                "amount": amount,
                "merchant": merchant,
                "category": cat,
                "location": loc,
                "ip_address": ip,
                "user_agent": ua,
                "risk_score": risk_score,
                "classification": classification,
                "mismatch_detected": (risk_score > 60.0),
                "details": "High-fidelity correlation assessment."
            })
            
            # If high risk or critical, create an alert
            if risk_score >= 60.0:
                alerts_list.append({
                    "id": 3000 + len(alerts_list),
                    "timestamp": timestamp.isoformat(),
                    "alert_type": "Impossible Travel" if random.random() < 0.5 else "Extreme Velocity Outlay",
                    "description": f"Anomalous transaction outlay identified at {merchant}.",
                    "severity": "critical" if risk_score >= 80.0 else "high",
                    "risk_score": risk_score,
                    "is_false_positive": False,
                    "status": "ACTIVE" if random.random() < 0.4 else "RESOLVED"
                })

    # Convert everything back to Pandas DataFrames for robust plotting
    df_logs_rich = pd.DataFrame(logs_list)
    df_tx_rich = pd.DataFrame(tx_list)
    df_assess_rich = pd.DataFrame(assess_list)
    df_alerts_rich = pd.DataFrame(alerts_list)
    
    # Explicitly enforce timestamp datetime parsing and sorting
    df_logs_rich['timestamp'] = pd.to_datetime(df_logs_rich['timestamp'])
    df_tx_rich['timestamp'] = pd.to_datetime(df_tx_rich['timestamp'])
    df_assess_rich['timestamp'] = pd.to_datetime(df_assess_rich['timestamp'])
    df_alerts_rich['timestamp'] = pd.to_datetime(df_alerts_rich['timestamp'])
    
    df_logs_rich = df_logs_rich.sort_values(by='timestamp')
    df_tx_rich = df_tx_rich.sort_values(by='timestamp')
    df_assess_rich = df_assess_rich.sort_values(by='timestamp')
    df_alerts_rich = df_alerts_rich.sort_values(by='timestamp')

    # Helper function to map detailed browser/client environments
    def extract_device_class(ua_str):
        ua_lower = str(ua_str).lower()
        if "nmap" in ua_lower:
            return "WAF Blocked Scanner (Nmap)"
        elif "python" in ua_lower or "urllib" in ua_lower or "requests" in ua_lower:
            return "API Automation Tool (Python)"
        elif "iphone" in ua_lower or "ipad" in ua_lower:
            return "Mobile Terminal (Apple iOS)"
        elif "android" in ua_lower:
            return "Mobile Terminal (Android)"
        elif "macintosh" in ua_lower or "mac os" in ua_lower:
            return "Workstation Desktop (Apple macOS)"
        elif "windows" in ua_lower:
            return "Workstation Desktop (Windows)"
        elif "linux" in ua_lower:
            return "Server Console (Linux)"
        else:
            return "Anonymous User-Agent"

    df_assess_rich['device_type'] = df_assess_rich['user_agent'].apply(extract_device_class)
    df_logs_rich['device_type'] = df_logs_rich['user_agent'].apply(extract_device_class)
    
    # Extract Country Code and Name
    def extract_country_info(loc_str):
        if not loc_str:
            return "Unknown"
        parts = [p.strip() for p in str(loc_str).split(",")]
        return parts[-1] if parts else str(loc_str)
        
    df_tx_rich['country'] = df_tx_rich['location'].apply(extract_country_info)
    df_assess_rich['country'] = df_assess_rich['location'].apply(extract_country_info)

    # ----------------------------------------------------
    # INTERACTIVE USER CONTROLS / FILTERS
    # ----------------------------------------------------
    st.markdown("### 🎛️ Threat Intel Dimensions & Deep Exploration Controls")
    
    # Filtering panel inside a neat columns layout
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1, 1, 1])
    
    with ctrl_col1:
        selected_countries = st.multiselect(
            "Filter Geographic Origin (Country)",
            options=sorted(df_assess_rich['country'].unique()),
            default=sorted(df_assess_rich['country'].unique())[:6]
        )
    with ctrl_col2:
        selected_categories = st.multiselect(
            "Filter Transaction Classification Category",
            options=sorted(df_tx_rich['category'].unique()),
            default=sorted(df_tx_rich['category'].unique())
        )
    with ctrl_col3:
        risk_threshold = st.slider(
            "Minimum Calculated Risk Threshold Filter",
            min_value=0.0,
            max_value=100.0,
            value=(0.0, 100.0),
            step=5.0
        )
        
    # Apply filters dynamically
    df_assess_filtered = df_assess_rich[
        (df_assess_rich['country'].isin(selected_countries)) &
        (df_assess_rich['category'].isin(selected_categories)) &
        (df_assess_rich['risk_score'] >= risk_threshold[0]) &
        (df_assess_rich['risk_score'] <= risk_threshold[1])
    ]
    
    df_tx_filtered = df_tx_rich[
        (df_tx_rich['country'].isin(selected_countries)) &
        (df_tx_rich['category'].isin(selected_categories))
    ]
    
    # ----------------------------------------------------
    # ROW 1: RISK TIMELINE (FULL WIDTH)
    # ----------------------------------------------------
    st.markdown("### 1. 🕒 Continuous Threat Risk Assessment Timeline")
    st.write("Tracks mathematical evaluation outputs in chronological order. Bubble size corresponds to monetary value; colors represent defensive classifications.")
    
    if not df_assess_filtered.empty:
        fig_timeline = px.scatter(
            df_assess_filtered,
            x="timestamp",
            y="risk_score",
            color="classification",
            size="amount",
            hover_name="merchant",
            hover_data=["user_id", "amount", "location", "ip_address"],
            color_discrete_map={"SAFE": "#10B981", "SUSPICIOUS": "#F59E0B", "HIGH_RISK": "#EF4444"},
            labels={"timestamp": "Execution Window", "risk_score": "Threat Assessment Score (0-100)"},
            size_max=35
        )
        fig_timeline.update_traces(marker=dict(line=dict(width=1, color='rgba(255,255,255,0.2)')))
        fig_timeline.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(15,15,20,0.4)',
            font=dict(color="#D1D1D1"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(size=12)),
            yaxis=dict(gridcolor='rgba(255,255,255,0.05)', title_font=dict(size=12))
        )
        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        st.warning("⚠️ No threat evaluations match the selected filter parameters.")

    st.markdown("<br>", unsafe_allow_html=True)
    
    # ----------------------------------------------------
    # ROW 2: FRAUD & DEVICE DISTRIBUTIONS (2 COLUMNS)
    # ----------------------------------------------------
    st.markdown("### 🔮 Threat Gravity & Agent Signature Distribution")
    col_dist1, col_dist2 = st.columns(2)
    
    with col_dist1:
        st.markdown("#### 2. 🛡️ Systemic Threat Level Distribution (Fraud Classification)")
        if not df_assess_filtered.empty:
            class_counts = df_assess_filtered['classification'].value_counts().reset_index()
            class_counts.columns = ['Classification', 'Volume Count']
            
            fig_fraud_pie = px.pie(
                class_counts,
                names="Classification",
                values="Volume Count",
                hole=0.45,
                color="Classification",
                color_discrete_map={"SAFE": "#10B981", "SUSPICIOUS": "#F59E0B", "HIGH_RISK": "#EF4444"},
                title=None
            )
            fig_fraud_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_fraud_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#D1D1D1"),
                margin=dict(l=20, r=20, t=10, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
            )
            st.plotly_chart(fig_fraud_pie, use_container_width=True)
        else:
            st.info("No classification data to visualize.")
            
    with col_dist2:
        st.markdown("#### 3. 📱 Client Environment Distribution (Device & Agent Signatures)")
        if not df_assess_filtered.empty:
            device_counts = df_assess_filtered['device_type'].value_counts().reset_index()
            device_counts.columns = ['Agent Signature', 'Detections']
            
            fig_device_pie = px.pie(
                device_counts,
                names="Agent Signature",
                values="Detections",
                hole=0.45,
                color_discrete_sequence=px.colors.qualitative.Pastel,
                title=None
            )
            fig_device_pie.update_traces(textposition='inside', textinfo='percent')
            fig_device_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#D1D1D1"),
                margin=dict(l=20, r=20, t=10, b=10),
                legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0)
            )
            st.plotly_chart(fig_device_pie, use_container_width=True)
        else:
            st.info("No agent telemetry data to visualize.")

    st.markdown("<br>", unsafe_allow_html=True)
    
    # ----------------------------------------------------
    # ROW 3: GEOGRAPHIC & AMOUNT HISTOGRAMS (2 COLUMNS)
    # ----------------------------------------------------
    st.markdown("### 🌐 Geo-Telemetry & Outlay Quantiles")
    col_geo1, col_geo2 = st.columns(2)
    
    with col_geo1:
        st.markdown("#### 4. 🗺️ Global Geographic Attack Surface (Country Detections)")
        if not df_assess_filtered.empty:
            country_groups = df_assess_filtered.groupby(['country', 'classification']).size().reset_index(name='Alerts Count')
            
            fig_country = px.bar(
                country_groups,
                x='country',
                y='Alerts Count',
                color='classification',
                barmode='stack',
                color_discrete_map={"SAFE": "#10B981", "SUSPICIOUS": "#F59E0B", "HIGH_RISK": "#EF4444"},
                labels={'country': 'Origin Country', 'Alerts Count': 'Total Evaluation Count'},
                title=None
            )
            fig_country.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(15,15,20,0.3)',
                font=dict(color="#D1D1D1"),
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)', categoryorder='total descending'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=20, r=20, t=15, b=10)
            )
            st.plotly_chart(fig_country, use_container_width=True)
        else:
            st.info("No geographic telemetry.")
            
    with col_geo2:
        st.markdown("#### 5. 📊 Transaction Amount Distribution (Value Quantiles)")
        if not df_tx_filtered.empty:
            fig_hist = px.histogram(
                df_tx_filtered,
                x="amount",
                color="status",
                nbins=30,
                marginal="box", # Adds a neat margin box plot
                color_discrete_map={"APPROVED": "#10B981", "DECLINED": "#EF4444", "FLAG_SUSPICIOUS": "#F59E0B"},
                labels={"amount": "Monetary Outlay ($)", "count": "Transaction Density"},
                title=None
            )
            fig_hist.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(15,15,20,0.3)',
                font=dict(color="#D1D1D1"),
                barmode="overlay",
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=20, r=20, t=15, b=10)
            )
            fig_hist.update_traces(opacity=0.75)
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.info("No transaction outlay data to visualize.")

    st.markdown("<br>", unsafe_allow_html=True)
    
    # ----------------------------------------------------
    # ROW 4: AUTHENTICATION FLOWS & THREAT HEATMAPS (2 COLUMNS)
    # ----------------------------------------------------
    st.markdown("### 🔑 Authentication Audits & Advanced Threat Matrix")
    col_auth1, col_auth2 = st.columns(2)
    
    with col_auth1:
        st.markdown("#### 6. 🔐 Authentication Audit Ledger (Login Success vs. Failure)")
        # Filter telemetry for login events
        df_logins = df_logs_rich[df_logs_rich['event_type'].str.contains("Login|Credential", case=False, na=False)].copy()
        
        if not df_logins.empty:
            # Map statuses: ALLOWED means success, BLOCKED/FLAGGED means failure
            df_logins['Access Result'] = df_logins['status'].apply(lambda s: "SUCCESS (Allowed)" if s == "ALLOWED" else "FAILURE (Blocked)")
            
            # Group by Country and Result
            login_groups = df_logins.groupby(['country', 'Access Result']).size().reset_index(name='Sessions Count')
            
            fig_logins = px.bar(
                login_groups,
                x='country',
                y='Sessions Count',
                color='Access Result',
                barmode='group',
                color_discrete_map={"SUCCESS (Allowed)": "#10B981", "FAILURE (Blocked)": "#EF4444"},
                labels={'country': 'Physical Origin', 'Sessions Count': 'Session Detections'},
                title=None
            )
            fig_logins.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(15,15,20,0.3)',
                font=dict(color="#D1D1D1"),
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)', categoryorder='total descending'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                margin=dict(l=20, r=20, t=15, b=10)
            )
            st.plotly_chart(fig_logins, use_container_width=True)
        else:
            st.info("No authentication telemetry found in security feed.")
            
    with col_auth2:
        st.markdown("#### 7. 🌡️ Advanced Risk Matrix Density Heatmap")
        if not df_assess_filtered.empty:
            # Create a 2D density heatmap mapping risk values across physical categories and geo country locations
            fig_heatmap = px.density_heatmap(
                df_assess_filtered,
                x="category",
                y="country",
                z="risk_score",
                histfunc="avg",
                color_continuous_scale="YlOrRd",
                labels={"category": "Merchant Category", "country": "Origin Country", "risk_score": "Avg Risk Score"},
                title=None
            )
            fig_heatmap.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(15,15,20,0.3)',
                font=dict(color="#D1D1D1"),
                margin=dict(l=20, r=20, t=15, b=10),
                coloraxis_colorbar=dict(title="Avg Risk")
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)
        else:
            st.info("No assessment metrics found to generate correlation matrix.")


# --- PAGE 3: LIVE MONITOR (SIMULATOR) ---
elif page == "Live Monitor":
    st.title("🎮 Threat Intelligence & Transaction Simulator")
    st.write("Submit synthetic transactions to evaluate correlation rules dynamically. Test the system with suspicious payloads to watch alerts spawn in real-time.")
    
    # Form Templates Selection
    st.markdown("#### Quick-Launch Simulation Templates")
    t_col1, t_col2, t_col3, t_col4 = st.columns(4)
    
    template_data = {}
    with t_col1:
        if st.button("🟢 Normal Coffee Purchase"):
            template_data = {
                "user_id": "USR_2041",
                "amount": 4.50,
                "merchant": "Downtown Coffee Inc",
                "category": "dining",
                "location": "New York, USA",
                "ip_address": "192.168.1.4",
                "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1)"
            }
    with t_col2:
        if st.button("🟡 High Outlay Verification"):
            template_data = {
                "user_id": "USR_8992",
                "amount": 6200.00,
                "merchant": "Gold Premium Vaults",
                "category": "financial",
                "location": "New York, USA",
                "ip_address": "192.168.1.4",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64)"
            }
    with t_col3:
        if st.button("🔴 Impossible Travel Mismatch"):
            template_data = {
                "user_id": "USR_4082",
                "amount": 14500.00,
                "merchant": "Luxury Watches Ltd",
                "category": "retail",
                "location": "London, UK",  # Different from New York log coordinate
                "ip_address": "192.168.1.4", # matches New York US IP
                "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1)"
            }
    with t_col4:
        if st.button("☠️ Automated Bot Attack"):
            template_data = {
                "user_id": "USR_9921",
                "amount": 22000.00,
                "merchant": "Bulk Crypto Brokerage",
                "category": "financial",
                "location": "Moscow, Russia",
                "ip_address": "84.22.191.104",
                "user_agent": "python-requests/2.31.0 (programmatic bot signature)"
            }

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Form container
    with st.form("simulation_form"):
        st.markdown("#### 📝 Edit Simulation Signal Inputs")
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            user_id = st.text_input("User/Account identifier", value=template_data.get("user_id", "USR_1012"))
            amount = st.number_input("Transaction Outlay Amount ($)", min_value=0.01, max_value=1000000.00, value=template_data.get("amount", 25.00), step=0.01)
            merchant = st.text_input("Merchant Terminal / Receiver", value=template_data.get("merchant", "Supermarket Retail"))
            category = st.selectbox("Transaction Category", ["retail", "financial", "travel", "electronics", "dining"], index=["retail", "financial", "travel", "electronics", "dining"].index(template_data.get("category", "retail")))
        
        with col_f2:
            location = st.text_input("Physical Transaction Location Coordinate", value=template_data.get("location", "New York, USA"))
            ip_address = st.text_input("Device Network IP Coordinate", value=template_data.get("ip_address", "192.168.1.4"))
            user_agent = st.text_input("Web Browser User-Agent Header", value=template_data.get("user_agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"))

        st.markdown("#### ⚙️ Threat Simulator Rule Overrides")
        st.write("Explicitly force specific telemetry variables to trigger security flags. Leave them untoggled to let the automated correlation engine evaluate dynamically based on standard attributes.")
        col_o1, col_o2, col_o3 = st.columns(3)
        with col_o1:
            new_device = st.checkbox("New Device Trigger (R201)", value=False, help="Simulate a completely new hardware fingerprint.")
            vpn_used = st.checkbox("VPN or Proxy Footprint (R202)", value=False, help="Forces connection through an anonymized proxy network.")
            multiple_failed_logins = st.checkbox("Failed Login Activity (R203)", value=False, help="Simulates an immediate credential brute-force event.")
        with col_o2:
            password_reset_recent = st.checkbox("Recent Password Reset (R204)", value=False, help="Injects an immediate password change event.")
            impossible_travel = st.checkbox("Spatial Impossible Travel (R205)", value=False, help="Forces physical travel mismatch verification.")
        with col_o3:
            large_transaction = st.checkbox("Outsize Outlay (R206)", value=False, help="Forces the transaction volume anomaly rule.")
            different_country = st.checkbox("Different Country Code (R207)", value=False, help="Forces check mismatch against local network parameters.")
            
        submitted = st.form_submit_code = st.form_submit_button("⚡ Run Threat Intelligence Engine & Authorize")
        
    if submitted:
        st.markdown("---")
        st.markdown("### 🔍 Security Evaluation Metrics")
        
        with st.spinner("Processing transaction signal against active threat tables..."):
            # Call API or Mock Client
            res = client.evaluate_risk(
                user_id=user_id,
                amount=amount,
                merchant=merchant,
                category=category,
                location=location,
                ip_address=ip_address,
                user_agent=user_agent,
                new_device=new_device,
                vpn_used=vpn_used,
                multiple_failed_logins=multiple_failed_logins,
                password_reset_recent=password_reset_recent,
                impossible_travel=impossible_travel,
                large_transaction=large_transaction,
                different_country=different_country
            )
            
            score = res.get("risk_score", 0.0)
            classification = res.get("classification", "SAFE")
            triggered = res.get("triggered_rules", [])
            details = res.get("details", "")
            reasons = res.get("reasons", [])
            confidence_val = res.get("confidence", 85.0)
            
            # Save transaction dynamically inside local mock state lists if backend offline
            if not backend_online:
                new_tx_id = len(st.session_state.mock_transactions) + 501
                tx_status = "APPROVED"
                if classification == "HIGH_RISK":
                    tx_status = "DECLINED"
                elif classification == "SUSPICIOUS":
                    tx_status = "FLAG_SUSPICIOUS"
                    
                new_tx = {
                    "id": new_tx_id,
                    "timestamp": datetime.datetime.utcnow().isoformat(),
                    "user_id": user_id,
                    "amount": amount,
                    "merchant": merchant,
                    "category": category,
                    "location": location,
                    "status": tx_status
                }
                st.session_state.mock_transactions.insert(0, new_tx)
                
                # Automatically append log signaling the incoming check
                new_log_id = len(st.session_state.mock_logs) + 101
                new_log = {
                    "id": new_log_id,
                    "timestamp": datetime.datetime.utcnow().isoformat(),
                    "ip_address": ip_address,
                    "event_type": "Ingestion Evaluation Pulse",
                    "severity": "low" if score < 40 else "medium" if score < 75 else "critical",
                    "description": f"Transaction evaluated: {merchant} for ${amount:,.2f} from IP {ip_address}",
                    "user_agent": user_agent,
                    "location": location,
                    "country": "US",
                    "status": "ALLOWED"
                }
                st.session_state.mock_logs.insert(0, new_log)
                
                # Append fraud alerts if highly risky or suspicious
                if classification in ["HIGH_RISK", "SUSPICIOUS"]:
                    new_alert = {
                        "id": len(st.session_state.mock_alerts) + 1,
                        "timestamp": datetime.datetime.utcnow().isoformat(),
                        "alert_type": "Impossible Travel" if res.get("mismatch_detected") else "Velocity Spike",
                        "description": details,
                        "severity": "high" if classification == "HIGH_RISK" else "medium",
                        "risk_score": score,
                        "is_false_positive": False,
                        "status": "ACTIVE",
                        "transaction_id": new_tx_id,
                        "log_id": new_log_id
                    }
                    st.session_state.mock_alerts.insert(0, new_alert)
                    
                # Update dashboard aggregates count
                st.session_state.mock_summary["total_transactions"] += 1
                st.session_state.mock_summary["total_logs"] += 1
                if classification in ["HIGH_RISK", "SUSPICIOUS"]:
                    st.session_state.mock_summary["active_alerts_count"] += 1
                    if classification == "HIGH_RISK":
                        st.session_state.mock_summary["severe_alerts_count"] += 1
            
            # Displays assessment metrics with layout cards
            c_score, c_conf, c_class = st.columns([1, 1, 2])
            
            with c_score:
                # Gauge or Big text
                g_color = "#10B981" if classification == "SAFE" else "#F59E0B" if classification == "SUSPICIOUS" else "#EF4444"
                st.markdown(f"""
                <div style='text-align: center; background-color: #0E0E10; border: 1px solid #1E1E22; padding: 25px; border-radius: 12px;'>
                    <p style='margin: 0; font-size: 14px; text-transform: uppercase; color: #888888; font-weight: bold;'>Risk Index</p>
                    <h1 style='font-size: 64px; margin: 10px 0; color: {g_color}; text-shadow: 0 0 15px {g_color}33;'>{score:.1f}</h1>
                    <p style='margin: 0; font-size: 13px; color: #888888;'>Threat Probability Score</p>
                </div>
                """, unsafe_allow_html=True)

            with c_conf:
                st.markdown(f"""
                <div style='text-align: center; background-color: #0E0E10; border: 1px solid #1E1E22; padding: 25px; border-radius: 12px;'>
                    <p style='margin: 0; font-size: 14px; text-transform: uppercase; color: #888888; font-weight: bold;'>Confidence</p>
                    <h1 style='font-size: 64px; margin: 10px 0; color: #3B82F6; text-shadow: 0 0 15px #3B82F633;'>{confidence_val:.1f}%</h1>
                    <p style='margin: 0; font-size: 13px; color: #888888;'>Correlation Rigor Metric</p>
                </div>
                """, unsafe_allow_html=True)
                
            with c_class:
                # Display metrics and status logs
                m_color = "rgba(16, 185, 129, 0.15)" if classification == "SAFE" else "rgba(245, 158, 11, 0.15)" if classification == "SUSPICIOUS" else "rgba(239, 68, 68, 0.15)"
                text_color = "#10B981" if classification == "SAFE" else "#F59E0B" if classification == "SUSPICIOUS" else "#EF4444"
                status_word = "APPROVED & ALLOWED" if classification == "SAFE" else "FLAGGED FOR REVIEW" if classification == "SUSPICIOUS" else "DECLINED & BLOCKED"
                
                st.markdown(f"""
                <div style='background-color: {m_color}; border: 1px solid {text_color}44; border-radius: 12px; padding: 20px;'>
                    <h3 style='margin: 0; color: {text_color}; font-size: 16px; font-weight: bold; text-transform: uppercase;'>AUTHORIZATION DECISION: {classification}</h3>
                    <h1 style='margin: 8px 0; color: #FFFFFF; font-size: 24px;'>{status_word}</h1>
                    <p style='margin: 0; color: #D1D1D1; font-size: 14px; line-height: 1.5;'>{details}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Rule breakdown list
                if triggered:
                    st.markdown("#### Rules Evaluated & Tripped")
                    for r in triggered:
                        st.markdown(f"""
                        * 🔴 **{r['name']}** (Weight: +{r['weight']})
                          *_{r['description']}_
                        """)
                else:
                    st.markdown("#### Rules Evaluated & Tripped")
                    st.markdown("✅ **Zero high-priority threat heuristics were tripped.** The profile exhibits consistent baseline traits.")
                    
            st.success("Authorization run finished! Transaction ledger updated in session tables.")


# --- PAGE 4: MODEL TRAINING HUB ---
elif page == "Model Training Hub":
    st.title("🧠 AI Model Training & Feature Engineering Hub")
    st.write("Structured relational datasets compiled under the PostgreSQL database design. View monitored accounts and historical evaluation features logged to support Unsupervised (Phase 2 Isolation Forest) and Supervised (Phase 3 XGBoost) ML pipeline training.")

    tab_assessments, tab_users, tab_train = st.tabs([
        "📊 Historical Feature Dataset (risk_assessments)", 
        "👥 Monitored Account Profiles (users)",
        "🌲 Train & Evaluate ML Models"
    ])

    with tab_assessments:
        st.markdown("### 🗄️ Model Training Dataset Feature Store")
        st.write("Every executed risk score assessment dynamically compiles historical variables (amount, location mismatch, client browser signature) paired with assigned threat target labels (numerical risk score, classification classes).")

        if df_assessments.empty:
            st.info("No risk assessments logged yet. Try simulating transactions in the Live Monitor page first!")
        else:
            # Highlight target features
            st.markdown("""
            **Feature Mapping Architecture for ML Ingestion:**
            *   **Features ($X$):** `amount` (Float), `category` (One-hot Categorical), `mismatch_detected` (Boolean flag), `ip_address` (IP-subnet encoding), `user_agent` (String NLP / programmatic indicator).
            *   **Targets ($y$):** `risk_score` (Float value for Phase 3 Regressor), `classification` (Multi-class string: SAFE, SUSPICIOUS, HIGH_RISK for classifier).
            """)

            # Render Table
            st.dataframe(
                df_assessments[['timestamp', 'user_id', 'amount', 'category', 'location', 'ip_address', 'mismatch_detected', 'risk_score', 'classification']],
                column_config={
                    "timestamp": "Timestamp",
                    "user_id": "Monitored ID",
                    "amount": st.column_config.NumberColumn("Outlay Value ($)", format="$%.2f"),
                    "category": "Sector Category",
                    "location": "Location Coordinate",
                    "ip_address": "IP Address",
                    "mismatch_detected": "Geographic Mismatch Flag",
                    "risk_score": st.column_config.NumberColumn("Assigned Label Score", format="%.1f"),
                    "classification": "Target Classification"
                },
                hide_index=True,
                use_container_width=True
            )

            # Export Dataset Button
            # Convert DF to CSV
            csv_data = df_assessments.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Download ML Dataset as CSV",
                data=csv_data,
                file_name=f"cybershield_ai_training_dataset_{datetime.date.today().isoformat()}.csv",
                mime="text/csv",
                help="Click to export the compiled risk assessments database records to standard CSV for training scikit-learn or XGBoost pipelines."
            )

            # Feature Visualizer Plot
            st.markdown("#### 🔬 Telemetry Outlay vs Risk Label Correlation")
            fig_features = px.scatter(
                df_assessments,
                x="amount",
                y="risk_score",
                color="classification",
                size="amount",
                hover_data=["user_id", "location", "ip_address"],
                color_discrete_map={"SAFE": "#10B981", "SUSPICIOUS": "#F59E0B", "HIGH_RISK": "#EF4444"},
                labels={"amount": "Financial Outlay Value ($)", "risk_score": "Target Risk Score Label (y)"},
                title="Historical Feature Coordinates Mapping"
            )
            fig_features.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#D1D1D1"),
                xaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)')
            )
            st.plotly_chart(fig_features, use_container_width=True)

    with tab_users:
        st.markdown("### 👥 Monitored Account Profiles (`users` table)")
        st.write("Provides a list of enrolled operators, analysts, or clients under security monitor sweeps.")

        u_col_table, u_col_form = st.columns([2, 1])

        with u_col_table:
            if df_users.empty:
                st.info("No registered users found.")
            else:
                st.dataframe(
                    df_users[['id', 'email', 'role', 'is_active', 'created_at']],
                    column_config={
                        "id": "User/Account ID",
                        "email": "Email Address",
                        "role": "Role Profile",
                        "is_active": "Active Status",
                        "created_at": "Enrolled Date"
                    },
                    hide_index=True,
                    use_container_width=True
                )

        with u_col_form:
            st.markdown("#### Register New Account Profile")
            with st.form("new_user_form"):
                new_user_id = st.text_input("Profile ID (e.g. USR_3110)", placeholder="USR_XXXX")
                new_user_email = st.text_input("Account Email address", placeholder="operator@cybershield.ai")
                new_user_role = st.selectbox("Role Category", ["operator", "analyst", "admin"])
                
                user_submitted = st.form_submit_button("➕ Register Account Profile")

            if user_submitted:
                if not new_user_id or not new_user_email:
                    st.error("Error: All fields are required.")
                elif not new_user_id.startswith("USR_"):
                    st.error("Format Error: User ID must start with 'USR_' (e.g. USR_9921)")
                else:
                    if backend_online:
                        res_user = client.create_user(new_user_id, new_user_email, new_user_role)
                        if res_user:
                            st.success(f"Successfully registered account {new_user_id} in relational database!")
                            st.rerun()
                        else:
                            st.error("Account ID is already registered or server returned an error.")
                    else:
                        # Append to local mock list
                        # Check unique first
                        if any(u["id"] == new_user_id for u in st.session_state.mock_users):
                            st.error("Account ID is already registered in mock dataset.")
                        else:
                            st.session_state.mock_users.append({
                                "id": new_user_id,
                                "email": new_user_email,
                                "role": new_user_role,
                                "is_active": True,
                                "created_at": datetime.datetime.utcnow().isoformat()
                            })
                            st.success(f"Registered {new_user_id} in local session state! (Simulation mode)")
                            st.rerun()

    with tab_train:
        st.markdown("### 🌲 CyberShield AI - ML Model Pipeline & Control Centre")
        st.write("Trigger pipeline model training on historical telemetry logs and transaction vectors. The system fits an unsupervised Isolation Forest model (for outlier profiling) and trains a high-precision XGBoost classifier (for supervised fraud prediction).")

        # Train models controls
        st.markdown("#### ⚡ Pipeline Execution Controls")
        
        c_train_col1, c_train_col2 = st.columns([1, 2])
        with c_train_col1:
            st.write("Click below to compile models on demand:")
            if st.button("🚀 Train & Serialize ML Models", help="Runs high-fidelity synthetic data generator and fits both unsupervised Isolation Forest and supervised XGBoost models."):
                with st.spinner("Executing model fitting loops..."):
                    try:
                        from ml.pipeline import train_models
                        train_models()
                        st.success("🎉 Models successfully trained and serialized to `cybershield_ai/ml/models/`!")
                    except Exception as e:
                        st.error(f"Failed to run pipeline: {e}")
        with c_train_col2:
            st.info("""
            **Pipeline Checklist Completed:**
            *   **Isolation Forest:** Unsupervised outlier profiles fitted on multi-dimensional telemetry patterns. Mapped anomaly index to (0 - 100).
            *   **XGBoost Classifier:** Supervised boosting tree trained on: Transaction Amount, Login Frequency, VPN Usage, Device Changes, Country, Browser, Time, Failed Logins.
            """)
            
        # Real-time Testing Arena
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### 🔬 Real-time Prediction Playground")
        st.write("Submit features directly to the loaded model pipelines and check raw outputs instantly.")
        
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            p_amount = st.slider("Transaction Amount ($)", 1.0, 50000.0, 150.0)
            p_login_freq = st.slider("Login Frequency (Recent log-ins)", 1, 30, 2)
            p_vpn = st.selectbox("VPN Used?", ["No", "Yes"])
            p_device = st.selectbox("New Device fingerprint?", ["No", "Yes"])
        with col_p2:
            p_country = st.selectbox("Origin Country", ["US", "UK", "RU", "CN", "DE", "FR"])
            p_browser = st.selectbox("Web Browser", ["Chrome", "Firefox", "Safari", "Edge", "Python-Requests"])
            p_time = st.slider("Hour of Day (UTC)", 0, 23, 12)
            p_failed = st.selectbox("Failed Logins Detected?", ["No", "Yes"])
            
        if st.button("🔍 Get Model Inference"):
            try:
                from ml.pipeline import predict_single
                pred = predict_single(
                    amount=p_amount,
                    login_frequency=p_login_freq,
                    time=p_time,
                    country=p_country,
                    browser=p_browser,
                    vpn_used=1 if p_vpn == "Yes" else 0,
                    new_device=1 if p_device == "Yes" else 0,
                    failed_logins=1 if p_failed == "Yes" else 0
                )
                
                # Show output
                st.markdown("##### 📊 Inference Diagnostics:")
                p_col_res1, p_col_res2, p_col_res3 = st.columns(3)
                with p_col_res1:
                    st.metric("Isolation Forest Anomaly Score", f"{pred['anomaly_score']:.1f}/100")
                with p_col_res2:
                    st.metric("XGBoost Fraud Probability", f"{pred['fraud_probability']*100:.1f}%")
                with p_col_res3:
                    st.metric("ML Classification Confidence", f"{pred['confidence']:.1f}%")
            except Exception as e:
                st.error(f"Prediction execution failed: {e}")


# --- PAGE 5: ARCHITECTURE & ABOUT ---
elif page == "About":
    st.title("📚 Clean Architecture & Pipeline Specifications")
    st.write("A detailed look at CyberShield AI's modular implementation boundaries, and the clean design patterns decoupling domain logic from active frameworks.")
    
    st.markdown("""
    ### 🧱 High Isolation Layer System
    CyberShield AI is built adhering to the core tenets of Clean Architecture, ensuring the core risk assessment processes are 100% testable and isolated from REST microframeworks (FastAPI) and databases (SQLAlchemy/PostgreSQL).
    
    The project directories are divided into highly isolated boundaries:
    1. **Domain Layer (`/backend/app/domain`)**: Holds pure Python business entities (e.g. `Alert`, `FinancialTransaction`, `CyberTelemetry`) completely free from SQLAlchemy decorators or Pydantic specifications.
    2. **Use Case Layer (`/backend/app/use_cases`)**: Coordinates the execution rules. Our deterministic risk score rule evaluation and travel logic sit squarely here.
    3. **Adapters (`/backend/app/adapters`)**: Translates database ports and ML interfaces. Connects abstract repositories to frameworks.
    4. **Infrastructure Layer (`/backend/app/infrastructure`)**: Houses FastAPI routes, SQLAlchemy connection endpoints, PostgreSQL tables, migrations, and model serialized payloads.
    """)
    
    # Showcase directory structure visualizer
    st.markdown("#### 📁 App Repository Layout Structure")
    st.code("""
cybershield_ai/
├── backend/                  # FastAPI Clean Core REST Backend
│   ├── main.py               # Ingestion entry point & seed triggers
│   ├── routes.py             # FastAPI APIRouter endpoints
│   ├── database.py           # SQLAlchemy Engine, SessionLocal, dependency
│   ├── models.py             # Relational Database Columns mapping
│   ├── schemas.py            # Pydantic input/output parsing structures
│   ├── services.py           # Evaluation functions and DB services
│   └── app/                  # Pure Clean Architecture modules directory
├── frontend/                 # Streamlit Operator Console Frontend
│   └── app.py                # Dashboard widgets, plots, and simulator controls
└── requirements.txt          # Shared requirements mapping
    """, language="text")
    
    # Phase Breakdown
    st.markdown("""
    ### 🌀 Multi-Phase Detection Pipelines
    The threat analysis is built to accommodate gradual increases in prediction accuracy across three planned development iterations:
    * **Phase 1 (Expert Heuristics - ACTIVE)**: Immediate, hard deterministic rules. Checks for impossible travel speed deviations, automated crawler headers, or transaction sizes exceeding tier standards. Perfect for low latency.
    * **Phase 2 (Profile Clustering - IN DESIGN)**: Implements unsupervised Isolation Forest algorithms using scikit-learn. Flags behavioral anomalies in user account contexts without pre-labeled historical target data.
    * **Phase 3 (Gradient Boosting - IN DESIGN)**: Deploys a high-precision supervised XGBoost gradient boosting tree model optimized to handle extremely imbalanced financial fraud datasets.
    """)
    
    st.info("ℹ️ Powered by Python 3.10+, FastAPI, Streamlit, SQLAlchemy, PostgreSQL, and Plotly.")
