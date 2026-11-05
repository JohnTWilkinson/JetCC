from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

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


    # TODO: Implement form functionality once the backend is done
    return redirect(url_for("work_orders.add"))
