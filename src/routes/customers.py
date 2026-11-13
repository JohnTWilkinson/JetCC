from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from services.customer_service import add_customer, get_customer_by_id, list_customers

customers_bp=Blueprint('customers',__name__,url_prefix='/customers')

@customers_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("customers/list.html", customers=list_customers())

@customers_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("customers/add.html")

    first_name = request.form["first_name"]
    last_name = request.form["last_name"]
    email_address = request.form["email_address"]
    phone_number = request.form["phone_number"]
    street = request.form["street"]
    city = request.form["city"]
    state = request.form["state"]
    zip_code = request.form["zip_code"]

    add_customer(first_name, last_name, email_address, phone_number, street, city, state, zip_code)

    flash("Customer added successfully.", "success")

    return redirect(url_for("customers.index"))

@customers_bp.route('/<uuid:customer_id>', methods=['GET'])
@login_required
def detail(customer_id):
    return render_template('customers/detail.html', customer=get_customer_by_id(customer_id))

