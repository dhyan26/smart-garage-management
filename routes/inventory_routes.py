from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from services.inventory_service import (
    get_all_inventory, get_low_stock_items, get_inventory_item_by_id,
    create_inventory_item, update_inventory_stock, update_inventory_item, delete_inventory_item
)

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')

@inventory_bp.route('/')
@login_required
def inventory_list():
    items = get_all_inventory()
    return render_template('inventory/inventory_list.html', items=items)

@inventory_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_part():
    if request.method == 'POST':
        part_name = request.form.get('part_name')
        part_number = request.form.get('part_number')
        category = request.form.get('category')
        quantity = request.form.get('quantity', 0)
        min_stock_level = request.form.get('min_stock_level', 5)
        unit_price = request.form.get('unit_price')
        supplier = request.form.get('supplier')

        if not part_name or not part_number or not unit_price:
            flash("Part Name, Part Number, and Unit Price are required.", "warning")
            return render_template('inventory/add_part.html')

        item, err = create_inventory_item(part_name, part_number, category, quantity, min_stock_level, unit_price, supplier)
        if err:
            flash(err, "danger")
            return render_template('inventory/add_part.html')

        flash(f"Spare part '{part_name}' added to inventory!", "success")
        return redirect(url_for('inventory.inventory_list'))

    return render_template('inventory/add_part.html')

@inventory_bp.route('/stock-update/<int:part_id>', methods=['GET', 'POST'])
@login_required
def stock_update(part_id):
    item = get_inventory_item_by_id(part_id)
    if not item:
        flash("Inventory item not found.", "danger")
        return redirect(url_for('inventory.inventory_list'))

    if request.method == 'POST':
        added_qty = request.form.get('added_quantity', 0)
        update_inventory_stock(part_id, added_qty)
        flash(f"Stock for '{item.part_name}' updated by +{added_qty} units.", "success")
        return redirect(url_for('inventory.inventory_list'))

    return render_template('inventory/stock_update.html', item=item)

@inventory_bp.route('/low-stock')
@login_required
def low_stock():
    items = get_low_stock_items()
    return render_template('inventory/low_stock.html', items=items)
