import json
import os
from config import DEFAULT_CONFIG

def load_config():
    config_path = os.path.expanduser('~/.qrgenerator.conf')
    try:
        with open(config_path, 'r') as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    except FileNotFoundError:
        return DEFAULT_CONFIG

def save_config(config):
    config_path = os.path.expanduser('~/.qrgenerator.conf')
    with open(config_path, 'w') as f:
        json.dump(config, f)

def validate_hex_color(hex_color):
    try:
        if len(hex_color) not in (6, 7):
            return False
        int(hex_color.lstrip('#'), 16)
        return True
    except:
        return False

def get_available_versions(data):
    for version in range(1, 41):
        try:
            qrcode.QRCode(version=version).add_data(data).make()
            return version
        except qrcode.exceptions.DataOverflowError:
            continue
    return 40