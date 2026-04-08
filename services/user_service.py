from models import db
from models.user import User, Role, Status
from utils.auth import hash_password, check_password
from flask_jwt_extended import create_access_token
from schemas import UserRegisterSchema, UserLoginSchema, UserUpdateSchema
from marshmallow import ValidationError

class UserService:
    @staticmethod
    def register(data):
        schema = UserRegisterSchema()
        try:
            validated_data = schema.load(data)
        except ValidationError as err:
            return {'error': err.messages}, 400

        if User.query.filter_by(email=validated_data['email']).first():
            return {'message': 'Email already exists'}, 400

        user = User(
            name=validated_data['name'],
            email=validated_data['email'],
            password=hash_password(validated_data['password']),
            role=Role(validated_data['role'])
        )
        db.session.add(user)
        db.session.commit()
        return {'message': 'User registered successfully'}, 201

    @staticmethod
    def login(data):
        schema = UserLoginSchema()
        try:
            validated_data = schema.load(data)
        except ValidationError as err:
            return {'error': err.messages}, 400

        user = User.query.filter_by(email=validated_data['email']).first()
        if not user or not check_password(validated_data['password'], user.password):
            return {'message': 'Invalid credentials'}, 401

        if user.status != Status.ACTIVE:
            return {'message': 'Account is inactive'}, 401

        access_token = create_access_token(identity=str(user.id))
        return {
            'access_token': access_token,
            'role': user.role.value,
            'status': user.status.value,
            'user_id': user.id
        }, 200

    @staticmethod
    def get_all_users():
        users = User.query.all()
        return [{'id': u.id, 'name': u.name, 'email': u.email, 'role': u.role.value, 'status': u.status.value, 'created_at': u.created_at.isoformat()} for u in users], 200

    @staticmethod
    def update_user(user_id, data):
        schema = UserUpdateSchema()
        try:
            validated_data = schema.load(data)
        except ValidationError as err:
            return {'error': err.messages}, 400

        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        if 'role' in validated_data:
            user.role = Role(validated_data['role'])
        if 'status' in validated_data:
            user.status = Status(validated_data['status'])

        db.session.commit()
        return {'message': 'User updated successfully'}, 200

    @staticmethod
    def deactivate_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404

        user.status = Status.INACTIVE
        db.session.commit()
        return {'message': 'User deactivated successfully'}, 200