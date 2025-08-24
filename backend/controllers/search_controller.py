import re
from services.breach_service import BreachService
from utils.result_formatter import ResultFormatter


class SearchController:
    def __init__(self, db_manager, logger):
        self.breach_service = BreachService(db_manager=db_manager, logger=logger)
        self.formatter = ResultFormatter()
        self.logger = logger

    def _detect_query_type(self, query: str) -> str:
        email_regex = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        phone_regex = r"^[+]?\d[\d\s().-]{6,}$"
        if re.match(email_regex, query):
            return "email"
        if re.match(phone_regex, query):
            return "phone"
        return "username"

    def handle_search(self, query: str):
        if not query:
            return {"status": "error", "message": "Query is required"}
        if len(query) > 256:
            return {"status": "error", "message": "Query too long"}

        qtype = self._detect_query_type(query)

        try:
            results = self.breach_service.check_breach(query=query, query_type=qtype)
            formatted = self.formatter.format(results)
            return formatted
        except Exception as e:
            self.logger.exception("Search handling failed: %s", e)
            return {"status": "error", "message": "An error occurred"}
