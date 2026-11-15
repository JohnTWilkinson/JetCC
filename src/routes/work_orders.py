from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from services.work_order_service import create_work_order, list_all_work_orders

work_orders_bp=Blueprint('work_orders',__name__,url_prefix='/work-orders')

@work_orders_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("work_orders/list.html", work_orders=list_all_work_orders())

@work_orders_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("work_orders/add.html")


    vin = request.form["vin"]
    customer_complaint = request.form["customer_complaint"]
    username = current_user.username

    create_work_order(customer_complaint, vin, username)

    flash("Work order created successfully.", "success")

    return redirect(url_for("work_orders.index"))
