from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from models.user import User, Role

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            current_user_id = int(get_jwt_identity())
            user = User.query.get(current_user_id)
            if not user or user.status.name != 'ACTIVE':
                return jsonify({'message': 'User not found or inactive'}), 401
            if user.role.name not in [r.name for r in roles]:
                return jsonify({'message': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    return role_required(Role.ADMIN)(f)

def analyst_or_admin_required(f):
    return role_required(Role.ANALYST, Role.ADMIN)(f)

def viewer_or_above_required(f):
    return role_required(Role.VIEWER, Role.ANALYST, Role.ADMIN)(f)