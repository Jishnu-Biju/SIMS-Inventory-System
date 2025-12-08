from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Product

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')

# ---------------------------------------------------------
# SECURITY: Gatekeeper
# ---------------------------------------------------------
@staff_bp.before_request
@login_required
def check_login():
    # We allow Admins to view this too, or strictly just Staff.
    # Since Admins have their own dashboard, this is mostly for Staff.
    pass 

# ---------------------------------------------------------
# View Inventory (Read Only)
# ---------------------------------------------------------
@staff_bp.route('/inventory')
def view_inventory():
    """Staff view: Can see items and stock, but edit actions are limited."""
    products = Product.query.all()
    return render_template('staff/view_inventory.html', products=products)

# ---------------------------------------------------------
# Update Stock (The ONLY write permission for Staff)
# ---------------------------------------------------------
@staff_bp.route('/update-stock', methods=['POST'])
def update_stock():
    """
    Receives form data: product_id, change_amount, operation (add/remove)
    """
    product_id = request.form.get('product_id')
    quantity = request.form.get('quantity', type=int)
    operation = request.form.get('operation') # 'add' or 'subtract'

    if not product_id or not quantity:
        flash('Invalid Input', 'danger')
        return redirect(url_for('staff.view_inventory'))

    product = Product.query.get_or_404(product_id)

    # Logic to update stock
    if operation == 'add':
        product.stock += quantity
        flash(f'Stock increased for {product.name}. New total: {product.stock}', 'success')
    
    elif operation == 'subtract':
        if product.stock >= quantity:
            product.stock -= quantity
            flash(f'Stock decreased for {product.name}. New total: {product.stock}', 'success')
        else:
            flash(f'Error: Cannot remove {quantity}. Only {product.stock} in stock.', 'danger')
            return redirect(url_for('staff.view_inventory'))
            
    else:
        flash('Invalid Operation', 'danger')

    # Commit the changes
    db.session.commit()
    
    return redirect(url_for('staff.view_inventory'))