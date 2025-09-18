# qr_generator.py

import qrcode
from PIL import Image

class QRGenerator:
    def generate(self, text: str, size: int = 290, error_correction: str = 'L') -> Image:
        """
        Generate a QR code image from the given text.

        :param text: The text to encode in the QR code.
        :param size: The size of the QR code image (default is 290x290).
        :param error_correction: Error correction level ('L', 'M', 'Q', 'H').
        :return: A PIL Image object of the generated QR code.
        """
        # Validate input text
        if not text:
            raise ValueError("Input text cannot be empty.")

        # Set error correction level
        error_correction_levels = {
            'L': qrcode.constants.ERROR_CORRECT_L,
            'M': qrcode.constants.ERROR_CORRECT_M,
            'Q': qrcode.constants.ERROR_CORRECT_Q,
            'H': qrcode.constants.ERROR_CORRECT_H
        }
        error_correction_level = error_correction_levels.get(error_correction.upper(), qrcode.constants.ERROR_CORRECT_L)

        # Create QR code instance
        qr = qrcode.QRCode(
            version=None,  # Auto version
            error_correction=error_correction_level,
            box_size=10,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)

        # Create an image from the QR Code instance
        img = qr.make_image(fill_color="black", back_color="white")
        img = img.resize((size, size), Image.ANTIALIAS)  # Resize image to specified size
        return img

    def save(self, image: Image, format: str, filename: str) -> None:
        """
        Save the QR code image to a file.

        :param image: The PIL Image object to save.
        :param format: The format to save the image in (e.g., 'PNG', 'JPEG').
        :param filename: The filename to save the image as.
        """
        try:
            image.save(filename, format=format)
        except Exception as e:
            raise IOError(f"Failed to save image: {e}")

    def preview(self, image: Image) -> None:
        """
        Display the QR code image for preview.

        :param image: The PIL Image object to display.
        """
        image.show()

# Example usage (for testing purposes)
if __name__ == "__main__":
    qr_gen = QRGenerator()
    try:
        qr_image = qr_gen.generate("Hello, World!", size=300, error_correction='H')
        qr_gen.preview(qr_image)
        qr_gen.save(qr_image, format='PNG', filename='qrcode.png')
    except Exception as e:
        print(f"Error: {e}")