import argparse
import csv
import os
from qr_generator import QRGeneratorCore, QRDecorator, ImageHandler
from config import DEFAULT_CONFIG, ERROR_CORRECTION_MAP

def main():
    parser = argparse.ArgumentParser(description='QR Code Generator')
    
    # Core arguments
    parser.add_argument('data', help='Data to encode in QR code')
    parser.add_argument('-o', '--output', required=True, help='Output file path')
    
    # Customization arguments
    parser.add_argument('--fg', default=DEFAULT_CONFIG['foreground_color'],
                       help='Foreground color in hex')
    parser.add_argument('--bg', default=DEFAULT_CONFIG['background_color'],
                       help='Background color in hex')
    parser.add_argument('--logo', help='Path to logo image')
    parser.add_argument('-e', '--error-correction', choices=ERROR_CORRECTION_MAP.keys(),
                       default=DEFAULT_CONFIG['error_correction'], help='Error correction level')
    parser.add_argument('-v', '--version', type=int, choices=range(1, 41),
                       default=DEFAULT_CONFIG['version'], help='QR code version')
    parser.add_argument('-b', '--border', type=int, default=DEFAULT_CONFIG['border_size'],
                       help='Border size in modules')
    parser.add_argument('-f', '--format', choices=['png', 'jpeg'], default='png',
                       help='Output file format')
    parser.add_argument('-s', '--size', type=int, help='Output image size in pixels')
    parser.add_argument('--resolution', type=int, choices=range(1, 6), default=1,
                       help='Resolution multiplier (1-5x)')
    
    # Batch processing
    parser.add_argument('--batch', help='CSV file for batch processing')
    
    args = parser.parse_args()

    if args.batch:
        process_batch(args)
    else:
        generate_single_qr(args)

def generate_single_qr(args):
    generator = QRGeneratorCore(
        version=args.version,
        error_correction=ERROR_CORRECTION_MAP[args.error_correction],
        border_size=args.border
    )
    
    decorator = QRDecorator(generator.generate(args.data))
    decorator.apply_colors(args.fg, args.bg)
    
    if args.logo:
        decorator.add_logo(args.logo)
    
    if args.size:
        decorator.resize(args.size)
    
    image_handler = ImageHandler(
        save_format=args.format,
        resolution_multiplier=args.resolution
    )
    
    image_handler.save(decorator.base_image, args.output)

def process_batch(args):
    with open(args.batch, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            try:
                output_path = row.get('output', os.path.join('output', f"{row['data']}.{row.get('format', 'png')}"))
                generator = QRGeneratorCore(
                    version=int(row.get('version', args.version)),
                    error_correction=ERROR_CORRECTION_MAP[row.get('error_correction', args.error_correction)],
                    border_size=int(row.get('border', args.border))
                )
                
                decorator = QRDecorator(generator.generate(row['data']))
                decorator.apply_colors(row.get('fg', args.fg), row.get('bg', args.bg))
                
                if 'logo' in row:
                    decorator.add_logo(row['logo'])
                
                if 'size' in row:
                    decorator.resize(int(row['size']))
                
                image_handler = ImageHandler(
                    save_format=row.get('format', args.format),
                    resolution_multiplier=int(row.get('resolution', args.resolution))
                )
                
                image_handler.save(decorator.base_image, output_path)
            except Exception as e:
                print(f"Error processing row {row}: {str(e)}")

if __name__ == '__main__':
    main()