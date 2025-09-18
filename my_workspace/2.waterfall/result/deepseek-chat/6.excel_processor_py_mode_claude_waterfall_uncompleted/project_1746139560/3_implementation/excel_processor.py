# excel_processor.py
import PySimpleGUI as sg
import pandas as pd
import numpy as np
import os
from pathlib import Path
from typing import List, Dict, Optional, Union

# Constants
APP_NAME = "Excel Processor"
SUPPORTED_FORMATS = (".xlsx", ".xls")
DEFAULT_COLOR_SCHEME = "LightGrey1"
NULL_HANDLING_OPTIONS = ["Keep as is", "Fill with zero", "Fill with empty string", "Fill with custom value"]

class ExcelReader:
    """Handles reading Excel files with pandas"""
    
    def __init__(self):
        self.current_file: Optional[str] = None
        self.df: Optional[pd.DataFrame] = None
        self.error: Optional[str] = None
    
    def read_file(self, file_path: str) -> bool:
        """Read an Excel file into a DataFrame"""
        self.current_file = file_path
        self.df = None
        self.error = None
        
        try:
            if file_path.endswith('.xlsx'):
                self.df = pd.read_excel(file_path, engine='openpyxl')
            elif file_path.endswith('.xls'):
                self.df = pd.read_excel(file_path, engine='xlrd')
            return True
        except Exception as e:
            self.error = f"Error reading file: {str(e)}"
            return False
    
    def get_file_info(self) -> Dict:
        """Get information about the currently loaded file"""
        if not self.current_file or self.df is None:
            return {}
        
        return {
            'filename': os.path.basename(self.current_file),
            'path': self.current_file,
            'size': f"{os.path.getsize(self.current_file) / 1024:.1f} KB",
            'sheets': 1,  # For now we only handle first sheet
            'rows': len(self.df),
            'columns': len(self.df.columns),
            'null_count': self.df.isnull().sum().sum()
        }

class ExcelMerger:
    """Handles merging multiple Excel files"""
    
    def __init__(self):
        self.file_paths: List[str] = []
        self.merged_df: Optional[pd.DataFrame] = None
        self.error: Optional[str] = None
    
    def add_files(self, file_paths: List[str]) -> bool:
        """Add files to be merged"""
        self.file_paths = []
        for path in file_paths:
            if path.endswith(SUPPORTED_FORMATS):
                self.file_paths.append(path)
            else:
                self.error = f"Unsupported file format: {Path(path).suffix}"
                return False
        return True
    
    def merge(self) -> bool:
        """Merge all added Excel files"""
        if not self.file_paths:
            self.error = "No files to merge"
            return False
        
        dfs = []
        try:
            for file in self.file_paths:
                if file.endswith('.xlsx'):
                    df = pd.read_excel(file, engine='openpyxl')
                elif file.endswith('.xls'):
                    df = pd.read_excel(file, engine='xlrd')
                dfs.append(df)
            
            self.merged_df = pd.concat(dfs, ignore_index=True)
            return True
        except Exception as e:
            self.error = f"Error merging files: {str(e)}"
            return False

class NullHandler:
    """Handles null value processing in DataFrames"""
    
    @staticmethod
    def handle_nulls(df: pd.DataFrame, method: str, custom_value: Optional[str] = None) -> pd.DataFrame:
        """Process null values based on selected method"""
        if df is None:
            return df
        
        if method == "Fill with zero":
            return df.fillna(0)
        elif method == "Fill with empty string":
            return df.fillna("")
        elif method == "Fill with custom value" and custom_value is not None:
            return df.fillna(custom_value)
        else:
            return df

