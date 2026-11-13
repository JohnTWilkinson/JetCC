from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

from services.equipment_service import add_equipment, list_all_equipment

equipment_bp=Blueprint('equipment',__name__,url_prefix='/equipment')

@equipment_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("equipment/list.html", equipment_data=list_all_equipment())

@equipment_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("equipment/add.html")

    
    make = request.form["make"]
    model = request.form["model"]
    year = request.form["year"]
    vin = request.form["vin"]
    customer_email = request.form["customer_email"]

    add_equipment(make, model, int(year), vin, customer_email)   
    # TODO: Implement form functionality once the backend is done
    return redirect(url_for("equipment.add"))
