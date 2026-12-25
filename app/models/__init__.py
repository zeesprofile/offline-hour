"""Database model modules (user, activity, session, challenge).

This package must not import from app.routes or app.security. Models only
talk to the database, so the dependency flows one way:
routes -> services/security -> models -> db.
"""