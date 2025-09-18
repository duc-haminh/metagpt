"""
GUI interface for QR Code Generator using Tkinter
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from qr_generator import QRGenerator
from config import *
from utils import validate_color, validate_file_path

class GUIApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Code Generator")
        self.root.geometry(MAIN_WINDOW_SIZE)
        self.root.resizable(False, False)
        
        self.qr_generator = QRGenerator()
        self.current_qr_image = None
        self.logo_path = None
        
        # Setup UI
        self.setup_ui()
        
        # Initialize state
        self.update_save_button_state(False)

    def setup_ui(self):
        """Initialize all UI components"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Input panel (left)
        input_frame = ttk.LabelFrame(main_frame, text="QR Code Settings", padding="10")
        input_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        # Preview panel (right)
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding="10")
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Input panel widgets
        self.setup_input_panel(input_frame)
        
        # Preview panel widgets
        self.setup_preview_panel(preview_frame)
        
        # Action buttons
        self.setup_action_buttons(main_frame)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X)

    def setup_input_panel(self, parent):
        """Create all input controls"""
        # Text input
        ttk.Label(parent, text="QR Content:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.text_input = tk.Text(parent, height=5, width=30, wrap=tk.WORD)
        self.text_input.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        # Size control
        ttk.Label(parent, text="Size (pixels):").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.size_var = tk.IntVar(value=DEFAULT_SIZE)
        self.size_spin = ttk.Spinbox(parent, from_=100, to=2000, increment=10, 
                                   textvariable=self.size_var, width=10)
        self.size_spin.grid(row=2, column=1, sticky=tk.W, pady=(0, 10))
        
        # Error correction
        ttk.Label(parent, text="Error Correction:").grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        self.ec_var = tk.StringVar(value=DEFAULT_EC_LEVEL)
        self.ec_dropdown = ttk.Combobox(parent, textvariable=self.ec_var, 
                                      values=list(ERROR_CORRECTION_LEVELS.keys()), 
                                      state='readonly', width=8)
        self.ec_dropdown.grid(row=3, column=1, sticky=tk.W, pady=(0, 10))
        
        # Colors
        ttk.Label(parent, text="Colors:").grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        ttk.Label(parent, text="Foreground:").grid(row=5, column=0, sticky=tk.W, pady=(0, 5))
        self.fg_var = tk.StringVar(value=DEFAULT_FG_COLOR)
        self.fg_entry = ttk.Entry(parent, textvariable=self.fg_var, width=10)
        self.fg_entry.grid(row=5, column=1, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(parent, text="Background:").grid(row=6, column=0, sticky=tk.W, pady=(0, 10))
        self.bg_var = tk.StringVar(value=DEFAULT_BG_COLOR)
        self.bg_entry = ttk.Entry(parent, textvariable=self.bg_var, width=10)
        self.bg_entry.grid(row=6, column=1, sticky=tk.W, pady=(0, 10))
        
        # Border
        ttk.Label(parent, text="Border Size:").grid(row=7, column=0, sticky=tk.W, pady=(0, 5))
        self.border_var = tk.IntVar(value=DEFAULT_BORDER)
        self.border_spin = ttk.Spinbox(parent, from_=1, to=10, 
                                      textvariable=self.border_var, width=5)
        self.border_spin.grid(row=7, column=1, sticky=tk.W, pady=(0, 10))
        
        # Version
        ttk.Label(parent, text="QR Version (1-40):").grid(row=8, column=0, sticky=tk.W, pady=(0, 5))
        self.version_var = tk.IntVar(value=DEFAULT_VERSION)
        self.version_spin = ttk.Spinbox(parent, from_=1, to=40, 
                                      textvariable=self.version_var, width=5)
        self.version_spin.grid(row=8, column=1, sticky=tk.W, pady=(0, 10))
        
        # Logo
        ttk.Label(parent, text="Add Logo:").grid(row=9, column=0, sticky=tk.W, pady=(0, 5))
        self.logo_btn = ttk.Button(parent, text="Browse...", command=self.handle_logo_select)
        self.logo_btn.grid(row=9, column=1, sticky=tk.W, pady=(0, 10))
        self.logo_label = ttk.Label(parent, text="No logo selected", foreground="gray")
        self.logo_label.grid(row=10, column=0, columnspan=2, sticky=tk.W)

    def setup_preview_panel(self, parent):
        """Create preview area"""
        self.preview_label = ttk.Label(parent, text="QR Code Preview", 
                                     font=('Arial', 12), foreground="gray")
        self.preview_label.pack(expand=True)
        
        self.preview_canvas = tk.Canvas(parent, width=PREVIEW_SIZE[0], height=PREVIEW_SIZE[1], 
                                      bg='white', highlightthickness=1, highlightbackground="gray")
        self.preview_canvas.pack(expand=True)

    def setup_action_buttons(self, parent):
        """Create action buttons"""
        btn_frame = ttk.Frame(parent)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.generate_btn = ttk.Button(btn_frame, text="Generate QR Code", 
                                      command=self.handle_generate)
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = ttk.Button(btn_frame, text="Save As...", 
                                 command=self.handle_save, state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        self.clear_btn = ttk.Button(btn_frame, text="Clear All", 
                                  command=self.handle_clear)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

    def handle_generate(self):
        """Handle generate button click"""
        try:
            # Get input values
            text = self.text_input.get("1.0", tk.END).strip()
            if not text:
                raise ValueError("QR content cannot be empty")
            
            size = self.size_var.get()
            fg_color = self.fg_var.get()
            bg_color = self.bg_var.get()
            ec_level = self.ec_var.get()
            version = self.version_var.get()
            border = self.border_var.get()
            
            # Validate colors
            if not validate_color(fg_color):
                raise ValueError("Invalid foreground color")
            if not validate_color(bg_color):
                raise ValueError("Invalid background color")
            
            # Generate QR code
            qr_img = self.qr_generator.generate_qr(
                text=text,
                size=size,
                fg_color=fg_color,
                bg_color=bg_color,
                ec_level=ec_level,
                version=version,
                border=border
            )
            
            # Add logo if specified
            if self.logo_path:
                try:
                    qr_img = self.qr_generator.add_logo(qr_img, self.logo_path)
                except Exception as e:
                    self.show_status(f"Warning: {str(e)}", is_error=True)
            
            # Update preview
            self.current_qr_image = qr_img
            self.update_preview(qr_img)
            self.update_save_button_state(True)
            self.show_status("QR code generated successfully")
            
        except Exception as e:
            self.show_status(f"Error: {str(e)}", is_error=True)
            messagebox.showerror("Generation Error", str(e))

    def handle_save(self):
        """Handle save button click"""
        if not self.current_qr_image:
            return
            
        file_types = [
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg *.jpeg"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=file_types,
            title="Save QR Code As"
        )
        
        if file_path:
            try:
                format = 'PNG' if file_path.lower().endswith('.png') else 'JPEG'
                self.qr_generator.save_image(self.current_qr_image, file_path, format)
                self.show_status(f"QR code saved successfully to {file_path}")
            except Exception as e:
                self.show_status(f"Error saving file: {str(e)}", is_error=True)
                messagebox.showerror("Save Error", str(e))

    def handle_clear(self):
        """Handle clear button click"""
        self.text_input.delete("1.0", tk.END)
        self.size_var.set(DEFAULT_SIZE)
        self.fg_var.set(DEFAULT_FG_COLOR)
        self.bg_var.set(DEFAULT_BG_COLOR)
        self.ec_var.set(DEFAULT_EC_LEVEL)
        self.border_var.set(DEFAULT_BORDER)
        self.version_var.set(DEFAULT_VERSION)
        self.logo_path = None
        self.logo_label.config(text="No logo selected", foreground="gray")
        self.clear_preview()
        self.update_save_button_state(False)
        self.show_status("All inputs cleared")

    def handle_logo_select(self):
        """Handle logo file selection"""
        file_types = [
            ("Image files", "*.png *.jpg *.jpeg"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(filetypes=file_types)
        if file_path:
            if validate_file_path(file_path):
                self.logo_path = file_path
                self.logo_label.config(text=file_path.split('/')[-1], foreground="black")
                self.show_status(f"Logo selected: {file_path}")
            else:
                self.show_status("Error: Cannot access selected file", is_error=True)

    def update_preview(self, image):
        """Update preview canvas with generated QR code"""
        self.preview_canvas.delete("all")
        
        # Resize image to fit preview while maintaining aspect ratio
        img_width, img_height = image.size
        ratio = min(PREVIEW_SIZE[0]/img_width, PREVIEW_SIZE[1]/img_height)
        new_size = (int(img_width * ratio), int(img_height * ratio))
        resized_img = image.resize(new_size, Image.LANCZOS)
        
        # Convert to PhotoImage and display
        self.preview_img = ImageTk.PhotoImage(resized_img)
        self.preview_canvas.create_image(
            PREVIEW_SIZE[0]//2, PREVIEW_SIZE[1]//2,
            image=self.preview_img
        )
        self.preview_label.pack_forget()

    def clear_preview(self):
        """Clear the preview area"""
        self.preview_canvas.delete("all")
        self.preview_label.pack(expand=True)
        self.current_qr_image = None

    def update_save_button_state(self, enabled):
        """Enable or disable save button"""
        state = tk.NORMAL if enabled else tk.DISABLED
        self.save_btn.config(state=state)

    def show_status(self, message, is_error=False):
        """Update status bar"""
        self.status_var.set(message)
        if is_error:
            self.root.after(5000, lambda: self.status_var.set("Ready"))

    def run(self):
        """Run the application"""
        self.root.mainloop()