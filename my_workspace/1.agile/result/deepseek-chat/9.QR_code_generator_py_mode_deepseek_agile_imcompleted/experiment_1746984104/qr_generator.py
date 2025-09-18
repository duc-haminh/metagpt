# qr_generator.py
import qrcode
from PIL import Image

class QRGenerator:
    """
    A class to generate and save QR codes with basic customization options.
    """
    
    def __init__(self):
        self.qr = None
        self.image = None
    
    def generate(self, data, size=10, fill_color="black", back_color="white", error_correction="L"):
        """
        Generate a QR code from input text with specified customization options.
        
        Args:
            data (str): The text/data to encode in the QR code
            size (int): Controls the size of the QR code (1-40)
            fill_color (str): Color of the QR code (name or hex value)
            back_color (str): Background color (name or hex value)
            error_correction (str): Error correction level (L, M, Q, H)
            
        Returns:
            PIL.Image: The generated QR code image
        """
        # Validate and convert error correction level
        error_map = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H
        }
        error_level = error_map.get(error_correction.upper(), qrcode.constants.ERROR_CORRECT_L)
        
        # Create QR code instance with specified parameters
        self.qr = qrcode.QRCode(
            version=1,
            error_correction=error_level,
            box_size=size,
            border=4,
        )
        
        # Add data to the QR code
        self.qr.add_data(data)
        self.qr.make(fit=True)
        
        # Create image with specified colors
        self.image = self.qr.make_image(fill_color=fill_color, back_color=back_color)
        return self.image
    
    def save(self, file_path, file_format="PNG"):
        """
        Save the generated QR code to a file.
        
        Args:
            file_path (str): Path to save the file
            file_format (str): Image format (PNG, JPG, etc.)
            
        Raises:
            ValueError: If no QR code has been generated yet
            IOError: If there are issues saving the file
        """
        if self.image is None:
            raise ValueError("No QR code generated. Call generate() first.")
        
        # Convert to uppercase and handle JPEG alias
        file_format = file_format.upper()
        if file_format == "JPG":
            file_format = "JPEG"
            
        self.image.save(file_path, format=file_format)
    
    def preview(self):
        """
        Display a preview of the generated QR code.
        
        Raises:
            ValueError: If no QR code has been generated yet
        """
        if self.image is None:
            raise ValueError("No QR code generated. Call generate() first.")
        self.image.show()