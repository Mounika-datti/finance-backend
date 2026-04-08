from models import db
from models.user import User, Role
from models.financial_record import FinancialRecord
from utils.auth import hash_password

def init_db(app):
    with app.app_context():
        db.create_all()
        # Create default admin user if not exists
        if not User.query.filter_by(email='admin@example.com').first():
            admin = User(
                name='Admin',
                email='admin@example.com',
                password=hash_password('admin123'),
                role=Role.ADMIN
            )
            db.session.add(admin)
            db.session.commit()