from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from db_models import equipment
from error_handling.error_main import AppError
from repositories.equipment_repository import get_equipment_by_vin_repo, search_equipment_repo
from services.equipment_service import add_equipment, deactivate_equipment, delete_equipment, list_all_equipment, update_equipment

equipment_bp=Blueprint('equipment',__name__,url_prefix='/equipment')

@equipment_bp.route('/', methods=['GET'])
@login_required
def index():
    query = request.args.get("q", "").strip().lower()
    
    if query:
        equipment_data=search_equipment_repo(query)
    else:
        equipment_data=list_all_equipment()

    return render_template("equipment/list.html", equipment_data=equipment_data, q=query)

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

    flash("Equipment added successfully.", "success")
    return redirect(url_for("equipment.index"))


@equipment_bp.route('/<vin>')
@login_required
def detail(vin):
    return render_template("equipment/detail.html", equipment=get_equipment_by_vin_repo(vin))




@equipment_bp.route('/<vin>/edit', methods=['GET', 'POST'])
@login_required
def edit(vin):
    equipment = get_equipment_by_vin_repo(vin)
    if request.method == 'GET':
        form = {
                "year": equipment.year,
                "make": equipment.make,
                "model": equipment.model,
                "vin": equipment.vin,
                }
        return render_template("equipment/edit.html", equipment=equipment, form=form)
    else:
        form = request.form
        try:
            update_equipment(equipmentId=equipment.id, year=int(form["year"]), make=form["make"], model=form["model"], vin=form["vin"])
        except AppError as e:
            flash(e.message, "warning")
            return render_template("equipment/edit.html", equipment=equipment, form=form)

        return redirect(url_for("equipment.detail", vin=equipment.vin))



@equipment_bp.route('/<vin>/deactivate', methods=['POST'])
@login_required
def deactivate(vin):
    deactivate_equipment(vin)
    flash("Equipment deactivated successfully", "success")
    return redirect(url_for("equipment.index"))

@equipment_bp.route('/<vin>/delete', methods=['POST'])
@login_required
def delete(vin):
    delete_equipment(vin)
    flash("Equipment deleted successfully", "success")
    return redirect(url_for("equipment.index"))
