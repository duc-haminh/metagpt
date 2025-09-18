import tkinter as tk
from tkinter import messagebox, filedialog
from qr_generator import QRCodeGenerator

class QRCodeGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QR Code Generator")
        self.qr_generator = QRCodeGenerator()
        self.create_interface()

    def create_interface(self):
        tk.Label(self.root, text="Enter Text:").grid(row=0, column=0, sticky='w')
        self.text_input = tk.Entry(self.root)
        self.text_input.grid(row=1, column=0)

        tk.Label(self.root, text="Size:").grid(row=2, column=0, sticky='w')
        self.size_input = tk.Spinbox(self.root, from_=1, to=100)
        self.size_input.grid(row=3, column=0)

        tk.Label(self.root, text="Foreground Color:").grid(row=4, column=0, sticky='w')
        self.color_input = tk.Entry(self.root)
        self.color_input.grid(row=5, column=0)

        tk.Label(self.root, text="Background Color:").grid(row=6, column=0, sticky='w')
        self.bg_color_input = tk.Entry(self.root)
        self.bg_color_input.grid(row=7, column=0)

        tk.Label(self.root, text="Error Correction Level:").grid(row=8, column=0, sticky='w')
        self.error_correction_input = tk.StringVar(value='L')
        self.error_correction_menu = tk.OptionMenu(self.root, self.error_correction_input, 'L', 'M', 'Q', 'H')
        self.error_correction_menu.grid(row=9, column=0)

        tk.Label(self.root, text="Border Size:").grid(row=10, column=0, sticky='w')
        self.border_size_input = tk.Spinbox(self.root, from_=0, to=10)
        self.border_size_input.grid(row=11, column=0)

        tk.Label(self.root, text="Logo (optional):").grid(row=12, column=0, sticky='w')
        self.logo_input = tk.Entry(self.root)
        self.logo_input.grid(row=13, column=0)

        tk.Button(self.root, text="Generate QR Code", command=self.generate_qr_code).grid(row=14, column=0)
        tk.Button(self.root, text="Save QR Code", command=self.save_image).grid(row=15, column=0)
        tk.Button(self.root, text="Batch Generate", command=self.open_batch_interface).grid(row=16, column=0)

        self.preview_canvas = tk.Canvas(self.root, width=300, height=300)
        self.preview_canvas.grid(row=0, column=1, rowspan=17)

    def generate_qr_code(self):
        text = self.text_input.get()
        size = int(self.size_input.get())
        color = self.color_input.get()
        bg_color = self.bg_color_input.get()
        error_correction = self.error_correction_input.get()
        border_size = int(self.border_size_input.get())
        logo = self.logo_input.get()

        qr_image = self.qr_generator.generate_qr_code(
            text=text,
            size=size,
            color=color,
            bg_color=bg_color,
            error_correction=error_correction,
            border_size=border_size,
            logo=logo
        )
        self.show_preview(qr_image)

    def show_preview(self, qr_image):
        self.preview_canvas.delete("all")
        qr_image.thumbnail((300, 300))
        self.qr_image_tk = ImageTk.PhotoImage(qr_image)
        self.preview_canvas.create_image(150, 150, image=self.qr_image_tk)

    def save_image(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")])
        if file_path:
            qr_image = self.qr_generator.generate_qr_code(
                text=self.text_input.get(),
                size=int(self.size_input.get()),
                color=self.color_input.get(),
                bg_color=self.bg_color_input.get(),
                error_correction=self.error_correction_input.get(),
                border_size=int(self.border_size_input.get()),
                logo=self.logo_input.get()
            )
            self.qr_generator.save_image(qr_image, file_path)
            messagebox.showinfo("Success", f"QR Code saved as {file_path}")

    def open_batch_interface(self):
        # Placeholder for batch generation interface
        messagebox.showinfo("Batch Generation", "Batch generation feature is not implemented yet.")

    def run(self):
        self.root.mainloop()