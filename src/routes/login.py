# LOGIN MODULE
#
# This module handles user authentication for the Pikes Peak Auto Repair
# Inventory System. It connects to the users.db SQLite database to verify
# the username and password submitted by the user.
#
from flask import render_template, request, redirect, Blueprint

from services.users_service import login_user


login_bp=Blueprint('login',__name__, url_prefix='')

# LOGIN ROUTE
# Handles the Login page and processes user authentication.
#
# GET requests display the login form.
# POST requests process the username and password submitted by the user.
@login_bp.route('/login_page', methods=['GET', 'POST'])
def login():

    # When the user first visits the login page, the request is a GET.
    # Display the login form without accessing the database.
    if request.method == 'GET':
        return render_template('login_page.html')

    # Retrieves the username and password submitted through the login form.
    # These names must match the "name" attributes of the HTML input fields.
    username = request.form['username']
    password = request.form['password']
    
    try:
        if (login_user(username, password)):
            return redirect('/inventory_dashboard')
        else:
            print("Username or Password invalid. Please try again.")    
            return render_template('login_page.html')
    except Exception:
        return render_template('login_page.html')
