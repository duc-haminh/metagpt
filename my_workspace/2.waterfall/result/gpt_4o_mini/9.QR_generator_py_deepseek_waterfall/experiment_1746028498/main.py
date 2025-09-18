import argparse
from gui import QRCodeGUI
from qr_generator import QRCodeGenerator

def main():
    parser = argparse.ArgumentParser(description='QR Code Generator CLI')
    parser.add_argument('--text', type=str, help='Text to encode in QR code')
    parser.add_argument('--size', type=int, default=10, help='Size of the QR code')
    parser.add_argument('--color', type=str, default='black', help='Foreground color of the QR code')
    parser.add_argument('--bg_color', type=str, default='white', help='Background color of the QR code')
    parser.add_argument('--error_correction', type=str, choices=['L', 'M', 'Q', 'H'], default='L', help='Error correction level')
    parser.add_argument('--border_size', type=int, default=4, help='Border size of the QR code')
    parser.add_argument('--logo', type=str, help='Path to logo image (optional)')
    parser.add_argument('--output', type=str, default='output.png', help='Output file name')
    
    args = parser.parse_args()

    if args.text:
        qr_generator = QRCodeGenerator()
        qr_image = qr_generator.generate_qr_code(
            text=args.text,
            size=args.size,
            color=args.color,
            bg_color=args.bg_color,
            error_correction=args.error_correction,
            border_size=args.border_size,
            logo=args.logo
        )
        qr_generator.save_image(qr_image, args.output)
        print(f'QR Code saved as {args.output}')
    else:
        # Launch GUI if no text is provided
        QRCodeGUI().run()

if __name__ == '__main__':
    main()