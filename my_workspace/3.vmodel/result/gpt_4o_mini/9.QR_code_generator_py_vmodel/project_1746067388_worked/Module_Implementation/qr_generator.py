# qr_generator.py

import qrcode
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox

class QRCodeGenerator:
    def __init__(self):
        self.text = ""
        self.size = 200
        self.foreground_color = "black"
        self.background_color = "white"
        self.error_correction_level = qrcode.constants.ERROR_CORRECT_L

    def generate_qr_code(self):
        qr = qrcode.QRCode(
            version=1,
            error_correction=self.error_correction_level,
            box_size=10,
            border=4,
        )
        qr.add_data(self.text)
        qr.make(fit=True)
        img = qr.make_image(fill_color=self.foreground_color, back_color=self.background_color)
        img = img.resize((self.size, self.size), Image.Resampling.LANCZOS)
        return img

class UserInterface:
    def __init__(self, master):
        self.master = master
        self.master.title("QR Code Generator")
        self.qr_generator = QRCodeGenerator()

        # Input for QR code text
        self.text_label = tk.Label(master, text="Enter text for QR Code:")
        self.text_label.pack()
        self.text_entry = tk.Entry(master, width=50)
        self.text_entry.pack()

        # Size selection
        self.size_label = tk.Label(master, text="Select size (200, 300, 400):")
        self.size_label.pack()
        self.size_entry = tk.Entry(master, width=10)
        self.size_entry.pack()
        self.size_entry.insert(0, "200")

        # Color selection
        self.color_button = tk.Button(master, text="Select Foreground Color", command=self.choose_foreground_color)
        self.color_button.pack()
        self.bg_color_button = tk.Button(master, text="Select Background Color", command=self.choose_background_color)
        self.bg_color_button.pack()

        # Error correction level selection
        self.error_correction_label = tk.Label(master, text="Select Error Correction Level:")
        self.error_correction_label.pack()
        self.error_correction_var = tk.StringVar(value="L")
        self.error_correction_options = ["L", "M", "Q", "H"]
        self.error_correction_menu = tk.OptionMenu(master, self.error_correction_var, *self.error_correction_options)
        self.error_correction_menu.pack()

        # Generate and save buttons
        self.generate_button = tk.Button(master, text="Generate QR Code", command=self.generate_qr_code)
        self.generate_button.pack()
        self.save_button = tk.Button(master, text="Save QR Code", command=self.save_qr_code)
        self.save_button.pack()

        # Preview area
        self.preview_label = tk.Label(master, text="Preview:")
        self.preview_label.pack()
        self.preview_canvas = tk.Canvas(master, width=300, height=300, bg="white")
        self.preview_canvas.pack()

    def choose_foreground_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.qr_generator.foreground_color = color

    def choose_background_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.qr_generator.background_color = color

    def generate_qr_code(self):
        self.qr_generator.text = self.text_entry.get()
        try:
            self.qr_generator.size = int(self.size_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Size", "Please enter a valid size.")
            return

        error_correction = self.error_correction_var.get()
        if error_correction == "L":
            self.qr_generator.error_correction_level = qrcode.constants.ERROR_CORRECT_L
        elif error_correction == "M":
            self.qr_generator.error_correction_level = qrcode.constants.ERROR_CORRECT_M
        elif error_correction == "Q":
            self.qr_generator.error_correction_level = qrcode.constants.ERROR_CORRECT_Q
        elif error_correction == "H":
            self.qr_generator.error_correction_level = qrcode.constants.ERROR_CORRECT_H

        qr_image = self.qr_generator.generate_qr_code()
        self.update_preview(qr_image)

    def update_preview(self, qr_image):
        self.preview_canvas.delete("all")
        qr_image.thumbnail((300, 300), Image.Resampling.LANCZOS)
        self.preview_image = ImageTk.PhotoImage(qr_image)
        self.preview_canvas.create_image(150, 150, image=self.preview_image)

    def save_qr_code(self):
        qr_image = self.qr_generator.generate_qr_code()
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("JPG files", "*.jpg")])
        if file_path:
            qr_image.save(file_path)

if __name__ == "__main__":
    root = tk.Tk()
    app = UserInterface(root)
    root.mainloop()