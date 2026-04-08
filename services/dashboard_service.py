from models import db
from models.financial_record import FinancialRecord, RecordType
from sqlalchemy import func, extract
from datetime import datetime

class DashboardService:
    @staticmethod
    def get_summary():
        income = db.session.query(func.sum(FinancialRecord.amount)).filter(
            FinancialRecord.type == RecordType.INCOME, FinancialRecord.is_deleted == False
        ).scalar() or 0

        expense = db.session.query(func.sum(FinancialRecord.amount)).filter(
            FinancialRecord.type == RecordType.EXPENSE, FinancialRecord.is_deleted == False
        ).scalar() or 0

        net_balance = income - expense

        return {
            'total_income': income,
            'total_expense': expense,
            'net_balance': net_balance
        }, 200

    @staticmethod
    def get_category_summary():
        results = db.session.query(
            FinancialRecord.category,
            FinancialRecord.type,
            func.sum(FinancialRecord.amount)
        ).filter(FinancialRecord.is_deleted == False).group_by(FinancialRecord.category, FinancialRecord.type).all()

        summary = {}
        for category, rec_type, total in results:
            if category not in summary:
                summary[category] = {'income': 0, 'expense': 0}
            if rec_type == RecordType.INCOME:
                summary[category]['income'] = total
            else:
                summary[category]['expense'] = total

        return summary, 200

    @staticmethod
    def get_recent(limit=5):
        records = FinancialRecord.query.filter_by(is_deleted=False).order_by(FinancialRecord.created_at.desc()).limit(limit).all()
        result = []
        for r in records:
            result.append({
                'id': r.id,
                'amount': r.amount,
                'type': r.type.value,
                'category': r.category,
                'date': r.date.isoformat(),
                'notes': r.notes
            })
        return result, 200

    @staticmethod
    def get_monthly_trends():
        results = db.session.query(
            extract('year', FinancialRecord.date).label('year'),
            extract('month', FinancialRecord.date).label('month'),
            FinancialRecord.type,
            func.sum(FinancialRecord.amount)
        ).filter(FinancialRecord.is_deleted == False).group_by('year', 'month', FinancialRecord.type).all()

        trends = {}
        for year, month, rec_type, total in results:
            key = f"{int(year)}-{int(month):02d}"
            if key not in trends:
                trends[key] = {'income': 0, 'expense': 0}
            if rec_type == RecordType.INCOME:
                trends[key]['income'] = total
            else:
                trends[key]['expense'] = total

        return trends, 200