import datetime
import requests
import json

# --- FALLBACK HIGH-FIDELITY DATA GENERATOR (MOCKS) ---
class CyberMockData:
    @staticmethod
    def get_logs():
        now = datetime.datetime.utcnow()
        return [
            {
                "id": 101,
                "timestamp": (now - datetime.timedelta(minutes=15)).isoformat(),
                "ip_address": "192.168.1.4",
                "event_type": "Impossible Travel Flag",
                "severity": "critical",
                "description": "Device fingerprint mismatch inside 15 min travel window.",
                "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1)",
                "location": "New York, USA",
                "country": "US",
                "status": "ALLOWED"
            },
            {
                "id": 102,
                "timestamp": (now - datetime.timedelta(minutes=32)).isoformat(),
                "ip_address": "198.51.100.42",
                "event_type": "Credential Stuffing Detected",
                "severity": "medium",
                "description": "Automated login burst blocked by Rule ID: 404-X.",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64)",
                "location": "Frankfurt, Germany",
                "country": "DE",
                "status": "BLOCKED"
            },
            {
                "id": 103,
                "timestamp": (now - datetime.timedelta(hours=1, minutes=5)).isoformat(),
                "ip_address": "203.0.113.88",
                "event_type": "Unauthorized Login Attempt",
                "severity": "high",
                "description": "High Correlation: Swift Code mismatch with device location.",
                "user_agent": "Python-urllib/3.10",
                "location": "Shanghai, China",
                "country": "CN",
                "status": "BLOCKED"
            },
            {
                "id": 104,
                "timestamp": (now - datetime.timedelta(hours=2)).isoformat(),
                "ip_address": "84.22.191.104",
                "event_type": "SQL Injection Pattern Detected",
                "severity": "critical",
                "description": "WAF blocks escape block on transaction history fetch request.",
                "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15)",
                "location": "Moscow, Russia",
                "country": "RU",
                "status": "BLOCKED"
            },
            {
                "id": 105,
                "timestamp": (now - datetime.timedelta(hours=3, minutes=12)).isoformat(),
                "ip_address": "12.45.99.201",
                "event_type": "Anomalous Port Probe",
                "severity": "low",
                "description": "Standard diagnostic telemetry port scan identified.",
                "user_agent": "Nmap/7.92",
                "location": "London, UK",
                "country": "GB",
                "status": "BLOCKED"
            }
        ]

    @staticmethod
    def get_transactions():
        now = datetime.datetime.utcnow()
        return [
            {
                "id": 501,
                "timestamp": (now - datetime.timedelta(minutes=5)).isoformat(),
                "user_id": "USR_8812",
                "amount": 12400.00,
                "merchant": "Luxury Watches Ltd",
                "category": "retail",
                "location": "London, UK",
                "status": "DECLINED"
            },
            {
                "id": 502,
                "timestamp": (now - datetime.timedelta(minutes=28)).isoformat(),
                "user_id": "USR_4091",
                "amount": 450.00,
                "merchant": "Amazon Superstore",
                "category": "retail",
                "location": "Frankfurt, Germany",
                "status": "APPROVED"
            },
            {
                "id": 503,
                "timestamp": (now - datetime.timedelta(hours=1, minutes=10)).isoformat(),
                "user_id": "USR_9915",
                "amount": 1850.50,
                "merchant": "CryptoExchange Influx",
                "category": "financial",
                "location": "Nassau, Bahamas",
                "status": "APPROVED"
            },
            {
                "id": 504,
                "timestamp": (now - datetime.timedelta(hours=1, minutes=45)).isoformat(),
                "user_id": "USR_2214",
                "amount": 34.20,
                "merchant": "Downtown Coffee",
                "category": "dining",
                "location": "New York, USA",
                "status": "APPROVED"
            },
            {
                "id": 505,
                "timestamp": (now - datetime.timedelta(hours=2, minutes=30)).isoformat(),
                "user_id": "USR_1092",
                "amount": 7500.00,
                "merchant": "Apple Store Regent",
                "category": "electronics",
                "location": "London, UK",
                "status": "FLAG_SUSPICIOUS"
            }
        ]

    @staticmethod
    def get_alerts():
        now = datetime.datetime.utcnow()
        return [
            {
                "id": 1,
                "timestamp": (now - datetime.timedelta(minutes=5)).isoformat(),
                "alert_type": "Impossible Travel",
                "description": "Discrepancy: Account authenticated in New York, USA but transacting in London, UK ($12,400.00) within 15 mins.",
                "severity": "critical",
                "risk_score": 84.2,
                "is_false_positive": False,
                "status": "ACTIVE",
                "transaction_id": 501,
                "log_id": 101
            },
            {
                "id": 2,
                "timestamp": (now - datetime.timedelta(hours=2, minutes=30)).isoformat(),
                "alert_type": "Extreme Velocity Outlay",
                "description": "High Correlation: Bulk electronics charge deviates from standard consumer baseline score.",
                "severity": "high",
                "risk_score": 71.5,
                "is_false_positive": False,
                "status": "ACTIVE",
                "transaction_id": 505,
                "log_id": None
            },
            {
                "id": 3,
                "timestamp": (now - datetime.timedelta(hours=6)).isoformat(),
                "alert_type": "Credential Stuffing Detected",
                "description": "Automated login burst blocked by Rule ID: 404-X.",
                "severity": "medium",
                "risk_score": 52.5,
                "is_false_positive": False,
                "status": "RESOLVED",
                "transaction_id": None,
                "log_id": 102
            }
        ]

    @staticmethod
    def get_summary():
        return {
            "total_logs": 1204,
            "total_transactions": 851,
            "average_risk_score": 69.4,
            "active_alerts_count": 2,
            "severe_alerts_count": 1,
            "alerts_by_severity": {
                "low": 1,
                "medium": 2,
                "high": 1,
                "critical": 1
            },
            "mismatch_rate": 12.4
        }

    @staticmethod
    def get_users():
        now = datetime.datetime.utcnow()
        return [
            {
                "id": "USR_9921",
                "email": "usr_9921@cybershield.ai",
                "role": "operator",
                "is_active": True,
                "created_at": (now - datetime.timedelta(days=5)).isoformat()
            },
            {
                "id": "USR_4082",
                "email": "usr_4082@cybershield.ai",
                "role": "analyst",
                "is_active": True,
                "created_at": (now - datetime.timedelta(days=4)).isoformat()
            },
            {
                "id": "USR_3110",
                "email": "usr_3110@cybershield.ai",
                "role": "operator",
                "is_active": True,
                "created_at": (now - datetime.timedelta(days=3)).isoformat()
            }
        ]

    @staticmethod
    def get_risk_assessments():
        now = datetime.datetime.utcnow()
        return [
            {
                "id": 1,
                "timestamp": (now - datetime.timedelta(minutes=5)).isoformat(),
                "user_id": "USR_4082",
                "amount": 12400.00,
                "merchant": "Luxury Watches Ltd",
                "category": "financial",
                "location": "London, UK",
                "ip_address": "192.168.1.4",
                "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X)",
                "risk_score": 84.2,
                "classification": "HIGH_RISK",
                "mismatch_detected": True,
                "details": "Threat indicators triggered: Outsize Financial Outlay, Impossible Travel Displacement.",
                "triggered_rules_json": '[{"rule_id": "R101", "name": "Outsize Financial Outlay", "weight": 30.0, "description": "Transaction value of $12,400.00 exceeds standard limits."}, {"rule_id": "R102", "name": "Impossible Travel Displacement", "weight": 45.0, "description": "Discrepancy: Account authenticated in New York, USA but transacting in London, UK within a 1-hour window."}]'
            },
            {
                "id": 2,
                "timestamp": (now - datetime.timedelta(minutes=40)).isoformat(),
                "user_id": "USR_9921",
                "amount": 150.00,
                "merchant": "Amazon Superstore",
                "category": "retail",
                "location": "Frankfurt, Germany",
                "ip_address": "198.51.100.42",
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
                "risk_score": 15.0,
                "classification": "SAFE",
                "mismatch_detected": False,
                "details": "All safety indicators conform to standard baseline patterns.",
                "triggered_rules_json": "[]"
            }
        ]


