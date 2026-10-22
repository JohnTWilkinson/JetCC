# HOME DASHBOARD MODULE
#
# This module uses the shared Flask application from app.py. It does not
# create or run a separate Flask application.


# Imports Flask functions used by the application.
# render_template displays HTML pages.
# request retrieves information submitted through HTML forms.
# redirect sends the user to another route after successful login.
from flask import render_template, request, redirect,Blueprint

# Imports the SQLite library so the application can communicate with
# the users.db database.
import sqlite3

# Imports the shared Flask application from app.py.
# This allows this module to register its routes with the main Flask
# application instead of creating a separate Flask server.

home_bp=Blueprint('home',__name__,url_prefix='')

# Displays the main home page of the application.
# This route is used when the user navigates to /home_page.
@home_bp.route('/')
@home_bp.route('/home_page')
@home_bp.route('/jetcc_page.html')
def home_page():
    # Loads and displays the main website homepage.
    return render_template('jetcc_home_page.html')

@home_bp.route('/home_dashboard', methods=['GET', 'POST'])
def load_page():
    return render_template('home_dashboard.html')
