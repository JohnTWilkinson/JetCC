from flask import request, redirect, flash, url_for, Blueprint
from error_handling.error_main import AppError, DuplicateError, ValidationError, WrongFieldError

error_handling_bp = Blueprint('error_handling', __name__)

@error_handling_bp.errorhandler(AppError)
def handle_app_error(e: AppError):
    flash(e.message, "error")
    return redirect(request.referrer or url_for("home_page"))

@error_handling_bp.errorhandler(ValidationError)
def handle_duplicate_error(e: ValidationError):
    flash(e.message, "warning")
    return redirect(request.referrer or url_for("home_page"))


@error_handling_bp.errorhandler(DuplicateError)
def handle_duplicate_error(e: DuplicateError):
    flash(e.message, "error")
    return redirect(request.referrer or url_for("home_page"))


@error_handling_bp.errorhandler(WrongFieldError)
def handle_duplicate_error(e: WrongFieldError):
    flash(e.message, "warning")
    return redirect(request.referrer or url_for("home_page"))
