# INVENTORY MODULE
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from repositories.inventory_repository import search_inventory_repo
from services.inventory_service import add_inventory, delete_inventory, list_inventory_parts, search_inventory_parts, update_inventory_quantity
# from services.inventory_service import add_inventory

inventory_bp=Blueprint('inventory',__name__,url_prefix='/inventory')

@inventory_bp.route('/', methods=['GET'])
@login_required
def index():
    query = request.args.get("q", "").strip().lower()
    
    if query:
        inventory_data=search_inventory_repo(query)
    else:
        inventory_data=list_inventory_parts()

    return render_template("inventory/list.html", inventory_data=inventory_data, q=query)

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


    
@inventory_bp.route('/<uuid:id>/update_quantity', methods=['POST'])
@login_required
def update_quantity(id):
    update_inventory_quantity(id=id, new_quantity=int(request.form['quantity']))
    flash("Quantity updated successfully", "success")
    return redirect(url_for("inventory.index"))


@inventory_bp.route('/<uuid:id>/delete', methods=['POST'])
@login_required
def delete(id):
    delete_inventory(partId=id)
    flash("Part deleted successfully", "success")
    return redirect(url_for("inventory.index"))
