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
from flask import render_template

# Imports the shared Flask application object from app.py.
#
# Keeping the Flask object in app.py prevents multiple Flask
# application objects from being created when the other modules
# import the application.
from app import main


# ---------------------------------------------------------------------
# HOME PAGE ROUTES
# ---------------------------------------------------------------------

# Connects the application's homepage to multiple URLs.
#
# '/' is the default URL when the application is started.
# '/home_page' provides an additional URL for returning to the homepage.
# '/auto_repair_website' provides another URL that displays the homepage.
@main.route('/')
@main.route('/home_page')
@main.route('/auto_repair_website')
def execute():

    # Loads and displays the main website homepage.
    return render_template('auto_repair_website.html')


# ---------------------------------------------------------------------
# IMPORT APPLICATION MODULES
# ---------------------------------------------------------------------

# Imports the other Python modules after the main Flask application
# has been created and the homepage route has been registered.
#
# These imports cause the routes defined in each module to be
# registered with the shared Flask application.
import login
import users
import inventory


# ---------------------------------------------------------------------
# APPLICATION STARTUP
# ---------------------------------------------------------------------

# Starts the Flask development server when this file is executed
# directly.
#
# The other Python modules should not start their own Flask servers.
# They are imported above so their routes can use this same application.
if __name__ == "__main__":
    main.run(debug=True)


# ---------------------------------------------------------------------
# END OF MAIN APPLICATION MODULE
# ---------------------------------------------------------------------
