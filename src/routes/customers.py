from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

customers_bp=Blueprint('customers',__name__,url_prefix='/customers')

@customers_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("customers/list.html")

@customers_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("customers/add.html")


    # TODO: Implement form functionality once the backend is done
    return redirect(url_for("customers.add"))

@customers_bp.route('/<uuid:customer_id>', methods=['GET'])
@login_required
def detail(customer_id):
    # TODO: Get a specific customer from the database once the backend has that
    customer = "bob"
    return render_template('customers/detail.html', customer=customer)

