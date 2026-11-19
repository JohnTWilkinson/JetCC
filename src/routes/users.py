# USER ACCOUNT MODULE
#
# This module handles new user account creation and provides access to
# the inventory dashboard. It connects to the users.db SQLite database
# to check for existing usernames and store new user account information.

import uuid

import flask_login
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, logout_user

from services import users_service
from services.users_service import add_user, get_user_by_id

login_manager = LoginManager()
# type checker complains unnecessarily here, ignoring that specific error
login_manager.login_view = "users.login" # pyright: ignore[reportAttributeAccessIssue]


users_bp=Blueprint('users',__name__,url_prefix='')

# CREATE USER ROUTE
# Handles the Create Account page and processes new user registrations.
# GET requests display the account creation form.
# POST requests process the username and password submitted by the user.
@users_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        # Retrieves the username and password submitted through the
        # HTML form.
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        username = request.form['username']
        password = request.form['password']

        
        # Might error. The errors/exceptions are handled by the error handlers in the error_handling module/blueprint
        add_user(first_name, last_name, username, password)

        flash("Registration successful. Welcome to JetCC!", "success")

        return redirect(url_for("users.login"))


    # Displays the account creation page.
    # This occurs when the page is initially opened with a GET request
    # or when an existing username was submitted.
    return render_template('register.html')

@users_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If someone is already logged in, redirect to the inventory dashboard page.
    # TODO: Consider if this redirect should go somewhere else
    if current_user.is_authenticated:
        flash("Welcome back " + current_user.first_name + " " + current_user.last_name + ".", "success")
        return redirect(url_for("home.index"))


    # Display the login form without accessing the database.
    if request.method == 'GET':
        return render_template('login.html')

    username = request.form['username']
    password = request.form['password']
    
    user = users_service.login_user(username, password)
    flash("Login Successful.", "success")
    flask_login.login_user(user, remember=bool(request.form.get('remember_me')))

    return redirect(url_for("home.index"))


@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logout Successful.", "success")
    return redirect(url_for("home.index"))

@login_manager.user_loader
def load_user(user_id):
    return get_user_by_id(uuid.UUID(user_id))

