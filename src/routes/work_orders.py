from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from db_models.enum_models import PriorityLevel, WorkOrderStatus
from error_handling.error_main import AppError
from repositories.work_order_repository import get_work_order_by_id_repo, search_work_orders_repo
from services.work_order_service import create_work_order, delete_work_order, list_all_work_orders, update_work_order_details

work_orders_bp=Blueprint('work_orders',__name__,url_prefix='/work-orders')

@work_orders_bp.route('/', methods=['GET'])
@login_required
def index():
    query = request.args.get("q", "").strip().lower()
    
    if query:
        work_orders=search_work_orders_repo(query)
    else:
        work_orders=list_all_work_orders()

    return render_template("work_orders/list.html", work_orders=work_orders, q=query)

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



@work_orders_bp.route('/<uuid:id>')
@login_required
def detail(id):
    work_order=get_work_order_by_id_repo(id)
    return render_template("work_orders/detail.html", work_order=work_order)


@work_orders_bp.route('/<uuid:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    work_order = get_work_order_by_id_repo(id)
    if request.method == "GET":
        form = {
                "customer_complaint": work_order.customer_complaint,
                "diagnosis": work_order.diagnosis,
                "repair_notes": work_order.repair_notes,
                "status": work_order.status.name,
                "priority": work_order.priority.name,
                }
        return render_template("work_orders/edit.html", work_order=work_order, form=form, WorkOrderStatus=WorkOrderStatus, PriorityLevel=PriorityLevel)
    else:
        form = request.form
        try:
            try:
                status = WorkOrderStatus[form['status']]
                priority = PriorityLevel[form['priority']]
            except KeyError:
                abort(400)

            update_work_order_details(workOrderId=work_order.id, customer_complaint=form['customer_complaint'], repair_notes=form['repair_notes'], diagnosis=form['diagnosis'], status=status, priority=priority)
        except AppError as e:
            flash(e.message, "warning")
            return render_template("work_orders/edit.html", work_order=work_order, form=form, WorkOrderStatus=WorkOrderStatus, PriorityLevel=PriorityLevel)

    return redirect(url_for("work_orders.detail", id=id))



@work_orders_bp.route('/<uuid:id>/delete', methods=['POST'])
@login_required
def delete(id):
    delete_work_order(id)
    flash("Work Order deleted successfully", "success")
    return redirect(url_for("work_orders.index"))
