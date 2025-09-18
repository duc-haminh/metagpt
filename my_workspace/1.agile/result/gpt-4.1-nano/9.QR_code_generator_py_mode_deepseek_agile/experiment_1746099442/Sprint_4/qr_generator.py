# qr_generator.py
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image

class QRGenerator:
    """
    Core class responsible for generating, previewing, and saving QR codes.
    """
    def __init__(self, content, size=300, color='black', error_correction='M', format='PNG'):
        """
        Initialize the QRGenerator with content and customization options.
        :param content: Data to encode in QR code.
        :param size: Size of the QR code image in pixels.
        :param color: Color of the QR code modules.
        :param error_correction: Error correction level ('L', 'M', 'Q', 'H').
        :param format: Image format for saving ('PNG', 'JPEG', etc.).
        """
        self.content = content
        self.size = size
        self.color = color
        self.error_correction = error_correction
        self.format = format.upper()
        self._qr = None  # Internal QRCode object

    def generate(self):
        """
        Generate the QR code image based on current settings.
        """
        # Map error correction level
        error_correction_map = {
            'L': ERROR_CORRECT_L,
            'M': ERROR_CORRECT_M,
            'Q': ERROR_CORRECT_Q,
            'H': ERROR_CORRECT_H
        }
        error_correction_level = error_correction_map.get(self.error_correction.upper(), ERROR_CORRECT_M)

        # Create QRCode object with specified error correction
        qr = qrcode.QRCode(
            version=1,
            error_correction=error_correction_level,
            box_size=10,
            border=4
        )
        qr.add_data(self.content)
        qr.make(fit=True)

        # Generate the QR code image
        img = qr.make_image(fill_color=self.color, back_color="white").convert('RGB')

        # Resize image to desired size
        img = img.resize((self.size, self.size), Image.ANTIALIAS)

        self._qr = img
        return img

    def save(self, file_path, format=None):
        """
        Save the generated QR code image to a file.
        :param file_path: Path to save the image.
        :param format: Image format (overrides default if provided).
        """
        if self._qr is None:
            # Generate if not already generated
            self.generate()

        save_format = format.upper() if format else self.format

        # Save the image
        try:
            self._qr.save(file_path, format=save_format)
        except Exception as e:
            raise IOError(f"Failed to save QR code image: {e}")

    def preview(self):
        """
        Return the generated QR code image for preview.
        """
        if self._qr is None:
            self.generate()
        return self._qr