class MainApp:
    """Main application class handling UI and coordination"""
    
    def __init__(self):
        self.reader = ExcelReader()
        self.merger = ExcelMerger()
        self.current_df: Optional[pd.DataFrame] = None
        self.window: Optional[sg.Window] = None
        
        # Initialize UI
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface"""
        sg.theme(DEFAULT_COLOR_SCHEME)
        
        # Define layout
        menu_def = [
            ['File', ['Open::file_open', 'Merge Files::file_merge', 'Exit::file_exit']],
            ['Edit', ['Handle Null Values::edit_nulls']],
            ['Help', ['About::help_about']]
        ]
        
        # Table layout
        table_layout = [
            [sg.Table(
                values=[[]],
                headings=[],
                auto_size_columns=True,
                display_row_numbers=True,
                justification='left',
                num_rows=20,
                key='-TABLE-',
                enable_events=True,
                expand_x=True,
                expand_y=True,
                vertical_scroll_only=False
            )]
        ]
        
        # Main layout
        layout = [
            [sg.Menu(menu_def)],
            [sg.Frame('Data', table_layout, expand_x=True, expand_y=True)],
            [
                sg.Button('Preview', key='-PREVIEW-'),
                sg.Button('Clear', key='-CLEAR-'),
                sg.Button('Save', key='-SAVE-'),
                sg.Button('Exit', key='-EXIT-')
            ],
            [sg.StatusBar('Ready', key='-STATUS-', size=(100, 1), expand_x=True)]
        ]
        
        # Create window
        self.window = sg.Window(
            APP_NAME,
            layout,
            resizable=True,
            finalize=True,
            size=(800, 600)
        )
        self.window['-TABLE-'].expand(True, True)
    
    def update_table(self, df: Optional[pd.DataFrame] = None):
        """Update the table with DataFrame content"""
        if df is not None:
            self.current_df = df
            data = df.values.tolist()
            headers = list(df.columns)
        else:
            data = []
            headers = []
        
        self.window['-TABLE-'].update(values=data, headings=headers)
    
    def update_status(self, message: str):
        """Update the status bar"""
        self.window['-STATUS-'].update(message)
    
    def show_error(self, message: str):
        """Show error message"""
        sg.popup_error(message, title="Error")
    
    def show_info(self, message: str):
        """Show info message"""
        sg.popup_ok(message, title="Info")
    
    def handle_null_values(self):
        """Show dialog for handling null values"""
        if self.current_df is None:
            self.show_error("No data loaded")
            return
        
        null_count = self.current_df.isnull().sum().sum()
        if null_count == 0:
            self.show_info("No null values found in the data")
            return
        
        layout = [
            [sg.Text(f"Found {null_count} null values in the data")],
            [sg.Text("Select how to handle null values:")],
            [sg.Combo(NULL_HANDLING_OPTIONS, default_value=NULL_HANDLING_OPTIONS[0], key='-NULL_METHOD-')],
            [sg.Text("Custom value:", key='-CUSTOM_LABEL-', visible=False), 
             sg.Input(key='-CUSTOM_VALUE-', visible=False)],
            [sg.Button("Apply"), sg.Button("Cancel")]
        ]
        
        window = sg.Window("Handle Null Values", layout)
        
        while True:
            event, values = window.read()
            
            if event in (sg.WIN_CLOSED, "Cancel"):
                break
            
            if event == '-NULL_METHOD-':
                show_custom = values['-NULL_METHOD-'] == "Fill with custom value"
                window['-CUSTOM_LABEL-'].update(visible=show_custom)
                window['-CUSTOM_VALUE-'].update(visible=show_custom)
            
            if event == "Apply":
                method = values['-NULL_METHOD-']
                custom_value = values['-CUSTOM_VALUE-'] if method == "Fill with custom value" else None
                
                try:
                    self.current_df = NullHandler.handle_nulls(self.current_df, method, custom_value)
                    self.update_table(self.current_df)
                    self.update_status(f"Processed null values using method: {method}")
                    break
                except Exception as e:
                    self.show_error(f"Error processing null values: {str(e)}")
        
        window.close()
    
    def run(self):
        """Main application loop"""
        while True:
            event, values = self.window.read()
            
            if event in (sg.WIN_CLOSED, '-EXIT-', 'Exit::file_exit'):
                break
            
            elif event == 'Open::file_open':
                file_path = sg.popup_get_file(
                    'Select Excel file',
                    file_types=(("Excel Files", "*.xlsx *.xls"),),
                    no_window=True
                )
                
                if file_path:
                    if self.reader.read_file(file_path):
                        self.update_table(self.reader.df)
                        info = self.reader.get_file_info()
                        self.update_status(
                            f"Loaded: {info['filename']} | "
                            f"Size: {info['size']} | "
                            f"Rows: {info['rows']} | "
                            f"Columns: {info['columns']} | "
                            f"Null values: {info['null_count']}"
                        )
                    else:
                        self.show_error(self.reader.error)
            
            elif event == 'Merge Files::file_merge':
                file_paths = sg.popup_get_file(
                    'Select Excel files to merge',
                    multiple_files=True,
                    file_types=(("Excel Files", "*.xlsx *.xls"),),
                    no_window=True
                )
                
                if file_paths:
                    if self.merger.add_files(file_paths.split(';')):
                        if self.merger.merge():
                            self.update_table(self.merger.merged_df)
                            self.update_status(
                                f"Merged {len(self.merger.file_paths)} files | "
                                f"Total rows: {len(self.merger.merged_df)} | "
                                f"Columns: {len(self.merger.merged_df.columns)}"
                            )
                        else:
                            self.show_error(self.merger.error)
                    else:
                        self.show_error(self.merger.error)
            
            elif event == '-PREVIEW-':
                if self.current_df is not None:
                    preview_text = f"Data Preview:\n\n{self.current_df.head(5).to_string()}"
                    sg.popup_scrolled(preview_text, title="Data Preview", size=(80, 20))
                else:
                    self.show_error("No data to preview")
            
            elif event == '-CLEAR-':
                self.update_table(None)
                self.update_status("Ready")
                self.current_df = None
            
            elif event == '-SAVE-':
                if self.current_df is not None:
                    save_path = sg.popup_get_file(
                        'Save As',
                        save_as=True,
                        file_types=(("Excel Files", "*.xlsx"),),
                        default_extension=".xlsx",
                        no_window=True
                    )
                    
                    if save_path:
                        try:
                            self.current_df.to_excel(save_path, index=False, engine='openpyxl')
                            self.update_status(f"File saved successfully: {save_path}")
                        except Exception as e:
                            self.show_error(f"Error saving file: {str(e)}")
                else:
                    self.show_error("No data to save")
            
            elif event == 'Handle Null Values::edit_nulls':
                self.handle_null_values()
            
            elif event == 'About::help_about':
                sg.popup(
                    f"{APP_NAME}\n\n"
                    "A simple tool for viewing and processing Excel files\n"
                    "Features:\n"
                    "- View Excel files (.xlsx, .xls)\n"
                    "- Merge multiple Excel files\n"
                    "- Handle null values\n"
                    "- Preview data\n",
                    title="About"
                )
        
        self.window.close()

if __name__ == "__main__":
    app = MainApp()
    app.run()