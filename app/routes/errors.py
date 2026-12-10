"""HTTP error handlers for Offline Hour (404, 405, 500)."""

from flask import jsonify, render_template, request


def _wants_json_response():
    """Return True when the caller hit a JSON API endpoint."""
    return request.path.startswith("/api/")


def register_error_handlers(app):
    """Attach clean HTML and JSON error handlers to the Flask app."""

    @app.errorhandler(404)
    def handle_not_found(_error):
        if _wants_json_response():
            return jsonify({"status": "error", "message": "Requested resource not found."}), 404
        return render_template("404.html"), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        if _wants_json_response():
            return jsonify({"status": "error", "message": "HTTP method not allowed."}), 405
        return render_template("404.html"), 405

    @app.errorhandler(500)
    def handle_internal_error(_error):
        if _wants_json_response():
            return jsonify({"status": "error", "message": "An unexpected internal error occurred."}), 500
        return render_template("500.html"), 500
