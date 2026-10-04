# LOGIN MODULE
#
# This module handles user authentication for the Pikes Peak Auto Repair
# Inventory System. It connects to the users.db SQLite database to verify
# the username and password submitted by the user.
#
# This module uses the shared Flask application from app.py. It does not
# create or run a separate Flask application.


# Imports Flask functions used by the application.
# render_template displays HTML pages.
# request retrieves information submitted through HTML forms.
# redirect sends the user to another route after successful login.
from flask import render_template, request, redirect

# Imports the SQLite library so the application can communicate with
# the users.db database.
import sqlite3

# Imports the shared Flask application from app.py.
# This allows this module to register its routes with the main Flask
# application instead of creating a separate Flask server.
from app import main


# ---------------------------------------------------------------------
# LOGIN ROUTE
# ---------------------------------------------------------------------

# Handles the Login page and processes user authentication.
#
# GET requests display the login form.
# POST requests process the username and password submitted by the user.
@main.route('/login_page', methods=['GET', 'POST'])
def login():

    # When the user first visits the login page, the request is a GET.
    # Display the login form without accessing the database.
    if request.method == 'GET':
        return render_template('login_page.html')

    # Opens a connection to the SQLite database that stores user accounts.
    connect = sqlite3.connect('users.db')

    # Creates a cursor that allows SQL commands to be executed against
    # the users database.
    cursor = connect.cursor()

    # Retrieves the username and password submitted through the login form.
    # These names must match the "name" attributes of the HTML input fields.
    username = request.form['username']
    password = request.form['password']

    # Searches the user_list table for an account with the submitted
    # username.
    #
    # The question mark is a parameter placeholder. The username is
    # passed separately to help prevent SQL injection.
    cursor.execute(
        'SELECT * FROM user_list WHERE username = ?',
        (username,)
    )

    # Retrieves the first matching database record.
    # If no account has the submitted username, fetchone() returns None.
    user_data = cursor.fetchone()

    # -----------------------------------------------------------------
    # USERNAME VERIFICATION
    # -----------------------------------------------------------------

    # Checks whether the submitted username exists in the database.
    if user_data is None:

        # Displays a message in the terminal indicating that the
        # submitted username was not found.
        print("Username does not exist. Please check your spelling or create a new account.")

        # Closes the database connection before returning the response.
        connect.close()

        # Reloads the login page so the user can try again.
        return render_template('login_page.html')

    # -----------------------------------------------------------------
    # PASSWORD VERIFICATION
    # -----------------------------------------------------------------

    # If the username exists, compares the submitted password with
    # the password stored in the user's database record.
    #
    # user_data[1] represents the password column because the username
    # is stored at index 0 and the password is stored at index 1.
    elif user_data[1] == password:

        # Closes the database connection after successful authentication.
        connect.close()

        # Redirects the authenticated user to the inventory dashboard.
        return redirect('/inventory_dashboard')

    # -----------------------------------------------------------------
    # INVALID PASSWORD
    # -----------------------------------------------------------------

    # Executes when the username exists but the submitted password
    # does not match the stored password.
    else:

        # Displays a message in the terminal indicating that the
        # submitted password was incorrect.
        print("Password incorrect. Please try again.")

        # Closes the database connection before returning the response.
        connect.close()

        # Reloads the login page so the user can try again.
        return render_template('login_page.html')


# ---------------------------------------------------------------------
# END OF LOGIN MODULE
# ---------------------------------------------------------------------
