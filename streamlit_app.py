import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title='Finance Dashboard', layout='wide', initial_sidebar_state='expanded')

API_BASE_URL = st.secrets.get('api_base_url', os.getenv('API_BASE_URL', 'http://127.0.0.1:5000'))

for key, default in {
    'token': None,
    'role': None,
    'user_email': None,
    'user_id': None,
    'record_page': 1,
    'record_per_page': 10,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def api_request(method, endpoint, token=None, **kwargs):
    headers = kwargs.pop('headers', {})
    if token:
        headers['Authorization'] = f'Bearer {token}'
    try:
        response = requests.request(method, f'{API_BASE_URL}{endpoint}', headers=headers, **kwargs)
    except requests.exceptions.RequestException as exc:
        return 503, {'message': 'Unable to reach backend API', 'detail': str(exc)}

    try:
        data = response.json()
    except ValueError:
        data = {'message': 'Invalid response from server'}

    return response.status_code, data


def logout_user():
    for key in ['token', 'role', 'user_email', 'user_id']:
        st.session_state[key] = None
    st.experimental_rerun()


def register_user():
    st.header('Register New User')
    is_admin = st.session_state['role'] == 'ADMIN'

    with st.form('register_form'):
        name = st.text_input('Full name')
        email = st.text_input('Email')
        password = st.text_input('Password', type='password')
        role = 'VIEWER'
        if is_admin:
            role = st.selectbox('Role', ['VIEWER', 'ANALYST', 'ADMIN'])
        submitted = st.form_submit_button('Create account')

    if submitted:
        payload = {
            'name': name,
            'email': email,
            'password': password,
            'role': role,
        }
        status, data = api_request('POST', '/auth/register', json=payload)
        if status == 201:
            st.success('User registered successfully.')
            if not is_admin:
                st.info('Your account was created with VIEWER access. Contact an Admin to upgrade.')
        else:
            st.error(data.get('message') or data.get('error') or 'Registration failed.')


def login_user():
    st.header('Login to your account')
    with st.form('login_form'):
        email = st.text_input('Email')
        password = st.text_input('Password', type='password')
        submitted = st.form_submit_button('Login')

    if submitted:
        status, data = api_request('POST', '/auth/login', json={'email': email, 'password': password})
        if status == 200 and 'access_token' in data:
            st.session_state['token'] = data['access_token']
            st.session_state['role'] = data.get('role', 'VIEWER')
            st.session_state['user_email'] = email
            st.session_state['user_id'] = data.get('user_id')
            st.success('Logged in successfully.')
            st.experimental_rerun()
        else:
            st.error(data.get('message') or data.get('error') or 'Login failed.')


def create_record():
    st.subheader('Create Financial Record')
    with st.form('record_form'):
        amount = st.number_input('Amount', min_value=0.01, format='%f')
        record_type = st.selectbox('Type', ['INCOME', 'EXPENSE'])
        category = st.text_input('Category')
        date_value = st.date_input('Date', datetime.today())
        notes = st.text_area('Notes')
        submitted = st.form_submit_button('Save record')

    if submitted:
        payload = {
            'amount': amount,
            'type': record_type,
            'category': category,
            'date': date_value.isoformat(),
            'notes': notes,
        }
        status, data = api_request('POST', '/records', token=st.session_state['token'], json=payload)
        if status == 201:
            st.success('Record created successfully.')
        else:
            st.error(data.get('message') or data.get('error') or 'Failed to create record.')


def update_record():
    st.subheader('Update or Delete a Record')

    # First, get all records to populate the dropdown
    status, data = api_request('GET', '/records', token=st.session_state['token'], params={'per_page': 1000})
    if status != 200 or 'records' not in data:
        st.error('Could not load records for updating.')
        return

    records = data['records']
    if not records:
        st.info('No records available to update or delete.')
        return

    # Create options for the selectbox
    record_options = [f"ID {r['id']}: {r['type']} - ${r['amount']} - {r['category']} ({r['date']})" for r in records]
    selected_option = st.selectbox('Select a record to update or delete', record_options)

    if selected_option:
        # Extract record ID from the selected option
        record_id = int(selected_option.split(':')[0].replace('ID ', ''))

        # Find the selected record
        selected_record = next((r for r in records if r['id'] == record_id), None)

        if selected_record:
            with st.form(f'update_record_form_{record_id}'):
                st.write(f"**Current Record Details:**")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"ID: {selected_record['id']}")
                    st.write(f"Type: {selected_record['type']}")
                with col2:
                    st.write(f"Amount: ${selected_record['amount']}")
                    st.write(f"Category: {selected_record['category']}")

                st.markdown("---")
                st.write("**Update Details:**")

                amount = st.number_input('Amount', min_value=0.01, format='%f', value=float(selected_record['amount']))
                record_type = st.selectbox('Type', ['INCOME', 'EXPENSE'], index=['INCOME', 'EXPENSE'].index(selected_record['type']))
                category = st.text_input('Category', value=selected_record['category'])
                date_value = st.date_input('Date', value=datetime.fromisoformat(selected_record['date']))
                notes = st.text_area('Notes', value=selected_record.get('notes', ''))

                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    update = st.form_submit_button('Update Record', use_container_width=True)
                with col2:
                    delete = st.form_submit_button('Delete Record', use_container_width=True)
                with col3:
                    cancel = st.form_submit_button('Cancel', use_container_width=True)

            if update:
                payload = {
                    'amount': amount,
                    'type': record_type,
                    'category': category,
                    'date': date_value.isoformat(),
                    'notes': notes,
                }
                status, data = api_request('PUT', f'/records/{record_id}', token=st.session_state['token'], json=payload)
                if status == 200:
                    st.success('Record updated successfully!')
                    st.experimental_rerun()
                else:
                    st.error(data.get('message') or data.get('error') or 'Failed to update record.')

            if delete:
                # Add confirmation dialog
                if st.checkbox(f"I confirm I want to delete record ID {record_id}"):
                    status, data = api_request('DELETE', f'/records/{record_id}', token=st.session_state['token'])
                    if status == 200:
                        st.success('Record deleted successfully!')
                        st.experimental_rerun()
                    else:
                        st.error(data.get('message') or data.get('error') or 'Failed to delete record.')
                else:
                    st.warning('Please check the confirmation box to delete the record.')

            if cancel:
                st.info('Operation cancelled.')
                st.experimental_rerun()


