from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

equipment_bp=Blueprint('equipment',__name__,url_prefix='/equipment')

@equipment_bp.route('/', methods=['GET'])
@login_required
def index():
    return render_template("equipment/list.html")

@equipment_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'GET':
        return render_template("equipment/add.html")


    # TODO: Implement form functionality once the backend is done
    return redirect(url_for("equipment.add"))
