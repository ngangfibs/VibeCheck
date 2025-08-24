import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from controllers.search_controller import SearchController
from db.database_manager import DatabaseManager
from utils.logger import get_logger


def create_app():
    app = Flask(__name__)
    CORS(app)

    # Rate limiting: 10 requests/min per IP
    limiter = Limiter(get_remote_address, app=app, default_limits=["10 per minute"])  # noqa: F841

    # Setup DB and logger
    db_url = os.getenv("DATABASE_URL", "sqlite:///data.db")
    db_path = db_url.replace("sqlite:///", "")
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)

    db_manager = DatabaseManager(db_url)
    db_manager.init_db()
    db_manager.seed_sample_data()

    logger = get_logger()

    search_controller = SearchController(db_manager=db_manager, logger=logger)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"})

    @app.post("/api/search")
    def search():
        payload = request.get_json(silent=True) or {}
        query = (payload.get("query") or "").strip()
        return jsonify(search_controller.handle_search(query))

    @app.get("/api/breaches")
    def breaches():
        data = db_manager.get_breaches()
        return jsonify({"breaches": data})

    @app.get("/api/stats")
    def stats():
        data = db_manager.get_stats()
        return jsonify(data)

    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
