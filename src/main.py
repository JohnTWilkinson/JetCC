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

import Routes.login
import Routes.users
import Routes.inventory


# creates flask object main
app = Flask(__name__)

# ---------------------------------------------------------------------
# HOME PAGE ROUTES
# ---------------------------------------------------------------------

# Connects the application's homepage to multiple URLs.
#
# '/' is the default URL when the application is started.
# '/home_page' provides an additional URL for returning to the homepage.
# '/auto_repair_website' provides another URL that displays the homepage.
@app.route('/')
@app.route('/home_page')
@app.route('/auto_repair_website')
def execute():

    # Loads and displays the main website homepage.
    return render_template('auto_repair_website.html')



# Starts the Flask development server when this file is executed directly
# They are imported above so their routes can use this same application.
if __name__ == "__main__":
    app.run(debug=True)