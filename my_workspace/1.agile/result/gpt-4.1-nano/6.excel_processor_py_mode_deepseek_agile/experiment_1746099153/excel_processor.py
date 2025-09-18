# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
import os

class ExcelReader:
    def __init__(self):
        pass

    def read_file(self, filepath):
        """
        Reads an Excel file and returns a pandas DataFrame.
        Supports both .xlsx and .xls formats.
        """
        try:
            # pandas automatically detects the engine based on file extension
            df = pd.read_excel(filepath)
            return df
        except Exception as e:
            print(f"Error reading {filepath}: {e}")
            return None

    def get_sheet_names(self, filepath):
        """
        Returns sheet names for an Excel file.
        """
        try:
            excel_file = pd.ExcelFile(filepath)
            return excel_file.sheet_names
        except Exception as e:
            print(f"Error getting sheet names from {filepath}: {e}")
            return []

    def get_data(self, filepath, sheet_name=0):
        """
        Reads data from a specific sheet in an Excel file.
        """
        try:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            return df
        except Exception as e:
            print(f"Error reading sheet {sheet_name} from {filepath}: {e}")
            return pd.DataFrame()

class ExcelMerger:
    def __init__(self):
        pass

    def merge_files(self, file_list):
        """
        Merges multiple Excel files into a single DataFrame.
        Assumes all files have the same structure.
        """
        dataframes = []
        reader = ExcelReader()
        for file in file_list:
            df = reader.read_file(file)
            if df is not None:
                dataframes.append(df)
        if dataframes:
            merged_df = pd.concat(dataframes, ignore_index=True)
            return merged_df
        else:
            return pd.DataFrame()

    def save_merged_file(self, dataframe, output_path):
        """
        Saves the merged DataFrame to an Excel file.
        """
        try:
            dataframe.to_excel(output_path, index=False)
            return True
        except Exception as e:
            print(f"Error saving merged file: {e}")
            return False

class NullHandler:
    def __init__(self):
        pass

    def replace_nulls(self, dataframe, replacement='N/A'):
        """
        Replaces null values in the DataFrame with a specified replacement.
        """
        return dataframe.fillna(replacement)

    def skip_nulls(self, dataframe):
        """
        Drops rows with null values.
        """
        return dataframe.dropna()

class MainApp:
    def __init__(self):
        self.excel_reader = ExcelReader()
        self.excel_merger = ExcelMerger()
        self.null_handler = NullHandler()
        self.file_list = []
        self.current_dataframe = pd.DataFrame()
        self.null_option = 'replace'  # or 'skip'
        self.setup_ui()

    def setup_ui(self):
        """
        Sets up the PySimpleGUI interface.
        """
        sg.theme('LightBlue2')

        # Layout components
        layout = [
            [sg.Text('Excel Processor', font=('Any', 16))],
            [sg.Button('Select Files'), sg.Button('Preview'), sg.Button('Merge Files')],
            [sg.Checkbox('Replace Nulls with "N/A"', default=True, key='-REPLACE-')],
            [sg.Text('Selected Files:'), sg.Listbox(values=[], size=(60, 4), key='-FILE_LIST-')],
            [sg.Text('Data Preview:')],
            [sg.Table(values=[], headings=[], auto_size_columns=True, key='-TABLE-', enable_events=False, justification='left', num_rows=20)],
            [sg.StatusBar('Ready', size=(80, 1), key='-STATUS-')]
        ]

        self.window = sg.Window('Excel Processor', layout)

    def bind_events(self):
        """
        Main event loop to handle user interactions.
        """
        while True:
            event, values = self.window.read()
            if event == sg.WIN_CLOSED:
                break
            elif event == 'Select Files':
                self.load_files()
            elif event == 'Preview':
                self.handle_preview()
            elif event == 'Merge Files':
                self.handle_merge()
            elif event == '-REPLACE-':
                # Update null handling preference
                if values['-REPLACE-']:
                    self.null_option = 'replace'
                else:
                    self.null_option = 'skip'
            self.window.refresh()

        self.window.close()

    def load_files(self):
        """
        Opens a file dialog to select Excel files and updates the file list.
        """
        files = sg.popup_get_file('Select Excel Files', file_types=(("Excel Files", "*.xlsx *.xls"),), multiple_files=True)
        if files:
            # files can be a string or list
            if isinstance(files, str):
                self.file_list = [files]
            else:
                self.file_list = list(files)
            # Update listbox
            self.window['-FILE_LIST-'].update(self.file_list)
            self.update_status(f"{len(self.file_list)} file(s) loaded.")

    def handle_preview(self):
        """
        Reads the first selected file and displays its data.
        """
        if not self.file_list:
            self.update_status("No files selected for preview.")
            return
        filepath = self.file_list[0]
        df = self.excel_reader.read_file(filepath)
        if df is not None:
            # Apply null handling if needed
            if self.null_option == 'replace':
                df = self.null_handler.replace_nulls(df)
            elif self.null_option == 'skip':
                df = self.null_handler.skip_nulls(df)
            self.current_dataframe = df
            self.display_data(df)
            self.update_status(f"Preview loaded for {os.path.basename(filepath)}.")
        else:
            self.update_status("Failed to load data for preview.")

    def handle_merge(self):
        """
        Merges all selected files and displays the result.
        """
        if len(self.file_list) < 2:
            self.update_status("Select at least two files to merge.")
            return
        merged_df = self.excel_merger.merge_files(self.file_list)
        if not merged_df.empty:
            # Apply null handling if needed
            if self.null_option == 'replace':
                merged_df = self.null_handler.replace_nulls(merged_df)
            elif self.null_option == 'skip':
                merged_df = self.null_handler.skip_nulls(merged_df)
            self.current_dataframe = merged_df
            self.display_data(merged_df)
            self.update_status("Files merged successfully.")
        else:
            self.update_status("Merging failed or resulted in empty data.")

    def display_data(self, dataframe):
        """
        Displays the DataFrame in the GUI table.
        """
        data = dataframe.values.tolist()
        headings = list(dataframe.columns)
        self.window['-TABLE-'].update(values=data, headings=headings)

    def update_status(self, message):
        """
        Updates the status bar message.
        """
        self.window['-STATUS-'].update(message)

if __name__ == '__main__':
    app = MainApp()
    app.bind_events()