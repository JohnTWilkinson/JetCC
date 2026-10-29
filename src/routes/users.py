# USER ACCOUNT MODULE
#
# This module handles new user account creation and provides access to
# the inventory dashboard. It connects to the users.db SQLite database
# to check for existing usernames and store new user account information.

import flask_login
from flask import render_template, request, redirect, Blueprint, url_for
from flask_login import LoginManager, logout_user, login_required
from services import users_service
from services.users_service import add_user, get_user_by_id

login_manager = LoginManager()
# type checker complains unnecessarily here, ignoring that specific error
login_manager.login_view = "users.login" # pyright: ignore[reportAttributeAccessIssue]


user_bp=Blueprint('user',__name__,url_prefix='')

# CREATE USER ROUTE
# Handles the Create Account page and processes new user registrations.
# GET requests display the account creation form.
# POST requests process the username and password submitted by the user.
@user_bp.route('/create_page', methods=['GET', 'POST'])
def create_new_user():
    if request.method == 'POST':

        # Retrieves the username and password submitted through the
        # HTML form.
        #first_name = request.form['first_name']
        #last_name = request.form['last_name']

        #TODO: Replace with the above lines when the new user page is updated to include first and last name.
        first_name = "John"
        last_name = "Doe"
        username = request.form['username']
        password = request.form['password']

        
        # Might error. The errors/exceptions are handled by the error handlers in the error_handling module/blueprint
        add_user(first_name, last_name, username, password)
        return redirect(url_for("login"))


    # Displays the account creation page.
    # This occurs when the page is initially opened with a GET request
    # or when an existing username was submitted.
    return render_template('create_new_account.html')

@user_bp.route('/login_page', methods=['GET', 'POST'])
def login():
    # Display the login form without accessing the database.
    if request.method == 'GET':
        return render_template('login_page.html')

    username = request.form['username']
    password = request.form['password']
    
    user = users_service.login_user(username, password)
    #TODO: Add remember check
    flask_login.login_user(user)

    return redirect('/inventory_dashboard')


@user_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/")

@login_manager.user_loader
def load_user(user_id):
    return get_user_by_id(user_id)

