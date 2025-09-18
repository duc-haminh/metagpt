import argparse
import sys
from qr_generator import QRCodeGenerator
from gui import QRCodeGUI
from utils import load_image

def parse_arguments():
    parser = argparse.ArgumentParser(description='QR Code Generator CLI')
    parser.add_argument('--data', type=str, help='Data to encode in QR code')
    parser.add_argument('--version', type=int, choices=range(1, 41), help='QR code version (1-40)')
    parser.add_argument('--error_correction', type=str, choices=['L', 'M', 'Q', 'H'], default='M', help='Error correction level')
    parser.add_argument('--box_size', type=int, default=10, help='Size of each box in pixels')
    parser.add_argument('--border', type=int, default=4, help='Border size in boxes')
    parser.add_argument('--fill_color', type=str, default='black', help='Foreground color')
    parser.add_argument('--back_color', type=str, default='white', help='Background color')
    parser.add_argument('--logo', type=str, help='Path to logo image to embed')
    parser.add_argument('--output', type=str, default='qrcode.png', help='Output filename')
    parser.add_argument('--format', type=str, choices=['PNG', 'JPEG'], default='PNG', help='Image format')
    parser.add_argument('--batch', type=str, help='Path to a file with multiple data entries, one per line')
    args = parser.parse_args()
    return args

def main():
    args = parse_arguments()
    if args.batch:
        # Batch processing
        try:
            with open(args.batch, 'r') as f:
                data_list = [line.strip() for line in f if line.strip()]
        except Exception as e:
            print(f"Error reading batch file: {e}")
            sys.exit(1)
        for idx, data in enumerate(data_list):
            generator = QRCodeGenerator()
            img = generator.generate_qr(
                data=data,
                version=args.version,
                error_correction=args.error_correction,
                box_size=args.box_size,
                border=args.border,
                fill_color=args.fill_color,
                back_color=args.back_color,
                logo_path=args.logo
            )
            filename = f"{args.output.rsplit('.',1)[0]}_{idx+1}.{args.format.lower()}"
            from utils import save_image
            save_image(img, filename, args.format)
            print(f"Saved {filename}")
    elif args.data:
        # Single QR code
        generator = QRCodeGenerator()
        img = generator.generate_qr(
            data=args.data,
            version=args.version,
            error_correction=args.error_correction,
            box_size=args.box_size,
            border=args.border,
            fill_color=args.fill_color,
            back_color=args.back_color,
            logo_path=args.logo
        )
        from utils import save_image
        save_image(img, args.output, args.format)
        print(f"Saved {args.output}")
    else:
        # Launch GUI
        app = QRCodeGUI()
        app.run()

if __name__ == '__main__':
    main()