from . import db
from datetime import datetime
from enum import Enum

class Role(Enum):
    VIEWER = 'VIEWER'
    ANALYST = 'ANALYST'
    ADMIN = 'ADMIN'

class Status(Enum):
    ACTIVE = 'ACTIVE'
    INACTIVE = 'INACTIVE'

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(Role), default=Role.VIEWER, nullable=False)
    status = db.Column(db.Enum(Status), default=Status.ACTIVE, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<User {self.email}>'