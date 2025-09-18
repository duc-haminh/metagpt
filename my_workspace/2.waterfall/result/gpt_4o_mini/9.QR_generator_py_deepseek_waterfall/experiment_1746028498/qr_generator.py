import qrcode
from PIL import Image

class QRCodeGenerator:
    def generate_qr_code(self, text: str, size: int, color: str, bg_color: str, error_correction: str, border_size: int, logo: str = None) -> Image:
        error_correction_levels = {
            'L': qrcode.constants.ERROR_CORRECT_L,
            'M': qrcode.constants.ERROR_CORRECT_M,
            'Q': qrcode.constants.ERROR_CORRECT_Q,
            'H': qrcode.constants.ERROR_CORRECT_H
        }
        
        qr = qrcode.QRCode(
            version=None,
            error_correction=error_correction_levels[error_correction],
            box_size=size,
            border=border_size,
        )
        qr.add_data(text)
        qr.make(fit=True)

        qr_image = qr.make_image(fill_color=color, back_color=bg_color)

        if logo:
            self.add_logo(qr_image, logo)

        return qr_image

    def add_logo(self, qr_image: Image, logo_path: str):
        logo = Image.open(logo_path)
        logo_size = (qr_image.size[0] // 5, qr_image.size[1] // 5)  # Resize logo to fit in QR code
        logo = logo.resize(logo_size, Image.ANTIALIAS)

        qr_image.paste(logo, ((qr_image.size[0] - logo.size[0]) // 2, (qr_image.size[1] - logo.size[1]) // 2), logo)

    def save_image(self, qr_image: Image, file_path: str):
        qr_image.save(file_path)