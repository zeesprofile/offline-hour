"""Route handlers (Flask Blueprints) package.

Centralizes blueprint registration so app/__init__.py stays clean.
"""

from app.routes.activities import activities_bp
from app.routes.auth import auth_bp
from app.routes.challenges import challenges_bp
from app.routes.dashboard import dashboard_bp
from app.routes.main import main_bp
from app.routes.sessions import sessions_bp
from app.routes.stats import stats_bp


def register_blueprints(app):
    """Register all feature blueprints on the given Flask app."""
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(challenges_bp)
    app.register_blueprint(stats_bp)
