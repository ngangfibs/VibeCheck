class ResultFormatter:
    def format(self, result: dict) -> dict:
        status = result.get("status", "safe")
        breaches = result.get("breaches", [])
        formatted = []
        for b in breaches:
            formatted.append({
                "platform": b.get("source"),
                "year": b.get("year"),
                "leaked": b.get("leaked_fields", []),
            })
        return {
            "status": status,
            "count": len(formatted),
            "breaches": formatted,
        }