def list_records():
    st.header('Financial Records')
    with st.expander('Filters', expanded=True):
        record_type = st.selectbox('Type', ['', 'INCOME', 'EXPENSE'])
        category = st.text_input('Category')
        start_date_enabled = st.checkbox('Filter by start date')
        if start_date_enabled:
            start_date = st.date_input('Start Date', datetime.today())
        else:
            start_date = None
        end_date_enabled = st.checkbox('Filter by end date')
        if end_date_enabled:
            end_date = st.date_input('End Date', datetime.today())
        else:
            end_date = None
        page = st.number_input('Page', min_value=1, value=st.session_state['record_page'], step=1)
        per_page = st.number_input('Per Page', min_value=1, max_value=100, value=st.session_state['record_per_page'], step=1)

    st.session_state['record_page'] = page
    st.session_state['record_per_page'] = per_page

    params = {'page': page, 'per_page': per_page}
    if record_type:
        params['type'] = record_type
    if category:
        params['category'] = category
    if start_date:
        params['startDate'] = start_date.isoformat()
    if end_date:
        params['endDate'] = end_date.isoformat()

    status, data = api_request('GET', '/records', token=st.session_state['token'], params=params)
    if status == 200 and 'records' in data:
        st.write(f"Showing {len(data['records'])} record(s) — page {data['page']} of {data['pages']}")

        # Display records in a more interactive way
        if data['records']:
            # Create a dataframe for display
            df = pd.DataFrame(data['records'])
            # Reorder columns for better display
            cols = ['id', 'type', 'amount', 'category', 'date', 'notes']
            df = df[cols]

            # Format the amount column
            df['amount'] = df['amount'].apply(lambda x: f"${x:,.2f}")

            st.dataframe(df, use_container_width=True)

            # Add quick action buttons for admin users
            if st.session_state.get('role') == 'ADMIN':
                st.markdown("---")
                st.subheader("Quick Actions")

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🔄 Refresh Records", use_container_width=True):
                        st.experimental_rerun()

                with col2:
                    if st.button("📊 View Dashboard", use_container_width=True):
                        st.session_state['page'] = 'Dashboard'
                        st.experimental_rerun()
        else:
            st.info("No records found matching your filters.")
    else:
        st.error(data.get('message') or data.get('error') or 'Could not load records.')


