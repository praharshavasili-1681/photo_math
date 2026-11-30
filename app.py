import os
from flask import Flask, jsonify, render_template, request, session
from dotenv import load_dotenv

from routes.auth import auth_bp
from routes.solver import solver_bp
from routes.history import history_bp

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY", "change-this-development-secret"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("FLASK_ENV") == "production",
    )

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(solver_bp, url_prefix="/api")
    app.register_blueprint(history_bp, url_prefix="/api/history")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "MathSolve AI"})

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify({"error": "File too large. Maximum upload size is 5 MB."}), 413

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "API endpoint not found."}), 404
        return render_template("index.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return jsonify({"error": "Something went wrong on the server."}), 500

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=os.getenv("FLASK_DEBUG") == "1")
