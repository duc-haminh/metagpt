"""
Core QR code generation logic
"""

import qrcode
from PIL import Image
from config import *
from utils import hex_to_rgb, resize_logo

class QRGenerator:
    def __init__(self):
        pass

    def generate_qr(self, text, size=DEFAULT_SIZE, fg_color=DEFAULT_FG_COLOR, 
                   bg_color=DEFAULT_BG_COLOR, ec_level=DEFAULT_EC_LEVEL, 
                   version=DEFAULT_VERSION, border=DEFAULT_BORDER):
        """
        Generate QR code with specified parameters
        """
        # Validate inputs
        if not text:
            raise ValueError("QR content cannot be empty")
        if size < 100 or size > 2000:
            raise ValueError("Size must be between 100 and 2000 pixels")
        if version < 1 or version > 40:
            raise ValueError("Version must be between 1 and 40")
        if border < 1 or border > 10:
            raise ValueError("Border must be between 1 and 10")

        # Create QR code
        qr = qrcode.QRCode(
            version=version,
            error_correction=ERROR_CORRECTION_LEVELS.get(ec_level[0], 'M'),
            box_size=10,
            border=border,
        )
        qr.add_data(text)
        qr.make(fit=True)

        # Create image with specified colors
        img = qr.make_image(
            fill_color=hex_to_rgb(fg_color),
            back_color=hex_to_rgb(bg_color)
        ).convert('RGB')

        # Resize to requested dimensions
        img = img.resize((size, size), Image.NEAREST)
        return img

    def add_logo(self, qr_img, logo_path):
        """
        Embed logo in the center of QR code
        """
        try:
            logo = Image.open(logo_path)
            logo = resize_logo(logo, qr_img.size[0])
            
            # Calculate position to center logo
            pos = (
                (qr_img.size[0] - logo.size[0]) // 2,
                (qr_img.size[1] - logo.size[1]) // 2
            )
            
            # Paste logo on QR code
            qr_img.paste(logo, pos)
            return qr_img
        except Exception as e:
            raise ValueError(f"Failed to add logo: {str(e)}")

    def save_image(self, image, path, format='PNG'):
        """
        Save image to specified path in requested format
        """
        if format.upper() not in SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported format. Supported formats: {', '.join(SUPPORTED_FORMATS)}")
        
        try:
            image.save(path, format=format.upper())
        except Exception as e:
            raise ValueError(f"Failed to save image: {str(e)}")