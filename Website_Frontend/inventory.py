# INVENTORY MODULE
#
# This module handles the webpages and inventory-related operations for
# the Pikes Peak Auto Repair Inventory System.
#
# It provides routes for navigating to the home, login, and account
# creation pages. It also allows users to add parts to the inventory
# database and view existing inventory records.
#
# This module uses the shared Flask application from app.py. It does not
# create or run a separate Flask application.


# Imports Flask functions used by the application.
# render_template displays HTML pages.
# request retrieves information submitted through HTML forms.
from flask import render_template, request

# Imports the SQLite library so the application can communicate with
# the inventory database.
import sqlite3

# Imports the shared Flask application from app.py.
# This allows this module to register its routes with the main Flask
# application instead of creating a separate Flask server.
from app import main


# ---------------------------------------------------------------------
# PAGE NAVIGATION ROUTES
# ---------------------------------------------------------------------

# Displays the main home page of the application.
#
# This route is used when the user navigates to /home_page.
@main.route('/home_page')
def home_page():

    # Loads and displays the main website homepage.
    return render_template('auto_repair_website.html')


# Displays the login page.
#
# The actual login processing is handled in login.py.
# This route only displays the login HTML page.
@main.route('/login_page')
def login_page():

    # Loads and displays the login page.
    return render_template('login_page.html')


# Displays the account creation page.
#
# The actual account creation processing is handled in users.py.
# This route only displays the account creation HTML page.
@main.route('/create_page')
def create_page():

    # Loads and displays the new account creation page.
    return render_template('create_new_account.html')


# ---------------------------------------------------------------------
# ADD INVENTORY ROUTE
# ---------------------------------------------------------------------

# Handles adding a new part to the inventory database.
#
# GET requests display the inventory dashboard.
# POST requests process the inventory information submitted through
# the Add Inventory form.
@main.route('/add_part', methods=['GET', 'POST'])
def add_part():

    # Opens a connection to the SQLite database containing
    # the auto parts inventory.
    connect = sqlite3.connect('inventory.db')

    # Creates a cursor that allows SQL commands to be executed
    # against the inventory database.
    cursor = connect.cursor()

    # Checks whether the user submitted the Add Inventory form.
    if request.method == 'POST':

        # Retrieves each value submitted through the HTML form.
        # These names must match the "name" attributes of the
        # corresponding HTML input fields.
        part_name = request.form['part_name']
        part_number = request.form['part_number']
        quantity = request.form['quantity']
        condition = request.form['condition']
        vehicle_type = request.form['vehicle_type']

        # Inserts the submitted inventory information into the
        # auto_parts_inventory table.
        #
        # The question marks are parameter placeholders. The actual
        # values are supplied separately in the tuple below.
        # Parameterized queries help protect the database from
        # SQL injection.
        cursor.execute(
            'INSERT INTO auto_parts_inventory '
            '(part_name, part_number, quantity, condition, vehicle_type) '
            'VALUES (?, ?, ?, ?, ?)',
            (part_name, part_number, quantity, condition, vehicle_type)
        )

        # Saves the new inventory record permanently to the database.
        connect.commit()

    # Closes the database connection after the database operation
    # has been completed.
    connect.close()

    # Displays the inventory dashboard after the operation.
    return render_template('inventory_dashboard.html')


# ---------------------------------------------------------------------
# VIEW INVENTORY ROUTE
# ---------------------------------------------------------------------

# Retrieves inventory records from the database and displays them
# on the View Inventory page.
@main.route('/view_inventory')
def view_inventory():

    # Opens a connection to the SQLite inventory database.
    connect = sqlite3.connect('inventory.db')

    # Creates a cursor that allows SQL commands to be executed.
    cursor = connect.cursor()

    # Retrieves every record from the auto_parts_inventory table.
    cursor.execute('SELECT * FROM auto_parts_inventory')

    # Stores all returned database records in inventory_data.
    # This variable is passed to the HTML template so the records
    # can be displayed to the user.
    inventory_data = cursor.fetchall()

    # Closes the database connection after retrieving the records.
    connect.close()

    # Loads the view_database.html page and passes the retrieved
    # inventory records to the template.
    return render_template(
        'view_database.html',
        inventory_data=inventory_data
    )
