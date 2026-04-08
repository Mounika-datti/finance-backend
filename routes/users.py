from flask import Blueprint, request, jsonify
from services.user_service import UserService
from middleware.auth import admin_required

users_bp = Blueprint('users', __name__)

@users_bp.route('', methods=['GET'])
@admin_required
def get_users():
    result, status = UserService.get_all_users()
    return jsonify(result), status

@users_bp.route('/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    data = request.get_json()
    result, status = UserService.update_user(user_id, data)
    return jsonify(result), status

@users_bp.route('/<int:user_id>', methods=['DELETE'])
@admin_required
def deactivate_user(user_id):
    result, status = UserService.deactivate_user(user_id)
    return jsonify(result), status