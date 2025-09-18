# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
import os

# Define the class for reading Excel files
class ExcelReader:
    """
    Handles reading Excel files into pandas DataFrames.
    Supports .xlsx and .xls formats.
    """
    def __init__(self):
        pass

    def read_file(self, file_path):
        """
        Reads an Excel file into a pandas DataFrame.
        Args:
            file_path (str): Path to the Excel file.
        Returns:
            pd.DataFrame: DataFrame containing the Excel data.
        Raises:
            Exception: If file cannot be read.
        """
        try:
            # pandas can infer engine based on file extension
            df = pd.read_excel(file_path)
            return df
        except Exception as e:
            raise e

# Define the class for merging multiple DataFrames
class ExcelMerger:
    """
    Handles merging multiple pandas DataFrames.
    """
    def __init__(self):
        pass

    def merge_files(self, dataframes):
        """
        Merges a list of DataFrames into a single DataFrame.
        Args:
            dataframes (list): List of pandas DataFrames.
        Returns:
            pd.DataFrame: Merged DataFrame.
        """
        if not dataframes:
            return pd.DataFrame()
        try:
            # Concatenate all DataFrames vertically
            merged_df = pd.concat(dataframes, ignore_index=True)
            return merged_df
        except Exception as e:
            raise e

# Define the class for handling null values
class NullHandler:
    """
    Handles null value processing in DataFrames.
    """
    def __init__(self):
        pass

    def handle_nulls(self, df, method='fill_zero'):
        """
        Processes nulls in the DataFrame based on the selected method.
        Args:
            df (pd.DataFrame): DataFrame to process.
            method (str): Null handling method ('fill_zero', 'drop', 'fill_mean').
        Returns:
            pd.DataFrame: DataFrame with nulls handled.
        """
        try:
            if method == 'fill_zero':
                return df.fillna(0)
            elif method == 'drop':
                return df.dropna()
            elif method == 'fill_mean':
                # Fill numeric columns with mean
                numeric_cols = df.select_dtypes(include='number').columns
                df_filled = df.copy()
                for col in numeric_cols:
                    mean_value = df[col].mean()
                    df_filled[col] = df[col].fillna(mean_value)
                return df_filled
            else:
                # If unknown method, return original
                return df
        except Exception as e:
            raise e

