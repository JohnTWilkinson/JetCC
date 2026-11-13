# INVENTORY MODULE
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from services.inventory_service import add_inventory, list_inventory_parts
# from services.inventory_service import add_inventory

inventory_bp=Blueprint('inventory',__name__,url_prefix='/inventory')

@inventory_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("inventory/list.html", inventory_data=list_inventory_parts())

@inventory_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("inventory/add.html")


    part_name = request.form["part_name"]
    part_number = request.form["part_number"]
    quantity = request.form["quantity"]

    add_inventory(part_name, part_number, int(quantity))

    flash("Inventory part added successfully.", "success")

    return redirect(url_for("inventory.index"))


    
