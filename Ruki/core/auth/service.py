import os
import re
import datetime
import jwt
from functools import wraps
from flask import request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from core.db.models import UserDAO, StudentProfileDAO

JWT_SECRET = os.environ.get("JWT_SECRET_KEY", os.environ.get("SECRET_KEY", "rukie-production-secure-key-2026"))
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_DAYS = 14

def is_valid_email(email):
    if not email or not isinstance(email, str):
        return False
    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(email_regex, email.strip()))

def create_token(user_id, email, role="student"):
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=JWT_EXPIRATION_DAYS),
        "iat": datetime.datetime.now(datetime.timezone.utc)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def register_user(email, password, full_name, role="student"):
    email = email.strip().lower() if email else ""
    full_name = full_name.strip() if full_name else ""
    password = password.strip() if password else ""

    if not is_valid_email(email):
        return False, "Invalid email address format.", None

    if len(password) < 6:
        return False, "Password must be at least 6 characters long.", None

    if not full_name:
        return False, "Full name is required.", None

    if role not in ["student", "professor", "mentor", "admin"]:
        role = "student"

    existing = UserDAO.get_by_email(email)
    if existing:
        return False, "An account with this email already exists.", None

    password_hash = generate_password_hash(password)
    user = UserDAO.create(email=email, password_hash=password_hash, full_name=full_name, role=role)

    # Initialize corresponding student profile if role is student
    if role == "student":
        StudentProfileDAO.create(user_id=user["id"])

    token = create_token(user["id"], user["email"], user["role"])
    profile = StudentProfileDAO.get_by_user_id(user["id"]) if role == "student" else None

    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return True, "User registered successfully", {
        "token": token,
        "user": safe_user,
        "profile": profile
    }

def login_user(email, password):
    email = email.strip().lower() if email else ""
    password = password.strip() if password else ""

    if not email or not password:
        return False, "Email and password are required.", None

    user = UserDAO.get_by_email(email)
    if not user:
        return False, "Invalid email or password.", None

    if not check_password_hash(user["password_hash"], password):
        return False, "Invalid email or password.", None

    UserDAO.update_last_login(user["id"])
    token = create_token(user["id"], user["email"], user["role"])
    profile = StudentProfileDAO.get_by_user_id(user["id"]) if user["role"] == "student" else None

    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return True, "Login successful", {
        "token": token,
        "user": safe_user,
        "profile": profile
    }

def get_optional_auth():
    """Extract authenticated user and profile from header if present, else None."""
    auth_header = request.headers.get("Authorization", "")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None, None

    token = auth_header.split(" ", 1)[1].strip()
    payload = verify_token(token)
    if not payload:
        return None, None

    user = UserDAO.get_by_id(payload.get("user_id"))
    if not user:
        return None, None

    profile = StudentProfileDAO.get_by_user_id(user["id"]) if user["role"] == "student" else None
    return user, profile

def require_auth(allowed_roles=None):
    """Decorator ensuring valid JWT token and optional role check."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header or not auth_header.startswith("Bearer "):
                return jsonify({"status": "error", "message": "Authorization header missing or invalid format (Bearer token expected)."}), 401

            token = auth_header.split(" ", 1)[1].strip()
            payload = verify_token(token)
            if not payload:
                return jsonify({"status": "error", "message": "Token expired or invalid."}), 401

            user = UserDAO.get_by_id(payload.get("user_id"))
            if not user or not user.get("is_active"):
                return jsonify({"status": "error", "message": "User account not found or deactivated."}), 403

            if allowed_roles and user.get("role") not in allowed_roles:
                return jsonify({"status": "error", "message": "Forbidden: Insufficient privileges."}), 403

            request.current_user = user
            request.current_profile = StudentProfileDAO.get_by_user_id(user["id"]) if user["role"] == "student" else None

            return f(*args, **kwargs)
        return wrapper
    return decorator

