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
from flask import Flask

from database.database_engine import init_db
from error_handling.flask_error_handling import error_handling_bp
from routes.customers import customers_bp
from routes.equipment import equipment_bp
from routes.home import home_bp
from routes.inventory import inventory_bp
from routes.users import login_manager, users_bp
from routes.work_orders import work_orders_bp

# creates flask object main
app = Flask(__name__)


app.register_blueprint(home_bp)

app.register_blueprint(error_handling_bp)

app.register_blueprint(users_bp)

app.register_blueprint(inventory_bp)
app.register_blueprint(customers_bp)
app.register_blueprint(equipment_bp)
app.register_blueprint(work_orders_bp)


#TODO: Use an actual secret key....
app.config["SECRET_KEY"] = "super-uber-duper-top-secret-key-no-one-is-allowed-to-know-REPLACE-ME-FOR-GODS-SAKE"

login_manager.init_app(app)

# Starts the Flask development server when this file is executed directly
# They are imported above so their routes can use this same application.
if __name__ == "__main__":
    init_db()
    # TODO: Remove debug=True when complete
    app.run(debug=True)
