import logging
from flask import Flask
from app.utils.exceptions import AppException
from app.utils.response import error_response

logger = logging.getLogger(__name__)


def register_error_handlers(app: Flask):
    @app.errorhandler(AppException)
    def handle_app_error(error):
        return error_response(error.message, error.status_code)

    @app.errorhandler(404)
    def handle_404(_):
        return error_response("Route not found", 404)

    @app.errorhandler(Exception)
    def handle_exception(error):
        logger.exception("Unhandled exception: %s", error)
        return error_response("Internal server error", 500)
