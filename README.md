# Finance Data Processing and Access Control System

A Flask-based backend system for managing financial records with role-based access control.

## Features

- User authentication with JWT
- Role-based access control (VIEWER, ANALYST, ADMIN)
- Financial record management with filtering
- Dashboard analytics
- Input validation with Marshmallow
- Password hashing with bcrypt
- SQLite database with SQLAlchemy
- Unit tests with pytest
- Docker support

## Setup Instructions

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Set environment variables in `.env` file
6. Run the application: `python app.py`

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get JWT token

### User Management (Admin only)
- `GET /users` - List all users
- `PUT /users/<id>` - Update user role/status
- `DELETE /users/<id>` - Deactivate user

### Financial Records
- `POST /records` - Create record (Admin)
- `GET /records` - Get records with filtering (Viewer+)
- `PUT /records/<id>` - Update record (Admin)
- `DELETE /records/<id>` - Delete record (Admin)

Query parameters for GET /records:
- `type`: INCOME or EXPENSE
- `category`: Category name
- `startDate`: Start date (YYYY-MM-DD)
- `endDate`: End date (YYYY-MM-DD)
- `page`: Page number
- `per_page`: Records per page

### Dashboard (Analyst + Admin)
- `GET /dashboard/summary` - Total income, expense, balance
- `GET /dashboard/category-summary` - Totals by category
- `GET /dashboard/recent` - Last 5 transactions
- `GET /dashboard/monthly-trends` - Monthly income/expense trends

## Example Requests

### Register User
```json
POST /auth/register
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123",
  "role": "ADMIN"
}
```

### Login
```json
POST /auth/login
{
  "email": "john@example.com",
  "password": "password123"
}
```

### Create Record
```json
POST /records
Authorization: Bearer <token>
{
  "amount": 100.50,
  "type": "INCOME",
  "category": "Salary",
  "date": "2024-01-01",
  "notes": "Monthly salary"
}
```

## Role Permissions

- **VIEWER**: GET /records
- **ANALYST**: VIEWER + Dashboard APIs
- **ADMIN**: Full access

## Assumptions

- Default admin user: admin@example.com / admin123
- Dates are in YYYY-MM-DD format
- Amounts are positive floats
- Soft delete is implemented for records
- JWT tokens are required for protected endpoints

## Running Tests

`pytest`

## Streamlit Frontend

A Streamlit frontend is available in `streamlit_app.py`.

Create the `.streamlit/secrets.toml` file or use environment variables to point the app to the backend API.

Example `.streamlit/secrets.toml`:
```toml
api_base_url = "http://127.0.0.1:5000"
```

Run the backend first:
```bash
python app.py
```
Then in another terminal:
```bash
streamlit run streamlit_app.py
```

The Streamlit UI now includes:
- **Enhanced Home Page**: Role-based dashboard with quick stats, personalized content, and system status
- role-aware pages for Home, Register, Login, Records, Dashboard, and User Management (Admin only)
- Admin record creation, update, and deletion with user-friendly dropdown selection
- optional date/category filtering for records
- visual analytics, recent transactions, and category summaries
- user management with role/status updates for admins

Use the Streamlit app to register, login, access records, manage users, and view dashboard analytics.

## Docker

Build: `docker build -t finance-app .`
Run: `docker run -p 5000:5000 finance-app`