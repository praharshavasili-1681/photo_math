"""Optional Supabase integration. The service-role key must remain server-side."""
import os
from functools import lru_cache

def supabase_enabled():
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_SERVICE_ROLE_KEY"))

@lru_cache(maxsize=1)
def get_supabase():
    if not supabase_enabled():
        return None
    from supabase import create_client
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])

def save_solution(user_id, result):
    client = get_supabase()
    if client is None:
        return False
    client.table("math_history").insert({
        "user_id": user_id,
        "question": result["question"],
        "operation": result["operation"],
        "answer": result["answer"],
        "steps": result["steps"],
    }).execute()
    return True

def fetch_history(user_id, limit=30):
    client = get_supabase()
    if client is None:
        return None
    response = (
        client.table("math_history")
        .select("id, question, operation, answer, steps, created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(limit)
        .execute()
    )
    return response.data
