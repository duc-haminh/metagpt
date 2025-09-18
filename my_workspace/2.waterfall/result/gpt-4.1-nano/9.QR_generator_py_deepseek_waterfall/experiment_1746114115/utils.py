from PIL import Image

def load_image(path):
    try:
        img = Image.open(path)
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        return img
    except Exception as e:
        print(f"Error loading image {path}: {e}")
        return None

def save_image(image, filename, format):
    try:
        image.save(filename, format=format)
    except Exception as e:
        print(f"Error saving image {filename}: {e}")