# Main application class
class MainApp:
    """
    Orchestrates the Excel Processor application.
    """
    def __init__(self):
        # Initialize processing classes
        self.reader = ExcelReader()
        self.merger = ExcelMerger()
        self.null_handler = NullHandler()

        # Application state
        self.loaded_files = []  # List of tuples: (file_path, DataFrame)
        self.current_df = None
        self.merged_df = None
        self.current_file_index = None
        self.null_handling_method = 'fill_zero'  # default

        # Initialize GUI
        self._init_gui()

    def _init_gui(self):
        """
        Sets up the PySimpleGUI layout and window.
        """
        sg.theme('LightBlue2')

        # Define layout components
        file_list_column = [
            [sg.Text('Loaded Files:')],
            [sg.Listbox(values=[], size=(40, 6), key='-FILE_LIST-')],
            [sg.Button('Select Files', key='-SELECT_FILES-')],
        ]

        data_display_column = [
            [sg.Text('Data Preview:')],
            [sg.Table(values=[], headings=[], auto_size_columns=True, key='-TABLE-',
                      enable_events=False, justification='left', num_rows=20, scrollable=True)],
        ]

        controls_column = [
            [sg.Checkbox('Handle Null Values', default=False, key='-NULL_CHECK-')],
            [sg.Text('Null Handling Method:')],
            [sg.Radio('Fill Zero', 'NULL_METHOD', default=True, key='-FILL_ZERO-')],
            [sg.Radio('Drop Nulls', 'NULL_METHOD', key='-DROP-')],
            [sg.Radio('Fill Mean', 'NULL_METHOD', key='-FILL_MEAN-')],
            [sg.Button('Preview', key='-PREVIEW-')],
            [sg.Button('Handle Nulls', key='-HANDLE_NULLS-')],
            [sg.Button('Merge Files', key='-MERGE-')],
            [sg.Button('Save Merged', key='-SAVE_MERGED-')],
        ]

        status_bar = [
            [sg.Text('Status: Ready', key='-STATUS-')]
        ]

        layout = [
            [
                sg.Column(file_list_column),
                sg.VSeperator(),
                sg.Column(data_display_column),
                sg.VSeperator(),
                sg.Column(controls_column),
            ],
            [sg.HorizontalSeparator()],
            [sg.Column(status_bar)],
        ]

        self.window = sg.Window('Excel Processor', layout, finalize=True)

    def run(self):
        """
        Runs the main event loop.
        """
        while True:
            event, values = self.window.read()
            if event == sg.WIN_CLOSED:
                break
            elif event == '-SELECT_FILES-':
                self.select_files()
            elif event == '-PREVIEW-':
                self.preview_file()
            elif event == '-HANDLE_NULLS-':
                self.handle_nulls()
            elif event == '-MERGE-':
                self.merge_files()
            elif event == '-SAVE_MERGED-':
                self.save_merged()
            elif event == '-NULL_CHECK-':
                # Update null handling method based on checkbox
                self.update_null_method(values)
            # Update status bar
            self.update_status('Ready')

        self.window.close()

    def select_files(self):
        """
        Opens file dialog to select Excel files and loads them.
        """
        file_paths = sg.popup_get_file('Select Excel Files', file_types=(("Excel Files", "*.xlsx *.xls"),), multiple=True)
        if file_paths:
            # Clear previous data
            self.loaded_files.clear()
            self.window['-FILE_LIST-'].update(values=[])
            for file_path in file_paths:
                try:
                    df = self.reader.read_file(file_path)
                    self.loaded_files.append((file_path, df))
                except Exception as e:
                    sg.popup_error(f"Error reading {file_path}:\n{str(e)}")
            # Update file list display
            file_names = [os.path.basename(fp) for fp, _ in self.loaded_files]
            self.window['-FILE_LIST-'].update(values=file_names)
            self.update_status(f'Loaded {len(self.loaded_files)} files.')

    def preview_file(self):
        """
        Previews the selected file in the table.
        """
        selected_files = self.window['-FILE_LIST-'].get()
        if not selected_files:
            sg.popup_error('No file selected for preview.')
            return
        selected_name = selected_files[0]
        # Find the DataFrame corresponding to selected file
        for file_path, df in self.loaded_files:
            if os.path.basename(file_path) == selected_name:
                self.current_df = df
                self.current_file_index = self.loaded_files.index((file_path, df))
                self.display_dataframe(df)
                self.update_status(f'Previewed {selected_name}')
                return
        sg.popup_error('Selected file not found.')

    def display_dataframe(self, df):
        """
        Displays a pandas DataFrame in the GUI table.
        """
        if df is None:
            return
        # Convert DataFrame to list of lists
        data = df.values.tolist()
        # Use column headers
        headings = list(df.columns)
        self.window['-TABLE-'].update(values=data, headings=headings)

    def handle_nulls(self):
        """
        Handles null values in the current DataFrame based on selected method.
        """
        if self.current_df is None:
            sg.popup_error('No data loaded to handle nulls.')
            return
        method = self.get_null_method()
        try:
            processed_df = self.null_handler.handle_nulls(self.current_df, method=method)
            self.current_df = processed_df
            # Update the loaded_files list
            if self.current_file_index is not None:
                file_path, _ = self.loaded_files[self.current_file_index]
                self.loaded_files[self.current_file_index] = (file_path, self.current_df)
            self.display_dataframe(self.current_df)
            self.update_status(f'Nulls handled with method: {method}')
        except Exception as e:
            sg.popup_error(f'Error handling nulls: {str(e)}')

    def get_null_method(self):
        """
        Retrieves the selected null handling method.
        """
        if self.window['-FILL_ZERO-'].get():
            return 'fill_zero'
        elif self.window['-DROP-'].get():
            return 'drop'
        elif self.window['-FILL_MEAN-'].get():
            return 'fill_mean'
        else:
            return 'fill_zero'  # default

    def update_null_method(self, values):
        """
        Updates the null handling method based on checkbox.
        """
        # No action needed here; method retrieved when needed
        pass

    def merge_files(self):
        """
        Merges all loaded DataFrames into one.
        """
        dataframes = [df for _, df in self.loaded_files]
        if not dataframes:
            sg.popup_error('No files loaded to merge.')
            return
        try:
            self.merged_df = self.merger.merge_files(dataframes)
            self.display_dataframe(self.merged_df)
            self.update_status('Merged all files.')
        except Exception as e:
            sg.popup_error(f'Error merging files: {str(e)}')

    def save_merged(self):
        """
        Saves the merged DataFrame to an Excel file.
        """
        if self.merged_df is None:
            sg.popup_error('No merged data to save.')
            return
        save_path = sg.popup_get_file('Save Merged File As', save_as=True, file_types=(("Excel Files", "*.xlsx"),))
        if save_path:
            try:
                self.merged_df.to_excel(save_path, index=False)
                self.update_status(f'Saved merged file to {save_path}')
            except Exception as e:
                sg.popup_error(f'Error saving file: {str(e)}')

    def update_status(self, message):
        """
        Updates the status bar message.
        """
        self.window['-STATUS-'].update(f'Status: {message}')

# Entry point
if __name__ == '__main__':
    app = MainApp()
    app.run()