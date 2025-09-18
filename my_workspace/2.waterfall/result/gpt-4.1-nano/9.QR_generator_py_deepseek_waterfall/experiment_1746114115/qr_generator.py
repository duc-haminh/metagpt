import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image
from utils import load_image
import os

class QRCodeGenerator:
    def __init__(self):
        self.error_correction_map = {
            'L': ERROR_CORRECT_L,
            'M': ERROR_CORRECT_M,
            'Q': ERROR_CORRECT_Q,
            'H': ERROR_CORRECT_H
        }

    def generate_qr(self, data, version=None, error_correction='M', box_size=10, border=4,
                    fill_color='black', back_color='white', logo_path=None):
        # Map error correction
        error_correction_level = self.error_correction_map.get(error_correction, ERROR_CORRECT_M)
        qr = qrcode.QRCode(
            version=version,
            error_correction=error_correction_level,
            box_size=box_size,
            border=border
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=fill_color, back_color=back_color).convert('RGB')
        if logo_path:
            img = self.embed_logo(img, logo_path)
        return img

    def embed_logo(self, qr_img, logo_path):
        try:
            logo = load_image(logo_path)
            # Resize logo to fit within QR code
            qr_width, qr_height = qr_img.size
            logo_size = min(qr_width, qr_height) // 4  # Logo takes up to 1/4 of QR code
            logo = logo.resize((logo_size, logo_size), Image.ANTIALIAS)
            # Calculate position
            pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
            qr_img.paste(logo, pos, mask=logo if logo.mode=='RGBA' else None)
        except Exception as e:
            print(f"Error embedding logo: {e}")
        return qr_img