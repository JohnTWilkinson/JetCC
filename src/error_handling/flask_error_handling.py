from flask import Blueprint, flash, redirect, request, url_for

from error_handling.error_main import (
    AppError,
    DuplicateError,
    ValidationError,
    WrongFieldError,
)

error_handling_bp = Blueprint('error_handling', __name__)

@error_handling_bp.app_errorhandler(AppError)
def handle_app_error(e: AppError):
    flash(e.message, "error")
    return redirect(request.referrer or url_for("home_page"))

@error_handling_bp.app_errorhandler(ValidationError)
def handle_validation_error(e: ValidationError):
    flash(e.message, "warning")
    return redirect(request.referrer or url_for("home_page"))


@error_handling_bp.app_errorhandler(DuplicateError)
def handle_duplicate_error(e: DuplicateError):
    flash(e.message, "error")
    return redirect(request.referrer or url_for("home_page"))


@error_handling_bp.app_errorhandler(WrongFieldError)
def handle_wrong_field_error(e: WrongFieldError):
    flash(e.message, "warning")
    return redirect(request.referrer or url_for("home_page"))
