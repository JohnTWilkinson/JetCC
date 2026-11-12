from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from services.work_order_service import create_work_order

work_orders_bp=Blueprint('work_orders',__name__,url_prefix='/work-orders')

@work_orders_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("work_orders/list.html")

@work_orders_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("work_orders/add.html")


    vin = request.form["vin"]
    customer_complaint = request.form["customer_complaint"]
    username = current_user.username

    create_work_order(vin, customer_complaint, username)
    return redirect(url_for("work_orders.add"))
