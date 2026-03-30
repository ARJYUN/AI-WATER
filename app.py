from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User

# ── route blueprints ──────────────────────────────────────────────────────────
from auth import auth_bp
from routes.dashboard  import dashboard_bp
from routes.datacenters import dc_bp
from routes.workloads  import workloads_bp
from routes.water      import water_bp
from routes.cooling    import cooling_bp
from routes.monitoring import monitoring_bp
from routes.logs       import logs_bp
from routes.users      import users_bp
from routes.reports    import reports_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Extensions
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view       = 'auth.login'
    login_manager.login_message    = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprints
    for bp in [auth_bp, dashboard_bp, dc_bp, workloads_bp, water_bp,
               cooling_bp, monitoring_bp, logs_bp, users_bp, reports_bp]:
        app.register_blueprint(bp)

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