def show_dashboard():
    st.header('Analytics Dashboard')
    status, summary = api_request('GET', '/dashboard/summary', token=st.session_state['token'])
    if status != 200:
        st.error(summary.get('message') or summary.get('error') or 'Could not load dashboard.')
        return

    col1, col2, col3 = st.columns(3)
    col1.metric('Total Income', f"${summary['total_income']:,}")
    col2.metric('Total Expense', f"${summary['total_expense']:,}")
    col3.metric('Net Balance', f"${summary['net_balance']:,}")

    status, category_summary = api_request('GET', '/dashboard/category-summary', token=st.session_state['token'])
    if status == 200:
        st.subheader('Category Summary')
        summary_rows = [
            {'category': category, 'income': values['income'], 'expense': values['expense']}
            for category, values in category_summary.items()
        ]
        st.table(summary_rows)

    status, recent = api_request('GET', '/dashboard/recent', token=st.session_state['token'])
    if status == 200:
        st.subheader('Recent Transactions')
        st.table(recent)

    status, trends = api_request('GET', '/dashboard/monthly-trends', token=st.session_state['token'])
    if status == 200:
        st.subheader('Monthly Trends')
        if trends:
            trend_data = {
                'income': [values['income'] for values in trends.values()],
                'expense': [values['expense'] for values in trends.values()],
            }
            st.line_chart(trend_data)
        else:
            st.info('No trend data available yet.')


def show_users():
    st.header('User Management')
    if st.session_state['role'] != 'ADMIN':
        st.warning('Only ADMIN users can view and manage users.')
        return

    status, users = api_request('GET', '/users', token=st.session_state['token'])
    if status != 200:
        st.error(users.get('message') or users.get('error') or 'Could not load users.')
        return

    st.subheader('Registered users')
    st.dataframe(users)

    st.markdown('---')
    st.subheader('Admin User Update')
    with st.form('user_update_form'):
        account = st.selectbox('Select a user to update', [f"{u['email']} (id={u['id']})" for u in users])
        selected = next((u for u in users if f"{u['email']} (id={u['id']})" == account), None)

        if selected:
            st.write(f"**Name:** {selected['name']}")
            st.write(f"**Email:** {selected['email']}")
            st.write(f"**Current Role:** {selected['role']}")
            st.write(f"**Current Status:** {selected['status']}")
            st.markdown('---')

            new_role = st.selectbox('New role', ['VIEWER', 'ANALYST', 'ADMIN'], index=['VIEWER', 'ANALYST', 'ADMIN'].index(selected['role']))
            new_status = st.selectbox('New status', ['ACTIVE', 'INACTIVE'], index=['ACTIVE', 'INACTIVE'].index(selected['status']))
            submitted = st.form_submit_button('Update user')

            if submitted:
                payload = {'role': new_role, 'status': new_status}
                status, data = api_request('PUT', f"/users/{selected['id']}", token=st.session_state['token'], json=payload)
                if status == 200:
                    st.success('User updated successfully.')
                    st.experimental_rerun()
                else:
                    st.error(data.get('message') or data.get('error') or 'Failed to update user.')
        else:
            st.info('Select a user to update.')


