from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Product

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# ---------------------------------------------------------
# SECURITY: Global Gatekeeper for Admin Routes
# ---------------------------------------------------------
@admin_bp.before_request
@login_required
def restrict_access():
    """Ensure only users with 'admin' role can access these routes."""
    if not current_user.is_admin:
        flash("Access Denied: You do not have administrator privileges.", "danger")
        return redirect(url_for('staff.view_inventory'))

# ---------------------------------------------------------
# Dashboard & Inventory View
# ---------------------------------------------------------
@admin_bp.route('/dashboard')
def dashboard():
    """Displays stats and the full inventory with management options."""
    # Stats for the top cards
    product_count = Product.query.count()
    staff_count = User.query.filter_by(role='staff').count()
    low_stock_items = Product.query.filter(Product.stock < 10).count()
    
    # Full Inventory List (Admin sees Edit/Delete buttons in template)
    products = Product.query.all()
    
    return render_template('admin/dashboard.html', 
                           products=products, 
                           p_count=product_count, 
                           s_count=staff_count, 
                           low_stock=low_stock_items)

# ---------------------------------------------------------
# Staff Management (Create Staff)
# ---------------------------------------------------------
@admin_bp.route('/manage-staff', methods=['GET', 'POST'])
def manage_staff():
    if request.method == 'POST':
        name = request.form.get('name')
        staff_id = request.form.get('staff_id')
        email = request.form.get('email')
        password = request.form.get('password')

        # 1. Validation
        if User.query.filter_by(staff_id=staff_id).first():
            flash('Error: Staff ID already exists.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Error: Email already registered.', 'danger')
        else:
            # 2. Create and Securely Save
            new_staff = User(staff_id=staff_id, name=name, email=email, role='staff')
            new_staff.set_password(password) # HASHER used here
            
            try:
                db.session.add(new_staff)
                db.session.commit()
                flash(f'Staff member {name} created successfully.', 'success')
            except Exception as e:
                db.session.rollback()
                flash('Database Error: Could not create user.', 'danger')

    # Show list of existing staff
    staff_list = User.query.filter_by(role='staff').all()
    return render_template('admin/manage_staff.html', staff_list=staff_list)

# ---------------------------------------------------------
# Product Management (Create, Update, Delete)
# ---------------------------------------------------------
@admin_bp.route('/add-product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        price = request.form.get('price')
        stock = request.form.get('stock')
        description = request.form.get('description')

        # Check for duplicates
        if Product.query.filter_by(name=name).first():
            flash('Product with this name already exists.', 'warning')
        else:
            new_prod = Product(name=name, category=category, price=price, stock=stock, description=description)
            db.session.add(new_prod)
            db.session.commit()
            flash('Product added to inventory.', 'success')
            return redirect(url_for('admin.dashboard'))

    return render_template('admin/add_product.html')

@admin_bp.route('/delete-product/<int:id>', methods=['POST'])
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    flash(f'Product "{product.name}" deleted.', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/update-product/<int:id>', methods=['POST'])
def update_product(id):
    """
    Handles inline updates from a modal or form in the dashboard.
    For simplicity, we handle it via POST here.
    """
    product = Product.query.get_or_404(id)
    
    product.name = request.form.get('name')
    product.category = request.form.get('category')
    product.price = request.form.get('price')
    product.description = request.form.get('description')
    
    # Note: Stock is usually handled separately, but Admin can edit all
    if request.form.get('stock'):
        product.stock = request.form.get('stock')

    db.session.commit()
    flash('Product details updated successfully.', 'success')
    return redirect(url_for('admin.dashboard'))
# ---------------------------------------------------------
# NEW: Delete Staff Route
# ---------------------------------------------------------
@admin_bp.route('/delete-staff/<int:id>', methods=['POST'])
def delete_staff(id):
    user = User.query.get_or_404(id)
    
    # Security: Prevent Admin from deleting themselves
    if user.id == current_user.id:
        flash('Action Denied: You cannot delete your own account while logged in.', 'danger')
        return redirect(url_for('admin.manage_staff'))
    
    db.session.delete(user)
    db.session.commit()
    flash(f'Staff member {user.name} has been removed.', 'success')
    return redirect(url_for('admin.manage_staff'))

# ---------------------------------------------------------
# NEW: Update Staff Route
# ---------------------------------------------------------
@admin_bp.route('/update-staff/<int:id>', methods=['POST'])
def update_staff(id):
    user = User.query.get_or_404(id)
    
    user.name = request.form.get('name')
    user.email = request.form.get('email')
    
    # Only update password if the Admin typed something new
    new_password = request.form.get('password')
    if new_password:
        user.set_password(new_password)
        flash(f'Details and Password updated for {user.name}.', 'success')
    else:
        flash(f'Details updated for {user.name}.', 'success')

    db.session.commit()
    return redirect(url_for('admin.manage_staff'))