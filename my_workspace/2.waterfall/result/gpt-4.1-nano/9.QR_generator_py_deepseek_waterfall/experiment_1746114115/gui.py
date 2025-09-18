import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox
from PIL import ImageTk
from qr_generator import QRCodeGenerator

class QRCodeGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QR Code Generator")
        self.generator = QRCodeGenerator()
        self.state = {
            'data': '',
            'version': None,
            'error_correction': 'M',
            'box_size': 10,
            'border': 4,
            'fill_color': 'black',
            'back_color': 'white',
            'logo_path': None,
            'output_format': 'PNG'
        }
        self.build_interface()
        self.current_image = None

    def build_interface(self):
        # Input Frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(padx=10, pady=10, fill='x')

        tk.Label(input_frame, text="Data:").grid(row=0, column=0, sticky='e')
        self.data_entry = tk.Entry(input_frame, width=50)
        self.data_entry.grid(row=0, column=1, columnspan=3, sticky='w')

        # Version
        tk.Label(input_frame, text="Version (1-40):").grid(row=1, column=0, sticky='e')
        self.version_var = tk.StringVar()
        self.version_entry = tk.Entry(input_frame, width=5, textvariable=self.version_var)
        self.version_entry.grid(row=1, column=1, sticky='w')
        self.version_var.set('')  # Empty means auto

        # Error correction
        tk.Label(input_frame, text="Error Correction:").grid(row=1, column=2, sticky='e')
        self.ec_var = tk.StringVar(value='M')
        ec_options = ['L', 'M', 'Q', 'H']
        self.ec_menu = tk.OptionMenu(input_frame, self.ec_var, *ec_options)
        self.ec_menu.grid(row=1, column=3, sticky='w')

        # Size
        tk.Label(input_frame, text="Size:").grid(row=2, column=0, sticky='e')
        self.size_var = tk.IntVar(value=10)
        self.size_scale = tk.Scale(input_frame, from_=5, to=20, orient='horizontal', variable=self.size_var)
        self.size_scale.grid(row=2, column=1, sticky='w')

        # Border
        tk.Label(input_frame, text="Border:").grid(row=2, column=2, sticky='e')
        self.border_var = tk.IntVar(value=4)
        self.border_scale = tk.Scale(input_frame, from_=0, to=10, orient='horizontal', variable=self.border_var)
        self.border_scale.grid(row=2, column=3, sticky='w')

        # Colors
        self.fill_color_button = tk.Button(input_frame, text='Fill Color', command=self.choose_fill_color)
        self.fill_color_button.grid(row=3, column=0, pady=5)
        self.back_color_button = tk.Button(input_frame, text='Back Color', command=self.choose_back_color)
        self.back_color_button.grid(row=3, column=1, pady=5)

        # Logo
        self.logo_path = None
        self.logo_button = tk.Button(input_frame, text='Select Logo', command=self.select_logo)
        self.logo_button.grid(row=3, column=2, pady=5)
        self.logo_label = tk.Label(input_frame, text='No logo selected')
        self.logo_label.grid(row=3, column=3, sticky='w')

        # Output format
        tk.Label(input_frame, text="Format:").grid(row=4, column=0, sticky='e')
        self.format_var = tk.StringVar(value='PNG')
        self.format_menu = tk.OptionMenu(input_frame, self.format_var, 'PNG', 'JPEG')
        self.format_menu.grid(row=4, column=1, sticky='w')

        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        self.generate_button = tk.Button(button_frame, text='Generate', command=self.generate_qr)
        self.generate_button.pack(side='left', padx=5)

        self.save_button = tk.Button(button_frame, text='Save', command=self.save_image)
        self.save_button.pack(side='left', padx=5)

        # Preview
        self.preview_label = tk.Label(self.root, text='QR Code Preview will appear here')
        self.preview_label.pack(pady=10)

        # Bind events for real-time update
        self.data_entry.bind('<KeyRelease>', lambda e: self.update_state())
        self.version_entry.bind('<KeyRelease>', lambda e: self.update_state())
        self.ec_var.trace('w', lambda *args: self.update_state())
        self.size_var.trace('w', lambda *args: self.update_state())
        self.border_var.trace('w', lambda *args: self.update_state())

    def choose_fill_color(self):
        color = colorchooser.askcolor(title='Choose fill color')
        if color[1]:
            self.state['fill_color'] = color[1]
            self.update_preview()

    def choose_back_color(self):
        color = colorchooser.askcolor(title='Choose background color')
        if color[1]:
            self.state['back_color'] = color[1]
            self.update_preview()

    def select_logo(self):
        path = filedialog.askopenfilename(title='Select Logo Image', filetypes=[('Image Files', '*.png *.jpg *.jpeg *.bmp')])
        if path:
            self.logo_path = path
            self.logo_label.config(text=os.path.basename(path))
            self.update_preview()

    def update_state(self):
        self.state['data'] = self.data_entry.get()
        version_str = self.version_var.get()
        if version_str.isdigit():
            v = int(version_str)
            if 1 <= v <= 40:
                self.state['version'] = v
            else:
                self.state['version'] = None
        else:
            self.state['version'] = None
        self.state['error_correction'] = self.ec_var.get()
        self.state['box_size'] = self.size_var.get()
        self.state['border'] = self.border_var.get()
        self.state['fill_color'] = self.state.get('fill_color', 'black')
        self.state['back_color'] = self.state.get('back_color', 'white')
        self.state['logo_path'] = self.logo_path
        self.state['output_format'] = self.format_var.get()

        self.update_preview()

    def generate_qr(self):
        self.update_state()
        if not self.state['data']:
            messagebox.showwarning("Input Error", "Please enter data to encode.")
            return
        img = self.generator.generate_qr(
            data=self.state['data'],
            version=self.state['version'],
            error_correction=self.state['error_correction'],
            box_size=self.state['box_size'],
            border=self.state['border'],
            fill_color=self.state['fill_color'],
            back_color=self.state['back_color'],
            logo_path=self.state['logo_path']
        )
        self.current_image = img
        self.display_image(img)

    def save_image(self):
        if self.current_image:
            filename = filedialog.asksaveasfilename(defaultextension='.'+self.state['output_format'].lower(),
                                                    filetypes=[(self.state['output_format'], '*.'+self.state['output_format'].lower())])
            if filename:
                from utils import save_image
                save_image(self.current_image, filename, self.state['output_format'])
                messagebox.showinfo("Saved", f"Image saved to {filename}")
        else:
            messagebox.showwarning("No Image", "Please generate a QR code before saving.")

    def display_image(self, img):
        max_size = 300
        img_for_display = img.copy()
        img_for_display.thumbnail((max_size, max_size))
        self.tk_image = ImageTk.PhotoImage(img_for_display)
        self.preview_label.config(image=self.tk_image, text='')

    def update_preview(self):
        if hasattr(self, 'current_image') and self.current_image:
            self.display_image(self.current_image)

    def run(self):
        self.root.mainloop()