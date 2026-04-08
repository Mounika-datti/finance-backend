from flask import Blueprint, request, jsonify
from services.record_service import RecordService
from middleware.auth import admin_required, viewer_or_above_required
from flask_jwt_extended import get_jwt_identity

records_bp = Blueprint('records', __name__)

@records_bp.route('', methods=['POST'])
@admin_required
def create_record():
    data = request.get_json()
    user_id = get_jwt_identity()
    result, status = RecordService.create_record(data, user_id)
    return jsonify(result), status

@records_bp.route('', methods=['GET'])
@viewer_or_above_required
def get_records():
    filters = {
        'type': request.args.get('type'),
        'category': request.args.get('category'),
        'start_date': request.args.get('startDate'),
        'end_date': request.args.get('endDate')
    }
    filters = {k: v for k, v in filters.items() if v is not None}
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    result, status = RecordService.get_records(filters, page, per_page)
    return jsonify(result), status

@records_bp.route('/<int:record_id>', methods=['PUT'])
@admin_required
def update_record(record_id):
    data = request.get_json()
    user_id = get_jwt_identity()
    result, status = RecordService.update_record(record_id, data, user_id)
    return jsonify(result), status

@records_bp.route('/<int:record_id>', methods=['DELETE'])
@admin_required
def delete_record(record_id):
    result, status = RecordService.delete_record(record_id)
    return jsonify(result), status