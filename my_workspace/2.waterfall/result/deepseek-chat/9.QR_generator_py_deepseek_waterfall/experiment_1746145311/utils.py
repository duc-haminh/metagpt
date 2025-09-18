"""
Utility functions for QR Code Generator
"""

from PIL import Image
import os

def validate_file_path(path):
    """Validate if file exists and is accessible"""
    return os.path.exists(path) and os.access(path, os.R_OK)

def hex_to_rgb(hex_color):
    """Convert hex color string to RGB tuple"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def validate_color(hex_color):
    """Validate hex color string"""
    try:
        hex_color = hex_color.lstrip('#')
        if len(hex_color) != 6:
            return False
        int(hex_color, 16)
        return True
    except ValueError:
        return False

def resize_logo(logo, qr_size):
    """Resize logo to appropriate size for QR code"""
    max_size = qr_size // 4
    logo.thumbnail((max_size, max_size), Image.LANCZOS)
    return logo