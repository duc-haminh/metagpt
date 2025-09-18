# qr_generator.py
import qrcode
from PIL import Image, ImageTk
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox


class QRGenerator:
    """Handles QR code generation and saving functionality."""
    
    def __init__(self):
        self.qr_code = None
        self.last_generated = None
    
    def generate(self, text, size=10, color='black', error_correction='M'):
        """
        Generate QR code from input text.
        
        Args:
            text (str): Text to encode in QR code
            size (int): Size of QR code (1-40)
            color (str): Color of QR code (name or hex)
            error_correction (str): Error correction level (L, M, Q, H)
            
        Returns:
            PIL.Image: Generated QR code image
        """
        if not text:
            raise ValueError("Input text cannot be empty")
            
        # Map error correction levels to qrcode constants
        error_map = {
            'L': qrcode.constants.ERROR_CORRECT_L,
            'M': qrcode.constants.ERROR_CORRECT_M,
            'Q': qrcode.constants.ERROR_CORRECT_Q,
            'H': qrcode.constants.ERROR_CORRECT_H
        }
        
        qr = qrcode.QRCode(
            version=size,
            error_correction=error_map.get(error_correction, qrcode.constants.ERROR_CORRECT_M),
            box_size=10,
            border=4,
        )
        
        qr.add_data(text)
        qr.make(fit=True)
        
        self.qr_code = qr.make_image(fill_color=color, back_color="white")
        self.last_generated = datetime.now()
        
        return self.qr_code
    
    def save(self, filename, format='PNG'):
        """
        Save generated QR code to file.
        
        Args:
            filename (str): Path to save file
            format (str): Image format (PNG, JPG, SVG)
            
        Raises:
            ValueError: If no QR code has been generated yet
            IOError: If file cannot be saved
        """
        if not self.qr_code:
            raise ValueError("No QR code generated yet")
            
        supported_formats = ['PNG', 'JPG', 'JPEG']
        if format.upper() not in supported_formats:
            raise ValueError(f"Unsupported format. Supported formats: {', '.join(supported_formats)}")
            
        try:
            self.qr_code.save(filename, format=format.upper())
        except Exception as e:
            raise IOError(f"Failed to save file: {str(e)}")


class GUIInterface:
    """Provides a simple GUI for QR code generation."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QR Code Generator")
        
        self.qr_generator = QRGenerator()
        self.setup_ui()
    
    def setup_ui(self):
        """Create and arrange all GUI components."""
        # Input frame
        input_frame = tk.Frame(self.root, padx=10, pady=10)
        input_frame.pack(fill=tk.X)
        
        tk.Label(input_frame, text="Enter Text:").pack(anchor=tk.W)
        self.text_input = tk.Text(input_frame, height=3, width=40)
        self.text_input.pack(fill=tk.X)
        
        # Button frame
        button_frame = tk.Frame(self.root, padx=10, pady=5)
        button_frame.pack(fill=tk.X)
        
        generate_btn = tk.Button(button_frame, text="Generate QR Code", command=self.handle_generate)
        generate_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = tk.Button(button_frame, text="Save QR Code", command=self.handle_save)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        # Preview area
        self.preview_area = tk.Label(self.root)
        self.preview_area.pack(pady=10)
        
        # Status bar
        self.status = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(fill=tk.X)
    
    def handle_generate(self):
        """Handle QR code generation button click."""
        text = self.text_input.get("1.0", tk.END).strip()
        
        if not text:
            self.show_error("Input cannot be empty")
            return
        
        try:
            qr_image = self.qr_generator.generate(text)
            
            # Convert to Tkinter-compatible format and display
            tk_image = ImageTk.PhotoImage(qr_image)
            self.preview_area.config(image=tk_image)
            self.preview_area.image = tk_image  # Keep reference
            
            self.status.config(text="QR Code generated successfully")
        except Exception as e:
            self.show_error(str(e))
    
    def handle_save(self):
        """Handle save button click."""
        if not self.qr_generator.qr_code:
            self.show_error("Generate a QR code first")
            return
            
        filetypes = [
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg;*.jpeg"),
        ]
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=filetypes,
            title="Save QR Code"
        )
        
        if not filename:
            return  # User cancelled
            
        try:
            format = filename.split('.')[-1].upper()
            self.qr_generator.save(filename, format)
            self.status.config(text=f"QR Code saved to {filename}")
        except Exception as e:
            self.show_error(str(e))
    
    def show_error(self, message):
        """Display error message to user."""
        messagebox.showerror("Error", message)
        self.status.config(text=f"Error: {message}")
    
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


if __name__ == "__main__":
    app = GUIInterface()
    app.run()