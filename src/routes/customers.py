from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from db_models import customer
from db_models.enum_models import PreferredContactMethod
from error_handling.error_main import AppError
from repositories.customer_repository import (
    get_customer_by_email_repo,
    search_customers_repo,
)
from services.customer_service import (
    add_customer,
    delete_customer,
    list_customers,
    remove_customer,
    update_customer,
)

customers_bp=Blueprint('customers',__name__,url_prefix='/customers')

@customers_bp.route('/', methods=['GET'])
@login_required
def index():
    query = request.args.get("q", "").strip().lower()
    
    if query:
        customers=search_customers_repo(query)
    else:
        customers=list_customers()

    return render_template("customers/list.html", customers=customers, q=query)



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

@customers_bp.route('/<email>', methods=['GET'])
@login_required
def detail(email):
    return render_template('customers/detail.html', customer=get_customer_by_email_repo(email))

@customers_bp.route('/<email>/edit', methods=['GET', 'POST'])
@login_required
def edit(email):
    customer = get_customer_by_email_repo(email)
    if request.method == 'GET':
        form = {
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "street": customer.street_address,
                "city": customer.city,
                "state": customer.state,
                "zip_code": customer.zip_code,
                "email_address": customer.email,
                "phone_number": customer.phone_number,
                "other_phone_number": customer.other_phone_number,
                "contact_method": customer.contact_method.value if customer.contact_method else "",
                }
        return render_template('customers/edit.html', customer=customer, form=form, contact_methods=PreferredContactMethod)
    
    else:
        form = request.form
        try:
            updated_customer = update_customer(
                customer.id,
                first_name=form["first_name"], last_name=form["last_name"],
                email=form["email_address"], phone_number=form["phone_number"],
                other_phone_number=form["other_phone_number"],
                street=form["street"], city=form["city"],
                state=form["state"], zip=form["zip_code"],
                contact_method=form["contact_method"],
            )
        except AppError as e:
            flash(e.message, "warning")
            return render_template("customers/edit.html", customer=customer, form=form, contact_methods=PreferredContactMethod)

        return redirect(url_for("customers.detail", email = updated_customer.email))

@customers_bp.route('/<email>/delete', methods=['POST'])
@login_required
def delete(email):
    delete_customer(customerEmail=email)
    flash("Customer deleted successfully.", "success")
    return redirect(url_for("customers.index"))


@customers_bp.route('/<email>/deactivate', methods=['POST'])
@login_required
def deactivate(email):
    remove_customer(customer_email=email)
    flash("Customer deleted successfully.", "success")
    return redirect(url_for("customers.index"))
