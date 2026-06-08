from app.utils.exceptions import ValidationException


def require_fields(data, fields):
    if not isinstance(data, dict):
        raise ValidationException("Invalid JSON payload")
    missing = [field for field in fields if not data.get(field)]
    if missing:
        raise ValidationException(f"Missing fields: {', '.join(missing)}")