def show_home():
    # Hero Section
    st.title('💰 Finance Data Access System')
    st.markdown('### *Secure Financial Record Management with Advanced Analytics*')

    # Main description with better formatting
    st.markdown("""
    Welcome to a comprehensive financial management platform built with modern web technologies.
    Manage your financial records securely with role-based access control and powerful analytics.
    """)

    # Quick Stats for logged-in users
    if st.session_state['token']:
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Your Role", st.session_state['role'])

        with col2:
            # Get quick stats
            status, summary = api_request('GET', '/dashboard/summary', token=st.session_state['token'])
            if status == 200:
                net_balance = summary.get('net_balance', 0)
                st.metric("Net Balance", f"${net_balance:,.2f}")
            else:
                st.metric("Status", "Active")

        with col3:
            # Get record count
            status, records = api_request('GET', '/records', token=st.session_state['token'], params={'per_page': 1})
            if status == 200:
                total_records = records.get('total', 0)
                st.metric("Total Records", total_records)
            else:
                st.metric("Records", "N/A")

        with col4:
            st.metric("Last Login", "Today")

    st.markdown("---")

    # Role-based content
    if not st.session_state['token']:
        # Not logged in - show welcome content
        st.subheader("🚀 Get Started")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            ### 📝 New User?
            Create your account to access financial data.
            """)
            if st.button("Register Now", use_container_width=True):
                st.session_state['page'] = 'Register'
                st.experimental_rerun()

        with col2:
            st.markdown("""
            ### 🔐 Returning User?
            Sign in to access your dashboard and records.
            """)
            if st.button("Login", use_container_width=True):
                st.session_state['page'] = 'Login'
                st.experimental_rerun()

        st.markdown("---")
        st.subheader("🎯 What You Can Do")

        tab1, tab2, tab3, tab4 = st.tabs(["📊 Analytics", "📋 Records", "👥 Users", "🔒 Security"])

        with tab1:
            st.markdown("""
            **Dashboard Features:**
            - Real-time financial summaries
            - Category-wise spending analysis
            - Monthly trend visualization
            - Recent transaction overview
            """)

        with tab2:
            st.markdown("""
            **Record Management:**
            - View filtered financial records
            - Advanced search and pagination
            - Export capabilities
            - Audit-safe data handling
            """)

        with tab3:
            st.markdown("""
            **User Management:**
            - Role-based access control
            - User account management
            - Permission levels (Viewer/Analyst/Admin)
            """)

        with tab4:
            st.markdown("""
            **Security Features:**
            - JWT token authentication
            - Password encryption
            - Role-based permissions
            - Secure API endpoints
            """)

    else:
        # Logged in - show personalized dashboard
        st.subheader(f"👋 Welcome back, {st.session_state['user_email'].split('@')[0]}!")

        # Role-specific quick actions
        role = st.session_state['role']

        if role == 'ADMIN':
            st.markdown("### 🛠️ Admin Quick Actions")
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("➕ Add Record", use_container_width=True):
                    st.session_state['page'] = 'Records'
                    st.experimental_rerun()

            with col2:
                if st.button("👥 Manage Users", use_container_width=True):
                    st.session_state['page'] = 'User Management'
                    st.experimental_rerun()

            with col3:
                if st.button("📊 View Analytics", use_container_width=True):
                    st.session_state['page'] = 'Dashboard'
                    st.experimental_rerun()

        elif role == 'ANALYST':
            st.markdown("### 📈 Analyst Quick Actions")
            col1, col2 = st.columns(2)

            with col1:
                if st.button("📊 View Dashboard", use_container_width=True):
                    st.session_state['page'] = 'Dashboard'
                    st.experimental_rerun()

            with col2:
                if st.button("📋 Browse Records", use_container_width=True):
                    st.session_state['page'] = 'Records'
                    st.experimental_rerun()

        else:  # VIEWER
            st.markdown("### 👀 Viewer Quick Actions")
            if st.button("📋 View Records", use_container_width=True):
                st.session_state['page'] = 'Records'
                st.experimental_rerun()

        st.markdown("---")

        # Recent activity
        st.subheader("📈 Recent Activity")
        status, recent = api_request('GET', '/dashboard/recent', token=st.session_state['token'])
        if status == 200 and recent:
            st.markdown("**Latest Transactions:**")
            for record in recent[:3]:  # Show only last 3
                st.markdown(f"• **{record['type']}**: ${record['amount']:,.2f} - {record['category']} ({record['date']})")
        else:
            st.info("No recent transactions to display.")

    # System status
    st.markdown("---")
    st.subheader("🔧 System Status")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Backend API:**", API_BASE_URL)
        backend_status, backend_data = api_request('GET', '/', token=None)
        if backend_status == 200:
            st.success("✅ API Available")
        else:
            st.error("❌ API Unreachable")

    with col2:
        if st.session_state['token']:
            st.success(f"✅ Logged in as {st.session_state['role']}")
            if st.button("Logout", use_container_width=True):
                logout_user()
        else:
            st.warning("⚠️ Not logged in")

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 12px;'>
    Finance Data Access System v1.0 | Built with Flask & Streamlit
    </div>
    """, unsafe_allow_html=True)


def render_sidebar():
    st.sidebar.title('Navigation')
    if st.session_state['token']:
        st.sidebar.markdown(f"**Signed in as:** {st.session_state['user_email']}")
        st.sidebar.markdown(f"**Role:** {st.session_state['role']}")
        if st.sidebar.button('Logout'):
            logout_user()
    st.sidebar.markdown('---')
    st.sidebar.markdown('Use the menu to navigate between pages.')


def main():
    render_sidebar()
    if 'page' not in st.session_state:
        st.session_state['page'] = 'Home'
    
    page_options = ['Home', 'Register', 'Login', 'Records', 'Dashboard', 'User Management']
    current_index = page_options.index(st.session_state['page']) if st.session_state['page'] in page_options else 0
    page = st.sidebar.selectbox('Page', page_options, index=current_index)
    st.session_state['page'] = page

    if page == 'Home':
        show_home()
    elif page == 'Register':
        register_user()
    elif page == 'Login':
        login_user()
    elif page == 'Records':
        if not st.session_state['token']:
            st.warning('Login first to access records.')
        else:
            # Show create record form for admins
            if st.session_state['role'] == 'ADMIN':
                with st.expander("➕ Create New Record", expanded=False):
                    create_record()

            # Show update/delete functionality for admins
            if st.session_state['role'] == 'ADMIN':
                with st.expander("✏️ Update or Delete Records", expanded=False):
                    update_record()

            # Always show the records list
            list_records()
    elif page == 'Dashboard':
        if not st.session_state['token']:
            st.warning('Login first to view dashboard.')
        else:
            show_dashboard()
    elif page == 'User Management':
        if not st.session_state['token']:
            st.warning('Login first to manage users.')
        else:
            show_users()


if __name__ == '__main__':
    main()