# --- API GATEWAY CLIENT ---
class CyberShieldAPIClient:
    def __init__(self, base_url="http://localhost:3000"):
        # Port 3000 handles internal routing proxy. FastAPI handles requests on /api routes.
        # Fallback is to use exact direct FastAPI port or env
        self.base_url = base_url.rstrip("/")
        self.last_api_status = {}

    def test_connection(self):
        try:
            # Attempt to reach backend root health status
            response = requests.get(f"{self.base_url}/", timeout=1.5)
            if response.status_code == 200:
                self.last_api_status["health"] = True
                return True
        except Exception as e:
            # Try alternate port 8000 (often local FastAPI backend default)
            try:
                alt_response = requests.get("http://localhost:8000/", timeout=1.0)
                if alt_response.status_code == 200:
                    self.base_url = "http://localhost:8000"
                    self.last_api_status["health"] = True
                    return True
            except Exception:
                pass
        self.last_api_status["health"] = False
        return False

    def get_logs(self):
        try:
            response = requests.get(f"{self.base_url}/api/logs", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["logs"] = "success"
                return response.json()
            else:
                self.last_api_status["logs"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["logs"] = f"error_{str(e)}"
        return CyberMockData.get_logs()

    def get_transactions(self):
        try:
            response = requests.get(f"{self.base_url}/api/transactions", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["transactions"] = "success"
                return response.json()
            else:
                self.last_api_status["transactions"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["transactions"] = f"error_{str(e)}"
        return CyberMockData.get_transactions()

    def get_alerts(self):
        try:
            response = requests.get(f"{self.base_url}/api/alerts", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["alerts"] = "success"
                return response.json()
            else:
                self.last_api_status["alerts"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["alerts"] = f"error_{str(e)}"
        return CyberMockData.get_alerts()

    def get_summary(self):
        try:
            response = requests.get(f"{self.base_url}/api/dashboard/summary", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["summary"] = "success"
                return response.json()
            else:
                self.last_api_status["summary"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["summary"] = f"error_{str(e)}"
        return CyberMockData.get_summary()

    def get_users(self):
        try:
            response = requests.get(f"{self.base_url}/api/users", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["users"] = "success"
                return response.json()
            else:
                self.last_api_status["users"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["users"] = f"error_{str(e)}"
        return CyberMockData.get_users()

    def create_user(self, user_id, email, role="operator"):
        try:
            payload = {
                "id": user_id,
                "email": email,
                "role": role,
                "is_active": True
            }
            response = requests.post(f"{self.base_url}/api/users", json=payload, timeout=2.0)
            if response.status_code in [200, 201]:
                return response.json()
        except Exception:
            pass
        return None

    def get_risk_assessments(self):
        try:
            response = requests.get(f"{self.base_url}/api/risk/assessments", timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["risk_assessments"] = "success"
                return response.json()
            else:
                self.last_api_status["risk_assessments"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["risk_assessments"] = f"error_{str(e)}"
        return CyberMockData.get_risk_assessments()

    def evaluate_risk(self, user_id, amount, merchant, category, location, ip_address, user_agent,
                      new_device=None, vpn_used=None, multiple_failed_logins=None, password_reset_recent=None,
                      impossible_travel=None, large_transaction=None, different_country=None):
        try:
            payload = {
                "user_id": user_id,
                "amount": float(amount),
                "merchant": merchant,
                "category": category,
                "location": location,
                "ip_address": ip_address,
                "user_agent": user_agent or "Streamlit Live Monitor Simulator",
                "new_device": new_device,
                "vpn_used": vpn_used,
                "multiple_failed_logins": multiple_failed_logins,
                "password_reset_recent": password_reset_recent,
                "impossible_travel": impossible_travel,
                "large_transaction": large_transaction,
                "different_country": different_country
            }
            response = requests.post(f"{self.base_url}/api/risk/evaluate", json=payload, timeout=2.0)
            if response.status_code in [200, 201]:
                self.last_api_status["evaluate_risk"] = "success"
                return response.json()
            else:
                self.last_api_status["evaluate_risk"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["evaluate_risk"] = f"error_{str(e)}"
        
        # Fallback rules evaluation simulation matching services.py exactly
        risk_score = 0.0
        rules = []
        reasons = []
        
        has_new_device = bool(new_device)
        has_vpn = bool(vpn_used)
        has_failed_logins = bool(multiple_failed_logins)
        has_password_reset = bool(password_reset_recent)
        has_impossible_travel = bool(impossible_travel)
        has_large_tx = bool(large_transaction)
        has_different_country = bool(different_country)
        
        # Auto-detect defaults in fallback mode if inputs are None
        if new_device is None:
            has_new_device = False
        if vpn_used is None:
            has_vpn = "vpn" in (user_agent or "").lower() or "proxy" in (user_agent or "").lower()
        if multiple_failed_logins is None:
            has_failed_logins = False
        if password_reset_recent is None:
            has_password_reset = False
        if impossible_travel is None:
            has_impossible_travel = (location.lower() != "new york, usa" and location.lower() != "frankfurt, germany")
        if large_transaction is None:
            has_large_tx = (amount >= 5000.0)
        if different_country is None:
            has_different_country = (location.lower() != "new york, usa")
            
        if has_new_device:
            risk_score += 15.0
            rules.append({
                "rule_id": "R201",
                "name": "New Device Detected",
                "weight": 15.0,
                "description": "User is accessing account from an unverified browser footprint or brand-new hardware device."
            })
            reasons.append("New/unrecognized device detected in telemetry signatures.")
            
        if has_vpn:
            risk_score += 15.0
            rules.append({
                "rule_id": "R202",
                "name": "VPN or Proxy Connection",
                "weight": 15.0,
                "description": "Connection originated from a commercial VPN provider or anonymous proxy gateway."
            })
            reasons.append("Anonymizing VPN or proxy connection detected.")
            
        if has_failed_logins:
            risk_score += 20.0
            rules.append({
                "rule_id": "R203",
                "name": "Multiple Failed Logins",
                "weight": 20.0,
                "description": "The user account recently experienced a burst of unauthorized or failed access sessions."
            })
            reasons.append("Multiple failed login attempts detected on this profile recently.")
            
        if has_password_reset:
            risk_score += 15.0
            rules.append({
                "rule_id": "R204",
                "name": "Recent Password Reset",
                "weight": 15.0,
                "description": "Account credentials or password was changed within the immediate evaluation window."
            })
            reasons.append("Immediate credential modification or password reset detected.")
            
        if has_impossible_travel:
            risk_score += 25.0
            rules.append({
                "rule_id": "R205",
                "name": "Impossible Travel Discrepancy",
                "weight": 25.0,
                "description": "Physical travel speed required to bridge authentication locations is physically impossible."
            })
            reasons.append("Impossible travel displacement flagged between authentication node and checkout terminal.")
            
        if has_large_tx:
            risk_score += 15.0
            rules.append({
                "rule_id": "R206",
                "name": "Outsize Financial Outlay",
                "weight": 15.0,
                "description": f"The outlay of ${amount:,.2f} exceeds standard historical median parameters for this profile."
            })
            reasons.append("Outsize financial outlay exceeding median transaction bounds.")
            
        if has_different_country:
            risk_score += 10.0
            rules.append({
                "rule_id": "R207",
                "name": "Different Country Transaction",
                "weight": 10.0,
                "description": "The terminal location is registered in a country distinct from the primary user subnet profile."
            })
            reasons.append("Transaction execution registered from a different country country code.")
            
        risk_score = min(max(risk_score, 0.0), 100.0)
        classification = "SAFE"
        if risk_score >= 75.0:
            classification = "HIGH_RISK"
        elif risk_score >= 40.0:
            classification = "SUSPICIOUS"
            
        details = ", ".join(reasons) if reasons else "All safety indicators conform to standard baseline patterns."
        confidence = 85.0
        if not reasons:
            confidence += 10.0
        if user_agent:
            confidence += 5.0
        confidence = min(max(confidence, 50.0), 99.0)
            
        return {
            "risk_score": risk_score,
            "classification": classification,
            "triggered_rules": rules,
            "mismatch_detected": has_impossible_travel,
            "details": details,
            "risk_level": classification,
            "reasons": reasons,
            "confidence": confidence
        }

    def resolve_alert(self, alert_id, is_false_positive=False):
        try:
            url = f"{self.base_url}/api/alerts/{alert_id}/resolve?status=RESOLVED&is_false_positive={str(is_false_positive).lower()}"
            response = requests.put(url, timeout=2.0)
            if response.status_code == 200:
                self.last_api_status["resolve_alert"] = "success"
                return True
            else:
                self.last_api_status["resolve_alert"] = f"failed_status_{response.status_code}"
        except Exception as e:
            self.last_api_status["resolve_alert"] = f"error_{str(e)}"
        return False
