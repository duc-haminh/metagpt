# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
import os


class ExcelReader:
    def __init__(self):
        self.df = None
        self.sheets = []
        self.current_file = ""

    def read_file(self, file_path):
        """Read Excel file into DataFrame using appropriate engine"""
        try:
            # Determine engine based on file extension
            ext = os.path.splitext(file_path)[1].lower()
            engine = 'openpyxl' if ext == '.xlsx' else 'xlrd' if ext == '.xls' else None
            
            if not engine:
                raise ValueError(f"Unsupported file format: {ext}")
                
            with pd.ExcelFile(file_path, engine=engine) as xls:
                self.sheets = xls.sheet_names
                self.df = pd.read_excel(xls, sheet_name=self.sheets[0])
                self.current_file = file_path
            return True
        except Exception as e:
            print(f"Error reading file: {e}")
            return False

    def get_sheet_names(self):
        """Return list of worksheet names"""
        return self.sheets.copy()

    def get_data(self, sheet_name=None):
        """Return DataFrame content for specified sheet"""
        if sheet_name and sheet_name in self.sheets:
            with pd.ExcelFile(self.current_file) as xls:
                return pd.read_excel(xls, sheet_name=sheet_name)
        return self.df


class MainApp:
    def __init__(self):
        self.reader = ExcelReader()
        self.window = None
        self.state = {
            'files': [],
            'current_data': None,
            'state_flags': {
                'valid_files_exist': False,
                'last_error': None
            }
        }

    def setup_ui(self):
        """Create PySimpleGUI window layout"""
        layout = [
            [sg.Text('Excel Files:'), sg.Button('Browse'), sg.Button('Preview')],
            [sg.Text('Selected Files:', size=(15, 1)), sg.Multiline(size=(50, 3), key='-FILES-', disabled=True)],
            [sg.Table(values=[], headings=[], 
                     auto_size_columns=False,
                     justification='left',
                     display_row_numbers=True,
                     num_rows=20,
                     key='-TABLE-')],
            [sg.StatusBar('Ready', key='-STATUS-')]
        ]
        self.window = sg.Window('Excel Processor', layout, finalize=True)
        self._update_ui_state()

    def handle_file_selection(self):
        """Manage file selection dialog and validation"""
        files = sg.popup_get_file('Select Excel files', multiple_files=True, 
                                 file_types=(("Excel Files", "*.xls*"),))
        if not files:
            return

        self.state['files'] = []
        valid_files = []
        for f in files.split(';'):
            if os.path.isfile(f) and f.lower().endswith(('.xls', '.xlsx')):
                valid_files.append(f)
        
        self.state['files'] = valid_files
        self.state['state_flags']['valid_files_exist'] = len(valid_files) > 0
        self._update_ui_state()
        self._update_status(f"Loaded {len(valid_files)} valid files")

    def display_preview(self, data):
        """Update table with DataFrame contents"""
        if data is not None:
            # Convert DataFrame to table-friendly format
            values = data.values.tolist()
            headers = list(data.columns)
            self.window['-TABLE-'].update(values=values, headings=headers)
            self.window['-TABLE-'].Widget.configure(show='headings')  # Show headers

    def _update_status(self, message):
        """Update status bar with message"""
        self.window['-STATUS-'].update(message)

    def _update_ui_state(self):
        """Update UI elements based on state"""
        file_list = '\n'.join(self.state['files'])
        self.window['-FILES-'].update(file_list)
        self.window['Preview'].update(disabled=not self.state['state_flags']['valid_files_exist'])

    def run(self):
        """Main application loop"""
        self.setup_ui()

        while True:
            event, values = self.window.read()
            if event == sg.WINDOW_CLOSED:
                break

            if event == 'Browse':
                self.handle_file_selection()
                
            if event == 'Preview' and self.state['files']:
                if self.reader.read_file(self.state['files'][0]):
                    data = self.reader.get_data()
                    self.display_preview(data)
                    self._update_status(f"Previewing {os.path.basename(self.state['files'][0])}")
                else:
                    self._update_status("Error loading selected file")

        self.window.close()


if __name__ == "__main__":
    app = MainApp()
    app.run()