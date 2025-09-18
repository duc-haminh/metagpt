# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
from pathlib import Path

class ExcelReader:
    """Handles reading Excel files and extracting data."""
    
    def __init__(self):
        self.current_file = None
        self.current_data = None
    
    def read_file(self, file_path):
        """Reads an Excel file and returns a pandas DataFrame.
        
        Args:
            file_path (str): Path to the Excel file
            
        Returns:
            tuple: (DataFrame, list) containing the data and sheet names
        """
        try:
            self.current_file = file_path
            xls = pd.ExcelFile(file_path)
            sheet_names = xls.sheet_names
            return xls, sheet_names
        except Exception as e:
            raise Exception(f"Error reading file: {str(e)}")
    
    def get_sheet_names(self, xls_file):
        """Returns sheet names from an Excel file object."""
        return xls_file.sheet_names
    
    def get_data(self, xls_file, sheet_name):
        """Extracts data from specified sheet as DataFrame.
        
        Args:
            xls_file: pandas ExcelFile object
            sheet_name (str): Name of sheet to extract
            
        Returns:
            DataFrame: Data from the specified sheet
        """
        try:
            self.current_data = xls_file.parse(sheet_name)
            return self.current_data
        except Exception as e:
            raise Exception(f"Error reading sheet {sheet_name}: {str(e)}")


class MainApp:
    """Main application class handling UI and core functionality."""
    
    def __init__(self):
        self.reader = ExcelReader()
        self.window = None
        self.setup_ui()
    
    def setup_ui(self):
        """Initialize the PySimpleGUI window and UI elements."""
        sg.theme('LightGray1')
        
        layout = [
            [sg.Text('Excel File Processor', font=('Helvetica', 16))],
            [sg.HorizontalSeparator()],
            [
                sg.Text('Select File:'),
                sg.Input(key='-FILE-', enable_events=True, visible=False),
                sg.FileBrowse(
                    button_text='Browse',
                    file_types=(("Excel Files", "*.xlsx *.xls"),),
                    target='-FILE-'
                ),
                sg.Button('Load', key='-LOAD-')
            ],
            [
                sg.Text('Sheet:'),
                sg.Combo([], size=(20, 1), key='-SHEET-', enable_events=True),
                sg.Button('Preview', key='-PREVIEW-')
            ],
            [sg.HorizontalSeparator()],
            [
                sg.Table(
                    values=[],
                    headings=[],
                    auto_size_columns=True,
                    display_row_numbers=True,
                    justification='left',
                    key='-TABLE-',
                    expand_x=True,
                    expand_y=True
                )
            ],
            [sg.StatusBar('Ready', key='-STATUS-', size=(50, 1))]
        ]
        
        self.window = sg.Window(
            'Excel Processor',
            layout,
            resizable=True,
            finalize=True,
            size=(800, 600)
        )
        self.window['-TABLE-'].expand(True, True)
    
    def handle_events(self):
        """Main event loop processing user interactions."""
        while True:
            event, values = self.window.read()
            
            if event == sg.WINDOW_CLOSED:
                break
            
            elif event == '-FILE-':
                self.window['-STATUS-'].update('File selected: ' + values['-FILE-'])
            
            elif event == '-LOAD-':
                if values['-FILE-']:
                    try:
                        file_path = values['-FILE-']
                        xls_file, sheet_names = self.reader.read_file(file_path)
                        self.window['-SHEET-'].update(values=sheet_names)
                        self.window['-STATUS-'].update(f'Loaded: {Path(file_path).name}')
                    except Exception as e:
                        sg.popup_error(f"Error loading file:\n{str(e)}")
                else:
                    sg.popup_error("Please select a file first!")
            
            elif event == '-PREVIEW-':
                if values['-SHEET-'] and values['-FILE-']:
                    try:
                        xls_file = pd.ExcelFile(values['-FILE-'])
                        data = self.reader.get_data(xls_file, values['-SHEET-'])
                        
                        # Convert DataFrame to table format
                        table_data = data.values.tolist()
                        headers = list(data.columns)
                        
                        self.window['-TABLE-'].update(values=table_data, headings=headers)
                        self.window['-STATUS-'].update(
                            f'Previewing {values["-SHEET-"]} ({len(table_data)} rows)'
                        )
                    except Exception as e:
                        sg.popup_error(f"Error previewing data:\n{str(e)}")
                else:
                    sg.popup_error("Please select both a file and sheet first!")
    
    def run(self):
        """Start the application."""
        self.handle_events()
        self.window.close()


if __name__ == '__main__':
    app = MainApp()
    app.run()