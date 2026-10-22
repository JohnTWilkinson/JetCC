# USER ACCOUNT MODULE
#
# This module handles new user account creation and provides access to
# the inventory dashboard. It connects to the users.db SQLite database
# to check for existing usernames and store new user account information.
#
# This module uses the shared Flask application from app.py. It does not
# create or run a separate Flask application.


# Imports Flask functions used by the application.
# render_template displays HTML pages.
# request retrieves information submitted through HTML forms.
# redirect sends the user to another route after an action is completed.
from flask import render_template, request, redirect, Blueprint

# Imports the SQLite library so the application can communicate with
# the users.db database.
import sqlite3

# Imports the shared Flask application from app.py.
# This allows this module to register its routes with the main Flask
# application instead of creating a separate Flask server.

user_bp=Blueprint('user',__name__,url_prefix='')

# ---------------------------------------------------------------------
# CREATE USER ROUTE
# ---------------------------------------------------------------------

# Handles the Create Account page and processes new user registrations.
#
# GET requests display the account creation form.
# POST requests process the username and password submitted by the user.
@user_bp.route('/create_page', methods=['GET', 'POST'])
def create_new_user():
    if request.method == 'POST':

        # Retrieves the username and password submitted through the
        # HTML form.
        username = request.form['username']
        password = request.form['password']



        # Checks whether the username is available.
        if user_data is None:
            return redirect('/inventory_dashboard')
        else:
            print("Username already exists. Please create a new account or login.")


    # Displays the account creation page.
    # This occurs when the page is initially opened with a GET request
    # or when an existing username was submitted.
    return render_template('create_new_account.html')
