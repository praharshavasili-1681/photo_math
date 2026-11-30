from flask import Blueprint, jsonify, session
from services.supabase_service import fetch_history

history_bp = Blueprint("history", __name__)

@history_bp.get("/")
def history():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Please sign in to view your saved history."}), 401
    try:
        rows = fetch_history(user_id)
        if rows is None:
            return jsonify({"error": "Supabase history is not configured."}), 503
        return jsonify({"history": rows})
    except Exception:
        return jsonify({"error": "Unable to load history right now."}), 503
