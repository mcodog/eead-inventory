"""
Input validation utilities
"""


def validate_positive_integer(value: str, field_name: str = "Value") -> tuple[bool, str, int]:
    """
    Validate that a string is a positive integer
    Returns: (is_valid, error_message, parsed_value)
    """
    try:
        num = int(value)
        if num < 0:
            return False, f"{field_name} must be a positive number", 0
        return True, "", num
    except ValueError:
        return False, f"{field_name} must be a valid number", 0


def validate_not_empty(value: str, field_name: str = "Field") -> tuple[bool, str]:
    """
    Validate that a string is not empty
    Returns: (is_valid, error_message)
    """
    if not value or not value.strip():
        return False, f"{field_name} cannot be empty"
    return True, ""


def validate_quantity_available(requested: int, available: int) -> tuple[bool, str]:
    """
    Validate that requested quantity does not exceed available quantity
    Returns: (is_valid, error_message)
    """
    if requested > available:
        return False, f"Requested quantity ({requested}) exceeds available quantity ({available})"
    return True, ""
