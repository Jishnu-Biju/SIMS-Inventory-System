from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User

# Define the Blueprint
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # 1. If user is already logged in, redirect them based on role
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('staff.view_inventory'))

    # 2. Handle Login Form Submission
    if request.method == 'POST':
        staff_id = request.form.get('staff_id')
        password = request.form.get('password')

        # Basic Validation
        if not staff_id or not password:
            flash('Please enter both Staff ID and Password.', 'danger')
            return redirect(url_for('auth.login'))

        # 3. Fetch User from DB
        user = User.query.filter_by(staff_id=staff_id).first()

        # 4. Check Password Hash
        if user and user.check_password(password):
            login_user(user)
            flash('Login Successful!', 'success')
            
            # Role-Based Redirect
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('staff.view_inventory'))
        else:
            flash('Invalid Staff ID or Password.', 'danger')

    # 5. Render Login Page (GET request)
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))