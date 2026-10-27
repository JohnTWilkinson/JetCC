# USER ACCOUNT MODULE
#
# This module handles new user account creation and provides access to
# the inventory dashboard. It connects to the users.db SQLite database
# to check for existing usernames and store new user account information.

from flask import render_template, request, redirect, Blueprint
from services.users_service import add_user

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
        return redirect('/inventory_dashboard')


    # Displays the account creation page.
    # This occurs when the page is initially opened with a GET request
    # or when an existing username was submitted.
    return render_template('create_new_account.html')
