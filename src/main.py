# MAIN APPLICATION MODULE
#
# This module is the entry point for the Pikes Peak Auto Repair
# Inventory System. It connects the application's webpages and
# supporting Python modules to the shared Flask application.
#
# The Flask application object itself is created in app.py.
# This file imports that shared object so that only one Flask
# application is created and used throughout the project.


# ---------------------------------------------------------------------
# IMPORTS
# ---------------------------------------------------------------------

# Imports the Flask function used to display HTML templates.
from flask import render_template, Blueprint, Flask
from routes.inventory import inventory_bp
from routes.home import home_bp
from routes.login import login_bp
from routes.users import user_bp
from database.database_engine import init_db
from services.customer_service import add_customer


# creates flask object main
app = Flask(__name__)

app.register_blueprint(home_bp)
app.register_blueprint(inventory_bp)
app.register_blueprint(login_bp)
app.register_blueprint(user_bp)


# Starts the Flask development server when this file is executed directly
# They are imported above so their routes can use this same application.
if __name__ == "__main__":
    init_db()
    app.run(debug=True)