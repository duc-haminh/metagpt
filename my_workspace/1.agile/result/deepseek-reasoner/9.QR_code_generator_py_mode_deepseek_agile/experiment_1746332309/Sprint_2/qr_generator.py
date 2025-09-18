# qr_generator.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import qrcode
import re
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image, ImageTk

class QRGenerator:
    @staticmethod
    def generate(data, error_correction=ERROR_CORRECT_L, size=10, fg_color="black", bg_color="white"):
        """Generate QR code as PIL Image"""
        qr = qrcode.QRCode(
            version=None,
            error_correction=error_correction,
            box_size=size,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        return qr.make_image(fill_color=fg_color, back_color=bg_color)

    @staticmethod
    def save(image, filename, format):
        """Save image to specified format"""
        image.save(filename, format)

class GUIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QR Code Generator")
        self.geometry("500x700")
        self.qr_image = None
        self.create_widgets()
        self.style = ttk.Style()
        self.style.configure("Error.TEntry", foreground="red")

    def create_widgets(self):
        """Create GUI components"""
        # Input Section
        ttk.Label(self, text="Enter Text/URL:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.data_entry = ttk.Entry(self, width=40)
        self.data_entry.grid(row=0, column=1, columnspan=3, padx=10, pady=5)

        # Error Correction
        ttk.Label(self, text="Error Correction:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.ec_var = tk.StringVar(value="L")
        ec_options = [("L", ERROR_CORRECT_L), ("M", ERROR_CORRECT_M), 
                     ("Q", ERROR_CORRECT_Q), ("H", ERROR_CORRECT_H)]
        for i, (text, ec) in enumerate(ec_options):
            ttk.Radiobutton(self, text=text, variable=self.ec_var, value=text).grid(
                row=1, column=i+1, padx=5, pady=5, sticky="w")

        # Size Control
        ttk.Label(self, text="Module Size:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.size_var = tk.IntVar(value=10)
        ttk.Spinbox(self, from_=1, to=20, textvariable=self.size_var, width=5).grid(
            row=2, column=1, padx=10, pady=5, sticky="w")

        # Color Controls
        ttk.Label(self, text="Colors:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        ttk.Label(self, text="Foreground:").grid(row=3, column=1, padx=5, pady=5)
        self.fg_var = tk.StringVar(value="black")
        ttk.Entry(self, textvariable=self.fg_var, width=7).grid(row=3, column=2, padx=5, pady=5)
        ttk.Label(self, text="Background:").grid(row=3, column=3, padx=5, pady=5)
        self.bg_var = tk.StringVar(value="white")
        ttk.Entry(self, textvariable=self.bg_var, width=7).grid(row=3, column=4, padx=5, pady=5)

        # Generate Button
        ttk.Button(self, text="Generate QR Code", command=self.handle_generate).grid(
            row=4, column=0, columnspan=5, pady=10)

        # Preview Area
        self.preview_label = ttk.Label(self)
        self.preview_label.grid(row=5, column=0, columnspan=5, padx=10, pady=10)

        # Save Button
        self.save_btn = ttk.Button(self, text="Save QR Code", state="disabled", command=self.handle_save)
        self.save_btn.grid(row=6, column=0, columnspan=5, pady=10)

    def handle_generate(self):
        """Handle QR code generation"""
        data = self.data_entry.get().strip()
        
        if not data:
            messagebox.showerror("Error", "Input cannot be empty")
            return

        # Basic URL validation
        if data.lower().startswith(("http://", "https://")):
            if not re.match(r"^https?://\S+", data):
                messagebox.showerror("Error", "Invalid URL format")
                return

        try:
            self.qr_image = QRGenerator.generate(
                data=data,
                error_correction=getattr(ERROR_CORRECT, self.ec_var.get()),
                size=self.size_var.get(),
                fg_color=self.fg_var.get(),
                bg_color=self.bg_var.get()
            )
            self.update_preview()
            self.save_btn.config(state="normal")
        except Exception as e:
            messagebox.showerror("Generation Error", str(e))

    def update_preview(self):
        """Update preview pane with scaled QR code"""
        preview_img = self.qr_image.resize((300, 300), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(preview_img)
        self.preview_label.config(image=photo)
        self.preview_label.image = photo  # Keep reference

    def handle_save(self):
        """Handle file saving"""
        if not self.qr_image:
            return

        file_types = [("PNG Image", "*.png"), ("JPEG Image", "*.jpg")]
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=file_types,
            title="Save QR Code"
        )

        if file_path:
            try:
                file_format = "PNG" if file_path.lower().endswith(".png") else "JPEG"
                QRGenerator.save(self.qr_image, file_path, file_format)
                messagebox.showinfo("Success", "QR code saved successfully")
            except Exception as e:
                messagebox.showerror("Save Error", str(e))

if __name__ == "__main__":
    app = GUIApp()
    app.mainloop()