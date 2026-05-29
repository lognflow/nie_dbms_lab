import os
from flask import Flask

import db
from routes.auth import init_auth_routes
from routes.dashboard import init_dashboard_routes
from routes.bookings import init_bookings_routes
from routes.admin import init_admin_routes

# Initialize Flask, pointing it to the frontend folder safely using absolute paths
basedir = os.path.abspath(os.path.dirname(__file__))
frontend_dir = os.path.join(basedir, '..', 'frontend')

app = Flask(__name__, 
            template_folder=os.path.join(frontend_dir, 'templates'), 
            static_folder=os.path.join(frontend_dir, 'static'))
app.secret_key = 'your_super_secret_key'  # Change this in production

# Initialize database teardown
db.init_app(app)

# Initialize all modularized routes
init_auth_routes(app)
init_dashboard_routes(app)
init_bookings_routes(app)
init_admin_routes(app)

if __name__ == '__main__':
    app.run(port=8000, debug=True)
