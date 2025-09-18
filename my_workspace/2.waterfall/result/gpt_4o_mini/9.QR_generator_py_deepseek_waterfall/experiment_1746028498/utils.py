# Utility functions can be defined here if needed
def validate_color(color: str) -> bool:
    # Simple color validation (could be expanded)
    return isinstance(color, str) and len(color) > 0