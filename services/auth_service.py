import os
from functools import lru_cache

def get_supabase_auth_client():
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")
    if not url or not key:
        return None
    from supabase import create_client
    return create_client(url, key)

def auth_enabled():
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_ANON_KEY"))

def sign_up(email, password):
    client = get_supabase_auth_client()
    if client is None:
        raise RuntimeError("Supabase authentication is not configured yet.")
    return client.auth.sign_up({"email": email, "password": password})

def sign_in(email, password):
    client = get_supabase_auth_client()
    if client is None:
        raise RuntimeError("Supabase authentication is not configured yet.")
    return client.auth.sign_in_with_password({"email": email, "password": password})

def get_user_from_token(access_token):
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")
    if not url or not key or not access_token:
        return None
    from supabase import create_client
    client = create_client(url, key)
    response = client.auth.get_user(access_token)
    return response.user
