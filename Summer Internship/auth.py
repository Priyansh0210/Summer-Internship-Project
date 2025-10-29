import jwt
from flask import request
from functools import wraps
import datetime

SECRET_KEY = 'your_secret_key'

def generate_token(email, role, user_id):
    payload = {
        'email': email,
        'role': role,
        'id': user_id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def verify_token(token):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# ✅ Admin-only decorator
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('jwt')
        data = verify_token(token)
        if not data or data['role'] != 'admin':
            return "Unauthorized – Admins only", 403
        return f(*args, **kwargs)
    return decorated
