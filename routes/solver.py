from flask import Blueprint, jsonify, request, session
from services.math_engine import solve_problem, MathInputError
from services.supabase_service import save_solution

solver_bp = Blueprint("solver", __name__)

@solver_bp.post("/solve")
def solve():
    data = request.get_json(silent=True) or {}
    expression = data.get("expression", "")
    operation = data.get("operation", "solve")
    try:
        result = solve_problem(expression, operation)
        saved = False
        if session.get("user_id"):
            try:
                saved = save_solution(session["user_id"], result)
            except Exception:
                # Solving should still work if optional history storage is unavailable.
                saved = False
        result["saved"] = saved
        return jsonify(result)
    except MathInputError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        return jsonify({"error": "Unable to solve this problem. Please check the input and try again."}), 400
