from marshmallow import Schema, fields, validate, ValidationError
from models.user import Role, Status
from models.financial_record import RecordType
from datetime import datetime

class UserRegisterSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6))
    role = fields.Str(validate=validate.OneOf([r.value for r in Role]), load_default=Role.VIEWER.value)

class UserLoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)

class UserUpdateSchema(Schema):
    role = fields.Str(validate=validate.OneOf([r.value for r in Role]))
    status = fields.Str(validate=validate.OneOf([s.value for s in Status]))

class FinancialRecordSchema(Schema):
    amount = fields.Float(required=True, validate=validate.Range(min=0.01))
    type = fields.Str(required=True, validate=validate.OneOf([t.value for t in RecordType]))
    category = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    date = fields.Date(required=True)
    notes = fields.Str(allow_none=True)