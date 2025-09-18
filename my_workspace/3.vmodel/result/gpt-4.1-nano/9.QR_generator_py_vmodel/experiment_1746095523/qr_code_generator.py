# qr_code_generator.py
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image, ImageTk
import os
import json
import csv

# Define constants for error correction levels
ERROR_CORRECTION_MAP = {
    'L': ERROR_CORRECT_L,
    'M': ERROR_CORRECT_M,
    'Q': ERROR_CORRECT_Q,
    'H': ERROR_CORRECT_H
}

class CustomizationOptions:
    def __init__(self, size=10, color=(0, 0, 0), error_correction='M'):
        self.size = size  # pixel size for each box
        self.color = color  # tuple (R, G, B)
        self.error_correction = error_correction  # 'L', 'M', 'Q', 'H'

class InputData:
    def __init__(self, data_string, customization=None):
        self.data_string = data_string
        self.customization = customization or CustomizationOptions()

class QRCodeImage:
    def __init__(self, image_object, data, customization):
        self.image_object = image_object
        self.metadata = {
            'data': data,
            'customization': vars(customization)
        }

class StatusMessage:
    def __init__(self, message):
        self.message = message

class ApplicationState:
    def __init__(self):
        self.current_input = None
        self.batch_status = []
        self.last_error = None

class QRCodeGenerator:
    def generate_qr_code(self, data, customization):
        # Validate data
        if not data or not isinstance(data, str):
            raise ValueError("Invalid data input for QR code generation.")
        # Configure QRCode object
        qr = qrcode.QRCode(
            error_correction=ERROR_CORRECTION_MAP.get(customization.error_correction, ERROR_CORRECT_M),
            box_size=customization.size,
            border=4
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=self._color_to_hex(customization.color), back_color="white").convert('RGB')
        return QRCodeImage(img, data, customization)

    def _color_to_hex(self, color_tuple):
        return '#{:02x}{:02x}{:02x}'.format(*color_tuple)

    def save_image(self, image_obj, filename, format):
        try:
            image_obj.save(filename, format=format)
            return True, "Image saved successfully."
        except Exception as e:
            return False, str(e)

    def batch_process(self, batch_data, customization):
        results = []
        for entry in batch_data.entries:
            data_str = entry
            try:
                qr_image = self.generate_qr_code(data_str, customization)
                filename = self._generate_filename(data_str)
                success, msg = self.save_image(qr_image.image_object, filename, self._format_from_extension(filename))
                results.append({'data': data_str, 'filename': filename, 'success': success, 'message': msg})
            except Exception as e:
                results.append({'data': data_str, 'filename': None, 'success': False, 'message': str(e)})
        return results

    def _generate_filename(self, data_str):
        safe_name = "".join(c for c in data_str if c.isalnum() or c in (' ', '_')).rstrip()
        return f"{safe_name}.png"

    def _format_from_extension(self, filename):
        ext = filename.split('.')[-1].lower()
        if ext == 'png':
            return 'PNG'
        elif ext in ('jpg', 'jpeg'):
            return 'JPEG'
        elif ext == 'svg':
            return 'SVG'
        else:
            return 'PNG'

class FileHandler:
    def save_image(self, image_obj, filename, format):
        try:
            image_obj.save(filename, format=format)
            return True, "Saved successfully."
        except Exception as e:
            return False, str(e)

    def load_batch_file(self, file_path):
        entries = []
        try:
            ext = os.path.splitext(file_path)[1].lower()
            if ext == '.csv':
                with open(file_path, newline='', encoding='utf-8') as csvfile:
                    reader = csv.reader(csvfile)
                    for row in reader:
                        if row:
                            entries.append(row[0])
            elif ext == '.json':
                with open(file_path, 'r', encoding='utf-8') as jsonfile:
                    data = json.load(jsonfile)
                    if isinstance(data, list):
                        entries.extend(data)
            elif ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as txtfile:
                    for line in txtfile:
                        line = line.strip()
                        if line:
                            entries.append(line)
            else:
                raise ValueError("Unsupported batch file format.")
            return entries
        except Exception as e:
            raise e

