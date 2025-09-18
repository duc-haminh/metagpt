# excel_processor.py

import pandas as pd
import PySimpleGUI as sg
import os

class ExcelReader:
    """Class to read Excel files."""
    
    def read_file(self, file_path):
        """Read an Excel file and return its content as a DataFrame."""
        try:
            if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                return pd.read_excel(file_path)
            else:
                raise ValueError("Unsupported file format.")
        except Exception as e:
            sg.popup_error(f"Error reading file: {e}")
            return None

class ExcelMerger:
    """Class to merge multiple Excel files."""
    
    def merge_files(self, file_paths):
        """Merge multiple Excel files into a single DataFrame."""
        try:
            dataframes = [pd.read_excel(file) for file in file_paths]
            merged_df = pd.concat(dataframes, ignore_index=True)
            return merged_df
        except Exception as e:
            sg.popup_error(f"Error merging files: {e}")
            return None

class NullHandler:
    """Class to handle null values in DataFrames."""
    
    def handle_nulls(self, df, method='drop'):
        """Handle null values based on the specified method."""
        if method == 'drop':
            return df.dropna()
        elif method == 'fill':
            return df.fillna(0)  # Fill with zero as an example
        else:
            raise ValueError("Unsupported null handling method.")

class MainApp:
    """Main application class to manage the UI and interactions."""
    
    def __init__(self):
        self.excel_reader = ExcelReader()
        self.excel_merger = ExcelMerger()
        self.null_handler = NullHandler()
        self.data = None
        self.file_paths = []
        self.layout = self.create_layout()
        self.window = sg.Window("Excel Processor", self.layout)

    def create_layout(self):
        """Create the layout for the PySimpleGUI window."""
        layout = [
            [sg.Text("Select Excel Files:"), sg.InputText(), sg.FileBrowse(multiple_files=True, key='-FILES-')],
            [sg.Button("Load"), sg.Button("Merge"), sg.Button("Handle Nulls"), sg.Button("Exit")],
            [sg.Text("Status:", size=(15, 1)), sg.Text("", key='-STATUS-')],
            [sg.Table(values=[], headings=[], key='-TABLE-', auto_size_columns=True, display_row_numbers=True, num_rows=10)],
        ]
        return layout

    def update_table(self):
        """Update the table with the current data."""
        if self.data is not None:
            self.window['-TABLE-'].update(values=self.data.values.tolist(), headings=self.data.columns.tolist())
            self.window['-STATUS-'].update(f"Loaded {len(self.data)} rows.")
        else:
            self.window['-STATUS-'].update("No data loaded.")

    def run(self):
        """Run the main event loop."""
        while True:
            event, values = self.window.read()
            if event in (sg.WIN_CLOSED, 'Exit'):
                break
            elif event == "Load":
                self.file_paths = values['-FILES-'].split(';')
                if self.file_paths:
                    self.data = self.excel_reader.read_file(self.file_paths[0])
                    self.update_table()
            elif event == "Merge":
                if self.file_paths:
                    self.data = self.excel_merger.merge_files(self.file_paths)
                    self.update_table()
            elif event == "Handle Nulls":
                if self.data is not None:
                    method = sg.popup_get_text("Enter null handling method (drop/fill):", default_text='drop')
                    if method in ['drop', 'fill']:
                        self.data = self.null_handler.handle_nulls(self.data, method)
                        self.update_table()
                    else:
                        sg.popup_error("Invalid method. Please enter 'drop' or 'fill'.")
        
        self.window.close()

if __name__ == "__main__":
    app = MainApp()
    app.run()