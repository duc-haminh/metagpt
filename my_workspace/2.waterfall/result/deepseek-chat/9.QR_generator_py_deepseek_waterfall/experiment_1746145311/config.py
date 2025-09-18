"""
Application configuration and constants
"""

# Error correction levels
ERROR_CORRECTION_LEVELS = {
    'L': 'L',  # 7%
    'M': 'M',  # 15%
    'Q': 'Q',  # 25%
    'H': 'H'   # 30%
}

# Default values
DEFAULT_SIZE = 300
DEFAULT_FG_COLOR = '#000000'
DEFAULT_BG_COLOR = '#FFFFFF'
DEFAULT_EC_LEVEL = 'M'
DEFAULT_BORDER = 4
DEFAULT_VERSION = 1

# Supported image formats
SUPPORTED_FORMATS = ['PNG', 'JPEG']

# GUI constants
MAIN_WINDOW_SIZE = '800x600'
PREVIEW_SIZE = (400, 400)