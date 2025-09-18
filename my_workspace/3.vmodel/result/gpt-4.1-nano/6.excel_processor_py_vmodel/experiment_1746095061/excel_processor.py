# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
import os
import logging

# Configure logging for error tracking
logging.basicConfig(filename='error_log.txt', level=logging.ERROR, 
                    format='%(asctime)s %(levelname)s:%(message)s')

class ErrorHandler:
    @staticmethod
    def notifyError(message):
        sg.popup_error('Error', message)
        logging.error(message)

class FileReader:
    def __init__(self):
        pass

    def supportsFormat(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        return ext in ['.xlsx', '.xls']

    def loadFile(self, filepath):
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if ext == '.xlsx':
                df = pd.read_excel(filepath, engine='openpyxl')
            elif ext == '.xls':
                df = pd.read_excel(filepath, engine='xlrd')
            else:
                raise ValueError("Unsupported file format")
            return df
        except Exception as e:
            ErrorHandler.notifyError(f"Failed to load {filepath}: {str(e)}")
            return None

    def saveFile(self, df, filepath):
        try:
            df.to_excel(filepath, index=False)
        except Exception as e:
            ErrorHandler.notifyError(f"Failed to save file {filepath}: {str(e)}")

class DataDisplay:
    def __init__(self, window, key='-TABLE-'):
        self.window = window
        self.key = key

    def showData(self, df):
        data = df.values.tolist()
        headings = list(df.columns)
        self.window[self.key].update(values=data, headings=headings)

class DataMerger:
    def __init__(self):
        pass

    def mergeDataframes(self, dataframes):
        try:
            merged_df = pd.concat(dataframes, axis=0, ignore_index=True)
            return merged_df
        except Exception as e:
            ErrorHandler.notifyError(f"Error merging dataframes: {str(e)}")
            return None

    def handleNulls(self, df, option):
        try:
            if option == 'fill':
                return df.fillna('N/A')
            elif option == 'drop':
                return df.dropna()
            else:
                return df
        except Exception as e:
            ErrorHandler.notifyError(f"Error handling nulls: {str(e)}")
            return df

class MainSystem:
    def __init__(self):
        self.file_reader = FileReader()
        self.data_merger = DataMerger()
        self.system_state = {
            'files': [],  # list of dicts: {'path': str, 'dataFrame': pd.DataFrame}
            'mergedData': None,
            'currentData': None,
            'nullHandlingOption': 'fill',  # default
            'userPreferences': {}
        }
        self.window = None
        self.data_display = None

    def initialize(self):
        sg.theme('LightBlue2')
        layout = [
            [sg.Text('Select Excel Files:'), sg.FileBrowse('Browse Files', file_types=(("Excel Files", "*.xlsx *.xls"),))],
            [sg.Listbox(values=[], size=(50, 5), key='-FILE_LIST-')],
            [sg.Button('Load Files')],
            [sg.Text('Data Preview:')],
            [sg.Table(values=[], headings=[], auto_size_columns=True, key='-TABLE-', enable_events=False, num_rows=20, scrollable=True)],
            [sg.Button('Preview'), sg.Button('Merge'), sg.Button('Null Handling'), sg.Button('Save')],
            sg.Text('', size=(40,1), key='-STATUS-')],
        ]
        self.window = sg.Window('Excel Processor', layout)
        self.data_display = DataDisplay(self.window)

    def run(self):
        while True:
            event, values = self.window.read()
            if event == sg.WIN_CLOSED:
                break
            elif event == 'Load Files':
                self.load_files(values)
            elif event == 'Preview':
                self.data_preview()
            elif event == 'Merge':
                self.merge_files()
            elif event == 'Null Handling':
                self.promptNullHandling()
            elif event == 'Save':
                self.save_data()
        self.window.close()

    def load_files(self, values):
        # Retrieve file paths from the file dialog
        file_paths = values.get('-FILE-')
        if not file_paths:
            # Alternative: get from listbox
            file_paths = self.window['-FILE_LIST-'].get_list_values()
        else:
            # If user selected files via FileBrowse, update listbox
            pass

        # For simplicity, get list from listbox
        file_list = self.window['-FILE_LIST-'].get_list_values()
        if not file_list:
            ErrorHandler.notifyError("No files selected.")
            return

        loaded_files = []
        for filepath in file_list:
            if self.file_reader.supportsFormat(filepath):
                df = self.file_reader.loadFile(filepath)
                if df is not None:
                    loaded_files.append({'path': filepath, 'dataFrame': df})
            else:
                ErrorHandler.notifyError(f"Unsupported file format: {filepath}")

        self.system_state['files'] = loaded_files
        # Update file list display
        filenames = [os.path.basename(f['path']) for f in loaded_files]
        self.window['-FILE_LIST-'].update(filenames)
        self.window['-STATUS-'].update(f"Loaded {len(loaded_files)} files.")

    def data_preview(self):
        if not self.system_state['files']:
            ErrorHandler.notifyError("No files loaded.")
            return
        # For simplicity, preview the first file
        df = self.system_state['files'][0]['dataFrame']
        self.system_state['currentData'] = df
        self.data_display.showData(df)
        self.window['-STATUS-'].update("Preview displayed.")

    def merge_files(self):
        if not self.system_state['files']:
            ErrorHandler.notifyError("No files to merge.")
            return
        dataframes = [f['dataFrame'] for f in self.system_state['files']]
        merged_df = self.data_merger.mergeDataframes(dataframes)
        if merged_df is not None:
            self.system_state['mergedData'] = merged_df
            self.system_state['currentData'] = merged_df
            self.data_display.showData(merged_df)
            self.window['-STATUS-'].update("Data merged and preview updated.")

    def promptNullHandling(self):
        layout = [
            [sg.Text('Select Null Handling Option:')],
            [sg.Radio('Fill with N/A', 'NULL', default=True, key='fill'),
             sg.Radio('Drop nulls', 'NULL', key='drop')],
            [sg.Button('Apply'), sg.Button('Cancel')]
        ]
        window = sg.Window('Null Handling Options', layout)
        while True:
            event, values = window.read()
            if event == sg.WIN_CLOSED or event == 'Cancel':
                break
            elif event == 'Apply':
                if values['fill']:
                    self.system_state['nullHandlingOption'] = 'fill'
                elif values['drop']:
                    self.system_state['nullHandlingOption'] = 'drop'
                # Apply null handling
                if self.system_state['currentData'] is not None:
                    df = self.system_state['currentData']
                    df = self.data_merger.handleNulls(df, self.system_state['nullHandlingOption'])
                    self.system_state['currentData'] = df
                    self.data_display.showData(df)
                    self.window['-STATUS-'].update("Null handling applied.")
                break
        window.close()

    def save_data(self):
        df = self.system_state['currentData']
        if df is None:
            ErrorHandler.notifyError("No data to save.")
            return
        save_path = sg.popup_get_file('Save Excel File', save_as=True, file_types=(("Excel Files", "*.xlsx"),))
        if save_path:
            try:
                self.file_reader.saveFile(df, save_path)
                self.window['-STATUS-'].update(f"Data saved to {save_path}")
            except Exception as e:
                ErrorHandler.notifyError(f"Failed to save file: {str(e)}")

if __name__ == '__main__':
    app = MainSystem()
    app.initialize()
    app.run()