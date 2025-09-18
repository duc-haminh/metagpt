import qrcode
from PIL import Image, ImageDraw, ImageOps

class QRGeneratorCore:
    def __init__(self, version=1, error_correction=qrcode.constants.ERROR_CORRECT_M, border_size=4):
        self.version = version
        self.error_correction = error_correction
        self.border_size = border_size

    def generate(self, data):
        qr = qrcode.QRCode(
            version=self.version,
            error_correction=self.error_correction,
            box_size=10,
            border=self.border_size,
        )
        qr.add_data(data)
        qr.make(fit=True)
        return qr.make_image(fill_color="black", back_color="white").convert('RGB')

    def apply_settings(self, version, ecl, border):
        self.version = version
        self.error_correction = ecl
        self.border_size = border

class QRDecorator:
    def __init__(self, base_image):
        self.base_image = base_image

    def apply_colors(self, fg_hex, bg_hex):
        fg = self.hex_to_rgb(fg_hex)
        bg = self.hex_to_rgb(bg_hex)
        
        pixels = self.base_image.load()
        for i in range(self.base_image.size[0]):
            for j in range(self.base_image.size[1]):
                if pixels[i, j] == (0, 0, 0):
                    pixels[i, j] = fg
                else:
                    pixels[i, j] = bg

    def add_logo(self, logo_path):
        logo = Image.open(logo_path).convert("RGBA")
        qr_width, qr_height = self.base_image.size
        logo_size = qr_width // 4
        
        logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
        position = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
        
        mask = logo.split()[3].point(lambda i: i > 0 and 255)
        self.base_image.paste(logo, position, mask)

    def resize(self, output_size):
        self.base_image = self.base_image.resize(
            (output_size, output_size), 
            Image.Resampling.LANCZOS
        )

    @staticmethod
    def hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

class ImageHandler:
    def __init__(self, save_format='png', resolution_multiplier=1):
        self.save_format = save_format
        self.resolution_multiplier = resolution_multiplier

    def save(self, image, path):
        if self.resolution_multiplier > 1:
            new_size = (image.size[0] * self.resolution_multiplier,
                       image.size[1] * self.resolution_multiplier)
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        if self.save_format.lower() == 'jpeg':
            image = image.convert('RGB')
        
        image.save(path, self.save_format.upper(), quality=95)

    @staticmethod
    def validate_colors(fg, bg):
        try:
            QRDecorator.hex_to_rgb(fg)
            QRDecorator.hex_to_rgb(bg)
            return True
        except:
            return False