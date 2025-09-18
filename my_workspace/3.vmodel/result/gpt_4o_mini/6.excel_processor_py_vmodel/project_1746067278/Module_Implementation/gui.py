
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
from processor import FileReaderModule, DataMergerModule, NullProcessorModule

class Application(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master
        self.pack()
        self.create_widgets()
        self.selected_files = []
        self.preview_data = None

    def create_widgets(self):
        self.file_button = tk.Button(self)
        self.file_button["text"] = "Select Excel Files"
        self.file_button["command"] = self.select_files
        self.file_button.pack()

        self.preview_button = tk.Button(self)
        self.preview_button["text"] = "Preview Data"
        self.preview_button["command"] = self.preview_data_func
        self.preview_button.pack()

        self.merge_button = tk.Button(self)
        self.merge_button["text"] = "Merge Data"
        self.merge_button["command"] = self.merge_data
        self.merge_button.pack()

        self.null_option = tk.StringVar(value="skip")
        self.null_frame = tk.Frame(self)
        self.null_frame.pack()
        tk.Radiobutton(self.null_frame, text="Replace with 'N/A'", variable=self.null_option, value="replace").pack(side=tk.LEFT)
        tk.Radiobutton(self.null_frame, text="Skip", variable=self.null_option, value="skip").pack(side=tk.LEFT)

        self.status_display = scrolledtext.ScrolledText(self, height=5, width=50)
        self.status_display.pack()

    def select_files(self):
        file_paths = filedialog.askopenfilenames(filetypes=[("Excel files", "*.xlsx;*.xls")])
        self.selected_files = list(file_paths)
        self.status_display.insert(tk.END, f"Selected files: {self.selected_files}\n")

    def preview_data_func(self):
        if not self.selected_files:
            messagebox.showwarning("Warning", "No files selected!")
            return
        try:
            self.preview_data = [FileReaderModule.read_file(file) for file in self.selected_files]
            preview_df = pd.concat(self.preview_data)
            self.status_display.insert(tk.END, f"Preview Data:\n{preview_df.head()}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def merge_data(self):
        if not self.preview_data:
            messagebox.showwarning("Warning", "No data to merge!")
            return
        try:
            merged_df = DataMergerModule.merge_dataframes(self.preview_data)
            processed_df = NullProcessorModule.process_nulls(merged_df, self.null_option.get())
            self.status_display.insert(tk.END, f"Merged Data:\n{processed_df.head()}\n")
        except Exception as e:
            messagebox.showerror("Error", str(e))