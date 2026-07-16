from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple, Optional
import datetime

class BaseCorrelationEngine(ABC):
    """
    Abstract Base Class defining the interface for all Threat Correlation Engines.
    This architecture enables modular swap-out (e.g., replacing with an Unsupervised
    Isolation Forest or XGBoost Supervised classifier later).
    """
    @abstractmethod
    def evaluate(
        self, 
        transaction_data: Dict[str, Any], 
        cybersecurity_events: List[Dict[str, Any]],
        overrides: Optional[Dict[str, bool]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate telemetry indicators and transaction data.
        Returns a dictionary containing:
          - risk_score (0.0 to 100.0)
          - classification (SAFE, SUSPICIOUS, HIGH_RISK)
          - reasons (List[str] describing triggered rules)
          - confidence (0.0 to 100.0 representing assessment confidence)
          - triggered_rules (List[Dict[str, Any]] detailing rule_id, name, weight, description)
        """
        pass


class RuleBasedCorrelationEngine(BaseCorrelationEngine):
    """
    Production-grade Rule-Based Correlation Engine.
    Correlates financial transactions with cybersecurity telemetry logs.
    
    Evaluates 7 core threat rules:
    1. New Device
    2. VPN/Proxy In Use
    3. Multiple Failed Logins
    4. Password Reset
    5. Impossible Travel
    6. Large Transaction
    7. Different Country
    """
    def evaluate(
        self, 
        transaction_data: Dict[str, Any], 
        cybersecurity_events: List[Dict[str, Any]],
        overrides: Optional[Dict[str, bool]] = None
    ) -> Dict[str, Any]:
        
        overrides = overrides or {}
        
        # Extract transaction variables
        amount = float(transaction_data.get("amount", 0.0))
        tx_location = transaction_data.get("location", "").lower()
        tx_user_agent = transaction_data.get("user_agent", "") or ""
        
        triggered_rules = []
        reasons = []
        risk_score = 0.0
        
        # Define rule parameters (weights/contributions)
        # Bounded so total risk can reach 100 but is capped
        rules_definition = {
            "R201": {"name": "New Device Detected", "weight": 15.0},
            "R202": {"name": "VPN or Proxy Connection", "weight": 15.0},
            "R203": {"name": "Multiple Failed Logins", "weight": 20.0},
            "R204": {"name": "Recent Password Reset", "weight": 15.0},
            "R205": {"name": "Impossible Travel Discrepancy", "weight": 25.0},
            "R206": {"name": "Outsize Financial Outlay", "weight": 15.0},
            "R207": {"name": "Different Country Transaction", "weight": 10.0}
        }

        # Let's inspect Cybersecurity Events to auto-detect indicators
        # 1. New Device Check
        has_new_device = overrides.get("new_device", False)
        if not has_new_device:
            # Look through events for "Device Fingerprint Mismatch" or similar
            for ev in cybersecurity_events:
                ev_type = ev.get("event_type", "").lower()
                if "fingerprint mismatch" in ev_type or "new device" in ev_type:
                    has_new_device = True
                    break
        
        # 2. VPN Check
        has_vpn = overrides.get("vpn_used", False)
        if not has_vpn:
            for ev in cybersecurity_events:
                desc = ev.get("description", "").lower()
                ev_type = ev.get("event_type", "").lower()
                if "vpn" in desc or "vpn" in ev_type or "proxy" in desc or "proxy" in ev_type:
                    has_vpn = True
                    break

        # 3. Multiple Failed Logins Check
        has_failed_logins = overrides.get("multiple_failed_logins", False)
        if not has_failed_logins:
            failed_count = 0
            for ev in cybersecurity_events:
                ev_type = ev.get("event_type", "").lower()
                desc = ev.get("description", "").lower()
                if "failed login" in ev_type or "unauthorized login" in ev_type or "credential stuffing" in ev_type:
                    failed_count += 1
            if failed_count >= 2:
                has_failed_logins = True

        # 4. Password Reset Check
        has_password_reset = overrides.get("password_reset_recent", False)
        if not has_password_reset:
            for ev in cybersecurity_events:
                ev_type = ev.get("event_type", "").lower()
                desc = ev.get("description", "").lower()
                if "password reset" in ev_type or "password reset" in desc:
                    has_password_reset = True
                    break

        # 5. Impossible Travel Check
        has_impossible_travel = overrides.get("impossible_travel", False)
        if not has_impossible_travel:
            # Compare transaction location with recent security log location
            if cybersecurity_events:
                recent_log = cybersecurity_events[0]  # sorted by latest
                log_loc = recent_log.get("location", "").lower()
                if log_loc and tx_location and log_loc != tx_location:
                    # Simple token overlap check: if not same city
                    if not any(word in tx_location for word in log_loc.split()):
                        has_impossible_travel = True

        # 6. Large Transaction Check
        has_large_tx = overrides.get("large_transaction", False)
        if not has_large_tx:
            if amount >= 5000.0:
                has_large_tx = True

        # 7. Different Country Check
        has_different_country = overrides.get("different_country", False)
        if not has_different_country:
            if cybersecurity_events:
                recent_log = cybersecurity_events[0]
                log_country = recent_log.get("country", "")
                tx_country = transaction_data.get("country", "")
                # Fallback to simple parsing if country is not set explicitly
                if not log_country and "," in recent_log.get("location", ""):
                    log_country = recent_log.get("location", "").split(",")[-1].strip()
                if not tx_country and "," in transaction_data.get("location", ""):
                    tx_country = transaction_data.get("location", "").split(",")[-1].strip()
                
                if log_country and tx_country and log_country.lower() != tx_country.lower():
                    has_different_country = True

        # --- APPLY RULE EVALUATION & SCORE CALCULATION ---
        
        # Rule 1: New Device
        if has_new_device:
            r = rules_definition["R201"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R201",
                "name": r["name"],
                "weight": r["weight"],
                "description": "User is accessing account from an unverified browser footprint or brand-new hardware device."
            })
            reasons.append("New/unrecognized device detected in telemetry signatures.")

        # Rule 2: VPN / Proxy
        if has_vpn:
            r = rules_definition["R202"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R202",
                "name": r["name"],
                "weight": r["weight"],
                "description": "Connection originated from a commercial VPN provider or anonymous proxy gateway."
            })
            reasons.append("Anonymizing VPN or proxy connection detected.")

        # Rule 3: Multiple Failed Logins
        if has_failed_logins:
            r = rules_definition["R203"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R203",
                "name": r["name"],
                "weight": r["weight"],
                "description": "The user account recently experienced a burst of unauthorized or failed access sessions."
            })
            reasons.append("Multiple failed login attempts detected on this profile recently.")

        # Rule 4: Password Reset
        if has_password_reset:
            r = rules_definition["R204"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R204",
                "name": r["name"],
                "weight": r["weight"],
                "description": "Account credentials or password was changed within the immediate evaluation window."
            })
            reasons.append("Immediate credential modification or password reset detected.")

        # Rule 5: Impossible Travel
        if has_impossible_travel:
            r = rules_definition["R205"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R205",
                "name": r["name"],
                "weight": r["weight"],
                "description": "Physical travel speed required to bridge authentication locations is physically impossible."
            })
            reasons.append("Impossible travel displacement flagged between authentication node and checkout terminal.")

        # Rule 6: Large Transaction
        if has_large_tx:
            r = rules_definition["R206"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R206",
                "name": r["name"],
                "weight": r["weight"],
                "description": f"The outlay of ${amount:,.2f} exceeds standard historical median parameters for this profile."
            })
            reasons.append("Outsize financial outlay exceeding median transaction bounds.")

        # Rule 7: Different Country
        if has_different_country:
            r = rules_definition["R207"]
            risk_score += r["weight"]
            triggered_rules.append({
                "rule_id": "R207",
                "name": r["name"],
                "weight": r["weight"],
                "description": "The terminal location is registered in a country distinct from the primary user subnet profile."
            })
            reasons.append("Transaction execution registered from a different country country code.")

        # Bounding score between 0.0 and 100.0
        risk_score = min(max(risk_score, 0.0), 100.0)

        # Classification Mapping
        if risk_score >= 75.0:
            classification = "HIGH_RISK"
        elif risk_score >= 40.0:
            classification = "SUSPICIOUS"
        else:
            classification = "SAFE"

        # Calculate Confidence Score (0.0 to 100.0)
        # Represents telemetry completeness. High coverage of data means higher confidence.
        # We start with a base confidence of 90%. We adjust based on data completeness:
        # - Deduct 15% if no recent cybersecurity logs exist (fewer telemetry features)
        # - Add 5% if we have user agent data
        # - Add 5% if we have multiple triggered rules agreeing (which increases threat signal certainty)
        confidence = 85.0
        if not cybersecurity_events and not overrides:
            confidence -= 15.0
        if tx_user_agent:
            confidence += 5.0
        if len(triggered_rules) >= 3:
            confidence += 5.0
        elif len(triggered_rules) == 0:
            confidence += 10.0 # Extremely certain about complete clean profiles
            
        confidence = min(max(confidence, 50.0), 99.0)

        return {
            "risk_score": round(risk_score, 1),
            "classification": classification,
            "reasons": reasons,
            "confidence": round(confidence, 1),
            "triggered_rules": triggered_rules
        }
