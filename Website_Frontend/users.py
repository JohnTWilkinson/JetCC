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
from flask import render_template, request, redirect

# Imports the SQLite library so the application can communicate with
# the users.db database.
import sqlite3

# Imports the shared Flask application from app.py.
# This allows this module to register its routes with the main Flask
# application instead of creating a separate Flask server.
from app import main


# ---------------------------------------------------------------------
# CREATE USER ROUTE
# ---------------------------------------------------------------------

# Handles the Create Account page and processes new user registrations.
#
# GET requests display the account creation form.
# POST requests process the username and password submitted by the user.
@main.route('/create_page', methods=['GET', 'POST'])
def create_new_user():

    # Opens a connection to the SQLite database containing user accounts.
    connect = sqlite3.connect('users.db')

    # Creates a cursor that allows SQL commands to be executed against
    # the users database.
    cursor = connect.cursor()

    # Checks whether the user submitted the account creation form.
    if request.method == 'POST':

        # Retrieves the username and password submitted through the
        # HTML form.
        username = request.form['username']
        password = request.form['password']

        # Searches the user_list table for an account that already
        # contains the submitted username.
        #
        # The question mark is a parameter placeholder. The username
        # is passed separately to help prevent SQL injection.
        cursor.execute(
            'SELECT * FROM user_list WHERE username = ?',
            (username,)
        )

        # Retrieves the first matching user record.
        # If no matching username is found, fetchone() returns None.
        user_data = cursor.fetchone()

        # Checks whether the username is available.
        if user_data is None:

            # Adds the new username and password to the user_list table.
            cursor.execute(
                'INSERT INTO user_list (username, password) VALUES (?, ?)',
                (username, password)
            )

            # Saves the new account permanently to the database.
            connect.commit()

            # Closes the database connection before redirecting the user.
            connect.close()

            # Sends the newly registered user to the inventory dashboard.
            return redirect('/inventory_dashboard')

        else:

            # Displays a message in the terminal when the username
            # is already associated with an existing account.
            print("Username already exists. Please create a new account or login.")

    # Closes the database connection after the database operations
    # have finished.
    connect.close()

    # Displays the account creation page.
    # This occurs when the page is initially opened with a GET request
    # or when an existing username was submitted.
    return render_template('create_new_account.html')


# ---------------------------------------------------------------------
# INVENTORY DASHBOARD ROUTE
# ---------------------------------------------------------------------

# Handles the inventory dashboard page.
#
# This route is used after a successful account creation or login.
# It displays the HTML page containing the inventory management options.
@main.route('/inventory_dashboard')
def inventory_dashboard():

    # Loads and displays the inventory dashboard template.
    return render_template('inventory_dashboard.html')


# ---------------------------------------------------------------------
# END OF USER ACCOUNT MODULE
# ---------------------------------------------------------------------
