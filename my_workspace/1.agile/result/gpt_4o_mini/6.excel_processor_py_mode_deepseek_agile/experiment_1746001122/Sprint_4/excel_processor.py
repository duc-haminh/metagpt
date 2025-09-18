# excel_processor.py

import pandas as pd
import PySimpleGUI as sg

class ExcelReader:
    """Class for reading Excel files."""
    
    def read_file(self, file_path):
        """Reads an Excel file and returns a DataFrame."""
        return pd.read_excel(file_path, sheet_name=None)  # Read all sheets

    def get_sheet_names(self, file_path):
        """Returns the names of the sheets in the Excel file."""
        xls = pd.ExcelFile(file_path)
        return xls.sheet_names

    def get_data(self, sheet_name, file_path):
        """Returns the data from a specific sheet."""
        return pd.read_excel(file_path, sheet_name=sheet_name)

class ExcelMerger:
    """Class for merging multiple Excel files."""
    
    def merge_files(self, file_list):
        """Merges multiple Excel files into a single DataFrame."""
        merged_data = pd.concat([pd.read_excel(file) for file in file_list], ignore_index=True)
        return merged_data

    def save_merged_file(self, merged_data, output_path):
        """Saves the merged DataFrame to an Excel file."""
        merged_data.to_excel(output_path, index=False)

class NullHandler:
    """Class for handling null values in data."""
    
    def replace_nulls(self, data, replacement_value):
        """Replaces null values in the DataFrame with a specified value."""
        return data.fillna(replacement_value)

    def skip_nulls(self, data):
        """Removes rows with null values from the DataFrame."""
        return data.dropna()

class MainApp:
    """Main application class for handling the UI and application flow."""
    
    def __init__(self):
        self.excel_reader = ExcelReader()
        self.excel_merger = ExcelMerger()
        self.data = None
        self.file_list = []

    def setup_ui(self):
        """Sets up the user interface."""
        layout = [
            [sg.Text('Select Excel File'), sg.Input(), sg.FileBrowse(key='-FILE-')],
            [sg.Button('Load'), sg.Button('Merge'), sg.Button('Exit')],
            [sg.Table(values=[], headings=[], key='-TABLE-', auto_size_columns=True)]
        ]
        self.window = sg.Window('Excel Processor', layout)

    def handle_events(self):
        """Handles user events."""
        while True:
            event, values = self.window.read()
            if event in (sg.WIN_CLOSED, 'Exit'):
                break
            elif event == 'Load':
                file_path = values['-FILE-']
                self.load_file(file_path)
            elif event == 'Merge':
                self.merge_files()

        self.window.close()

    def load_file(self, file_path):
        """Loads the selected Excel file and updates the display."""
        self.file_list.append(file_path)
        sheet_names = self.excel_reader.get_sheet_names(file_path)
        if sheet_names:
            self.data = self.excel_reader.get_data(sheet_names[0], file_path)  # Load first sheet
            self.update_display(self.data)

    def merge_files(self):
        """Merges selected files and updates the display."""
        if self.file_list:
            merged_data = self.excel_merger.merge_files(self.file_list)
            self.update_display(merged_data)

    def update_display(self, data):
        """Updates the display with the DataFrame data."""
        self.window['-TABLE-'].update(values=data.values.tolist(), headings=data.columns.tolist())

if __name__ == "__main__":
    app = MainApp()
    app.setup_ui()
    app.handle_events()