class UIController:
    def __init__(self, root):
        self.root = root
        self.state = ApplicationState()
        self.qr_generator = QRCodeGenerator()
        self.file_handler = FileHandler()
        self._build_ui()

    def _build_ui(self):
        self.root.title("QR Code Generator")
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(padx=10, pady=10)

        # Input Area
        input_frame = tk.LabelFrame(self.main_frame, text="Input Data")
        input_frame.grid(row=0, column=0, sticky='ew', padx=5, pady=5)
        self.input_text = tk.Text(input_frame, height=4, width=50)
        self.input_text.pack(padx=5, pady=5)

        # Customization Panel
        customization_frame = tk.LabelFrame(self.main_frame, text="Customization")
        customization_frame.grid(row=1, column=0, sticky='ew', padx=5, pady=5)

        # Size
        tk.Label(customization_frame, text="Size:").grid(row=0, column=0, sticky='w')
        self.size_var = tk.IntVar(value=10)
        size_entry = tk.Spinbox(customization_frame, from_=1, to=50, textvariable=self.size_var, width=5)
        size_entry.grid(row=0, column=1, sticky='w')

        # Color
        tk.Label(customization_frame, text="Color:").grid(row=0, column=2, sticky='w')
        self.color_button = tk.Button(customization_frame, text="Choose Color", command=self.choose_color)
        self.color_button.grid(row=0, column=3, sticky='w')
        self.selected_color = (0, 0, 0)

        # Error Correction Level
        tk.Label(customization_frame, text="Error Correction:").grid(row=0, column=4, sticky='w')
        self.ec_var = tk.StringVar(value='M')
        ec_options = ['L', 'M', 'Q', 'H']
        self.ec_menu = tk.OptionMenu(customization_frame, self.ec_var, *ec_options)
        self.ec_menu.grid(row=0, column=5, sticky='w')

        # Action Buttons
        button_frame = tk.Frame(self.main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        self.generate_button = tk.Button(button_frame, text="Generate QR Code", command=self.on_generate)
        self.generate_button.pack(side='left', padx=5)
        self.save_button = tk.Button(button_frame, text="Save QR Code", command=self.on_save)
        self.save_button.pack(side='left', padx=5)
        self.batch_button = tk.Button(button_frame, text="Batch Process", command=self.on_batch_process)
        self.batch_button.pack(side='left', padx=5)

        # Preview Pane
        preview_frame = tk.LabelFrame(self.main_frame, text="Preview")
        preview_frame.grid(row=3, column=0, sticky='nsew', padx=5, pady=5)
        self.preview_label = tk.Label(preview_frame)
        self.preview_label.pack()

        # Status Area
        status_frame = tk.LabelFrame(self.main_frame, text="Status")
        status_frame.grid(row=4, column=0, sticky='ew', padx=5, pady=5)
        self.status_text = tk.Text(status_frame, height=4, state='disabled')
        self.status_text.pack(fill='both', padx=5, pady=5)

        # Configure grid weights
        self.root.rowconfigure(3, weight=1)
        self.root.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(3, weight=1)

    def choose_color(self):
        color_code = colorchooser.askcolor(title="Choose QR Code Color")
        if color_code[0]:
            self.selected_color = tuple(int(c) for c in color_code[0])
            self.update_status(f"Selected color: {self.selected_color}")

    def get_customization(self):
        size = self.size_var.get()
        color = self.selected_color
        error_correction = self.ec_var.get()
        return CustomizationOptions(size=size, color=color, error_correction=error_correction)

    def get_input_data(self):
        data_str = self.input_text.get("1.0", tk.END).strip()
        return data_str

    def on_generate(self):
        data = self.get_input_data()
        customization = self.get_customization()
        try:
            qr_image = self.qr_generator.generate_qr_code(data, customization)
            self.state.current_input = InputData(data, customization)
            self._update_preview(qr_image.image_object)
            self.update_status("QR code generated successfully.")
        except Exception as e:
            self.show_error(f"Error generating QR code: {str(e)}")

    def on_save(self):
        if not self.state.current_input:
            self.show_error("Please generate a QR code before saving.")
            return
        filetypes = [('PNG files', '*.png'), ('JPEG files', '*.jpg;*.jpeg'), ('SVG files', '*.svg')]
        filename = filedialog.asksaveasfilename(defaultextension='.png', filetypes=filetypes)
        if filename:
            format = self._get_format_from_extension(filename)
            success, msg = self.qr_generator.save_image(self.state.current_input, filename, format)
            if success:
                self.update_status(msg)
            else:
                self.show_error(msg)

    def on_batch_process(self):
        file_path = filedialog.askopenfilename(title="Select Batch Input File", filetypes=[('All Files', '*.*')])
        if not file_path:
            return
        try:
            entries = self.file_handler.load_batch_file(file_path)
            if not entries:
                self.show_error("No entries found in batch file.")
                return
            # Use current customization for batch
            customization = self.get_customization()
            results = self.qr_generator.batch_process(BatchData(entries), customization)
            report = "\n".join([f"{res['data']}: {'Success' if res['success'] else 'Failed'} - {res['message']}" for res in results])
            self.update_status(f"Batch processing completed:\n{report}")
        except Exception as e:
            self.show_error(f"Batch processing error: {str(e)}")

    def _update_preview(self, image):
        # Resize image for display
        display_image = image.resize((200, 200))
        self.photo_image = ImageTk.PhotoImage(display_image)
        self.preview_label.config(image=self.photo_image)

    def update_status(self, message):
        self.status_text.config(state='normal')
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state='disabled')

    def show_error(self, message):
        messagebox.showerror("Error", message)
        self.update_status(f"Error: {message}")

    def _get_format_from_extension(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.png':
            return 'PNG'
        elif ext in ('.jpg', '.jpeg'):
            return 'JPEG'
        elif ext == '.svg':
            return 'SVG'
        else:
            return 'PNG'

class BatchData:
    def __init__(self, entries):
        self.entries = entries

def main():
    root = tk.Tk()
    app = UIController(root)
    root.mainloop()

if __name__ == "__main__":
    main()