import qrcode.constants

DEFAULT_CONFIG = {
    'version': 1,
    'error_correction': qrcode.constants.ERROR_CORRECT_M,
    'border_size': 4,
    'foreground_color': '#000000',
    'background_color': '#FFFFFF',
    'default_format': 'png',
    'max_logo_size': (200, 200),
    'max_data_length': 5000,
    'history_size': 10
}

ERROR_CORRECTION_MAP = {
    'L': qrcode.constants.ERROR_CORRECT_L,
    'M': qrcode.constants.ERROR_CORRECT_M,
    'Q': qrcode.constants.ERROR_CORRECT_Q,
    'H': qrcode.constants.ERROR_CORRECT_H
}

SUPPORTED_FORMATS = ['png', 'jpeg', 'jpg']