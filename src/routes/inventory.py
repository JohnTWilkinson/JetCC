# INVENTORY MODULE
from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

inventory_bp=Blueprint('inventory',__name__,url_prefix='/inventory')

@inventory_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("inventory/list.html")

@inventory_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("inventory/add.html")


    # TODO: Implement form functionality once the backend is done
    return redirect(url_for("inventory.add"))


    
