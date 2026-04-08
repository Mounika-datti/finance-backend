from flask import Blueprint, request, jsonify
from services.user_service import UserService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    result, status = UserService.register(data)
    return jsonify(result), status

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    result, status = UserService.login(data)
    return jsonify(result), status