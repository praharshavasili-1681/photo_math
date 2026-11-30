from flask import Blueprint, jsonify, request, session
from services.auth_service import auth_enabled, sign_in, sign_up

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/signup")
def signup():
    data = request.get_json(silent=True) or {}
    email, password = data.get("email", "").strip(), data.get("password", "")
    if not email or len(password) < 8:
        return jsonify({"error": "Enter a valid email and a password with at least 8 characters."}), 400
    try:
        result = sign_up(email, password)
        user = result.user
        if not user:
            return jsonify({"message": "Check your email to confirm your account."}), 201
        if result.session:
            session["access_token"] = result.session.access_token
            session["user_id"] = user.id
            session["email"] = user.email
        return jsonify({"message": "Account created. Check your email if confirmation is enabled.", "user": {"id": user.id, "email": user.email}}), 201
    except Exception as exc:
        return jsonify({"error": str(exc) if auth_enabled() else "Supabase is not configured."}), 400

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    try:
        result = sign_in(data.get("email", "").strip(), data.get("password", ""))
        session["access_token"] = result.session.access_token
        session["user_id"] = result.user.id
        session["email"] = result.user.email
        return jsonify({"message": "Signed in.", "user": {"id": result.user.id, "email": result.user.email}})
    except Exception:
        return jsonify({"error": "Unable to sign in. Check your credentials and Supabase configuration."}), 401

@auth_bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"message": "Signed out."})

@auth_bp.get("/me")
def me():
    if not session.get("user_id"):
        return jsonify({"user": None})
    return jsonify({"user": {"id": session["user_id"], "email": session.get("email")}})
