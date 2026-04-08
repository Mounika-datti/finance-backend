from flask import Blueprint, jsonify
from services.dashboard_service import DashboardService
from middleware.auth import analyst_or_admin_required

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/summary', methods=['GET'])
@analyst_or_admin_required
def get_summary():
    result, status = DashboardService.get_summary()
    return jsonify(result), status

@dashboard_bp.route('/category-summary', methods=['GET'])
@analyst_or_admin_required
def get_category_summary():
    result, status = DashboardService.get_category_summary()
    return jsonify(result), status

@dashboard_bp.route('/recent', methods=['GET'])
@analyst_or_admin_required
def get_recent():
    result, status = DashboardService.get_recent()
    return jsonify(result), status

@dashboard_bp.route('/monthly-trends', methods=['GET'])
@analyst_or_admin_required
def get_monthly_trends():
    result, status = DashboardService.get_monthly_trends()
    return jsonify(result), status