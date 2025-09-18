# qr_code_generator.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from PIL import Image, ImageTk
import qrcode
import qrcode.image.svg
import csv
import concurrent.futures
import os
import threading
import platform

class QRCodeGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("QR Code Generator")
        self.setup_ui()
        self.preview_update_id = None
        self.batch_thread = None
        
        # Initialize default values
        self.fg_color = "#000000"
        self.bg_color = "#FFFFFF"
        self.error_correction = "M"
        self.qr_size = 300
        
        # Setup validation
        self.validation_errors = []

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Input Section
        input_frame = ttk.LabelFrame(main_frame, text="QR Code Settings", padding=10)
        input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(input_frame, text="Data:").grid(row=0, column=0, sticky=tk.W)
        self.data_entry = ttk.Entry(input_frame, width=40)
        self.data_entry.grid(row=0, column=1, columnspan=3, sticky=tk.EW, padx=5)
        self.data_entry.bind("<KeyRelease>", self.schedule_preview_update)

        ttk.Label(input_frame, text="Size:").grid(row=1, column=0, sticky=tk.W)
        self.size_scale = ttk.Scale(input_frame, from_=200, to=1000, command=self.on_size_change)
        self.size_scale.set(300)
        self.size_scale.grid(row=1, column=1, sticky=tk.EW, padx=5)
        self.size_label = ttk.Label(input_frame, text="300px")
        self.size_label.grid(row=1, column=2, padx=5)

        ttk.Label(input_frame, text="FG Color:").grid(row=2, column=0, sticky=tk.W)
        self.fg_btn = ttk.Button(input_frame, text="Choose", command=self.choose_fg_color)
        self.fg_btn.grid(row=2, column=1, padx=5, sticky=tk.W)

        ttk.Label(input_frame, text="BG Color:").grid(row=3, column=0, sticky=tk.W)
        self.bg_btn = ttk.Button(input_frame, text="Choose", command=self.choose_bg_color)
        self.bg_btn.grid(row=3, column=1, padx=5, sticky=tk.W)

        ttk.Label(input_frame, text="Error Correction:").grid(row=4, column=0, sticky=tk.W)
        self.ec_var = tk.StringVar()
        self.ec_dropdown = ttk.Combobox(input_frame, textvariable=self.ec_var, 
                                     values=["L (7%)", "M (15%)", "Q (25%)", "H (30%)"])
        self.ec_dropdown.current(1)
        self.ec_dropdown.grid(row=4, column=1, sticky=tk.W, padx=5)
        self.ec_dropdown.bind("<<ComboboxSelected>>", self.schedule_preview_update)

        # Preview Section
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.preview_label = ttk.Label(preview_frame)
        self.preview_label.pack(expand=True)

        # Controls Section
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=5)
        
        self.save_btn = ttk.Button(controls_frame, text="Save QR Code", command=self.save_qr_code)
        self.save_btn.pack(side=tk.RIGHT, padx=5)
        
        self.batch_btn = ttk.Button(controls_frame, text="Batch Generate from CSV", 
                                  command=self.browse_batch_file)
        self.batch_btn.pack(side=tk.RIGHT, padx=5)

        # Status Bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def choose_fg_color(self):
        color = colorchooser.askcolor(title="Choose Foreground Color", initialcolor=self.fg_color)[1]
        if color:
            self.fg_color = color
            self.schedule_preview_update()

    def choose_bg_color(self):
        color = colorchooser.askcolor(title="Choose Background Color", initialcolor=self.bg_color)[1]
        if color:
            self.bg_color = color
            self.schedule_preview_update()

    def on_size_change(self, value):
        self.qr_size = int(float(value))
        self.size_label.config(text=f"{self.qr_size}px")
        self.schedule_preview_update()

    def schedule_preview_update(self, event=None):
        if self.preview_update_id:
            self.root.after_cancel(self.preview_update_id)
        self.preview_update_id = self.root.after(500, self.update_preview)

    def update_preview(self):
        if not self.validate_inputs():
            return
            
        try:
            img = self.generate_qr_code()
            if img:
                img = img.resize((200, 200), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.preview_label.config(image=photo)
                self.preview_label.image = photo
        except Exception as e:
            self.show_error(f"Preview generation failed: {str(e)}")

    def validate_inputs(self):
        self.validation_errors = []
        data = self.data_entry.get()
        
        if not data:
            self.validation_errors.append("Data field cannot be empty")
            
        if len(data) > 500:
            self.validation_errors.append("Data cannot exceed 500 characters")
            
        try:
            Image.new("RGB", (1,1), self.fg_color)
        except:
            self.validation_errors.append("Invalid foreground color")
            
        try:
            Image.new("RGB", (1,1), self.bg_color)
        except:
            self.validation_errors.append("Invalid background color")
            
        if self.validation_errors:
            self.show_error("\n".join(self.validation_errors))
            return False
        return True

    def get_error_correction(self):
        ec_map = {
            "L (7%)": qrcode.constants.ERROR_CORRECT_L,
            "M (15%)": qrcode.constants.ERROR_CORRECT_M,
            "Q (25%)": qrcode.constants.ERROR_CORRECT_Q,
            "H (30%)": qrcode.constants.ERROR_CORRECT_H
        }
        return ec_map[self.ec_var.get()]

    def generate_qr_code(self):
        data = self.data_entry.get()
        if not data:
            return None

        try:
            qr = qrcode.QRCode(
                version=None,
                error_correction=self.get_error_correction(),
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color=self.fg_color, back_color=self.bg_color)
            img = img.convert("RGB").resize((self.qr_size, self.qr_size), Image.Resampling.LANCZOS)
            return img
        except Exception as e:
            self.show_error(f"QR Generation Error: {str(e)}")
            return None

    def generate_svg_qr_code(self, filename):
        data = self.data_entry.get()
        if not data:
            return

        factory = qrcode.image.svg.SvgImage
        qr = qrcode.QRCode(
            version=None,
            error_correction=self.get_error_correction(),
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(image_factory=factory, fill_color=self.fg_color, back_color=self.bg_color)
        img.save(filename)

    def save_qr_code(self):
        if not self.validate_inputs():
            return

        filetypes = [
            ("PNG files", "*.png"),
            ("JPEG files", "*.jpg"),
            ("SVG files", "*.svg")
        ]
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=filetypes,
            title="Save QR Code"
        )
        
        if not filename:
            return

        try:
            if filename.lower().endswith(".svg"):
                self.generate_svg_qr_code(filename)
            else:
                img = self.generate_qr_code()
                if img:
                    img.save(filename)
            self.status_bar.config(text=f"Saved successfully: {os.path.basename(filename)}")
        except Exception as e:
            self.show_error(f"Save failed: {str(e)}")

    def browse_batch_file(self):
        filename = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv")]
        )
        if filename:
            self.process_batch(filename)

    def process_batch(self, csv_path):
        try:
            with open(csv_path, newline='') as csvfile:
                reader = csv.DictReader(csvfile)
                if not all(field in reader.fieldnames for field in ['data', 'filename']):
                    raise ValueError("CSV must contain 'data' and 'filename' columns")
                
                rows = list(reader)
                output_dir = filedialog.askdirectory(title="Select Output Directory")
                if not output_dir:
                    return
                
                self.batch_thread = threading.Thread(
                    target=self.run_batch_processing,
                    args=(rows, output_dir)
                )
                self.batch_thread.start()
                
        except Exception as e:
            self.show_error(f"Batch processing error: {str(e)}")

    def run_batch_processing(self, rows, output_dir):
        total = len(rows)
        success = 0
        errors = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() * 2) as executor:
            futures = []
            for row in rows:
                future = executor.submit(
                    self.process_single_qr,
                    row.get('data', ''),
                    os.path.join(output_dir, row.get('filename', '')),
                    row.get('size', self.qr_size),
                    row.get('fg_color', self.fg_color),
                    row.get('bg_color', self.bg_color),
                    row.get('error_correction', self.ec_var.get())
                )
                futures.append(future)

            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    success += 1
                except Exception as e:
                    errors.append(str(e))
                finally:
                    self.update_status(f"Processing... {success+len(errors)}/{total}")

        report = f"Batch complete: {success} succeeded, {len(errors)} failed"
        if errors:
            report += "\nErrors:\n" + "\n".join(errors[:5])
            if len(errors) > 5:
                report += "\n... (truncated)"
        self.status_bar.config(text=report)

    def process_single_qr(self, data, filename, size, fg_color, bg_color, ec_level):
        try:
            # Validate inputs
            size = int(size) if str(size).isdigit() else self.qr_size
            size = max(200, min(1000, size))
            
            ec_map = {
                "L (7%)": qrcode.constants.ERROR_CORRECT_L,
                "M (15%)": qrcode.constants.ERROR_CORRECT_M,
                "Q (25%)": qrcode.constants.ERROR_CORRECT_Q,
                "H (30%)": qrcode.constants.ERROR_CORRECT_H
            }
            ec = ec_map.get(ec_level, qrcode.constants.ERROR_CORRECT_M)
            
            # Generate QR code
            qr = qrcode.QRCode(
                version=None,
                error_correction=ec,
                box_size=10,
                border=4,
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color=fg_color, back_color=bg_color)
            img = img.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)
            img.save(filename)
        except Exception as e:
            raise ValueError(f"{filename}: {str(e)}")

    def update_status(self, message):
        self.root.after(0, self.status_bar.config, {'text': message})

    def show_error(self, message):
        self.root.after(0, messagebox.showerror, "Error", message)

if __name__ == "__main__":
    root = tk.Tk()
    app = QRCodeGeneratorApp(root)
    root.mainloop()