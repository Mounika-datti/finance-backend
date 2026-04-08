from models import db
from models.financial_record import FinancialRecord, RecordType
from models.user import User
from schemas import FinancialRecordSchema
from marshmallow import ValidationError
from flask import request
from sqlalchemy import and_, func
from datetime import datetime

class RecordService:
    @staticmethod
    def create_record(data, user_id):
        schema = FinancialRecordSchema()
        try:
            validated_data = schema.load(data)
        except ValidationError as err:
            return {'error': err.messages}, 400

        record = FinancialRecord(
            amount=validated_data['amount'],
            type=RecordType(validated_data['type']),
            category=validated_data['category'],
            date=validated_data['date'],
            notes=validated_data.get('notes'),
            created_by=user_id
        )
        db.session.add(record)
        db.session.commit()
        return {'message': 'Record created successfully', 'id': record.id}, 201

    @staticmethod
    def get_records(filters=None, page=1, per_page=10):
        query = FinancialRecord.query.filter_by(is_deleted=False)

        if filters:
            if 'type' in filters:
                query = query.filter(FinancialRecord.type == RecordType(filters['type']))
            if 'category' in filters:
                query = query.filter(FinancialRecord.category == filters['category'])
            if 'start_date' in filters:
                query = query.filter(FinancialRecord.date >= datetime.fromisoformat(filters['start_date']))
            if 'end_date' in filters:
                query = query.filter(FinancialRecord.date <= datetime.fromisoformat(filters['end_date']))

        records = query.paginate(page=page, per_page=per_page, error_out=False)
        result = []
        for r in records.items:
            result.append({
                'id': r.id,
                'amount': r.amount,
                'type': r.type.value,
                'category': r.category,
                'date': r.date.isoformat(),
                'notes': r.notes,
                'created_by': r.created_by,
                'created_at': r.created_at.isoformat()
            })
        return {'records': result, 'total': records.total, 'pages': records.pages, 'page': page}, 200

    @staticmethod
    def update_record(record_id, data, user_id):
        schema = FinancialRecordSchema()
        try:
            validated_data = schema.load(data)
        except ValidationError as err:
            return {'error': err.messages}, 400

        record = FinancialRecord.query.filter_by(id=record_id, is_deleted=False).first()
        if not record:
            return {'message': 'Record not found'}, 404

        record.amount = validated_data['amount']
        record.type = RecordType(validated_data['type'])
        record.category = validated_data['category']
        record.date = validated_data['date']
        record.notes = validated_data.get('notes')

        db.session.commit()
        return {'message': 'Record updated successfully'}, 200

    @staticmethod
    def delete_record(record_id):
        record = FinancialRecord.query.filter_by(id=record_id, is_deleted=False).first()
        if not record:
            return {'message': 'Record not found'}, 404

        record.is_deleted = True
        db.session.commit()
        return {'message': 'Record deleted successfully'}, 200