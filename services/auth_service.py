"""Authentication business logic."""
from werkzeug.security import generate_password_hash, check_password_hash
from models import user as user_model


def authenticate(username, password):
    user = user_model.get_user_by_username(username)
    if user and check_password_hash(user['password_hash'], password):
        return user
    return None


def register_user(username, email, password):
    hashed = generate_password_hash(password)
    try:
        user_model.create_user(username, email, hashed)
        return True, None
    except Exception:
        return False, "Username or Email already registered."
