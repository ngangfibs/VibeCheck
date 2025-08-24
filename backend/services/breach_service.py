import os
import requests
from datetime import datetime


class BreachService:
    def __init__(self, db_manager, logger):
        self.db = db_manager
        self.logger = logger
        self.hibp_key = os.getenv("HIBP_API_KEY")
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "ClarityCheck/1.0 (github.com/example)",
        })
        if self.hibp_key:
            self.session.headers.update({"hibp-api-key": self.hibp_key})

    def _call_hibp(self, query: str):
        if not self.hibp_key:
            return None
        try:
            url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{query}"
            resp = self.session.get(url, timeout=8)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code == 404:
                return []  # No breach
            self.logger.warning("HIBP non-200: %s %s", resp.status_code, resp.text)
            return None
        except Exception as e:
            self.logger.warning("HIBP call failed: %s", e)
            return None

    def check_breach(self, query: str, query_type: str):
        # First try HIBP if available
        hibp = self._call_hibp(query)
        breaches = []
        if hibp is not None:
            for item in hibp:
                breaches.append({
                    "source": item.get("Name"),
                    "year": item.get("BreachDate", "").split("-")[0] if item.get("BreachDate") else None,
                    "leaked_fields": item.get("DataClasses", []),
                })
        else:
            # Fallback: simple local match demo using our breaches table
            # We simulate that some queries appear in sample sources
            for b in self.db.get_breaches():
                # naive demo heuristic: if any token of query is in source name, count as hit
                token = query.split("@")[0].lower()
                if token and token in b["source"].lower():
                    breaches.append(b)

        status = "compromised" if breaches else "safe"

        # Record query in DB for stats
        try:
            self.db.record_query(
                user_input=query,
                result_status=status,
                match_count=len(breaches),
                timestamp=datetime.utcnow(),
            )
        except Exception as e:
            self.logger.warning("Failed to record query: %s", e)

        return {"status": status, "breaches": breaches}
