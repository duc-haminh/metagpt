# excel_processor.py
import pandas as pd
import PySimpleGUI as sg
from pathlib import Path
from datetime import datetime
import traceback

# Constants
SUPPORTED_FORMATS = ('.xlsx', '.xls')
NULL_HANDLING_OPTIONS = ['Keep', 'Fill with 0', 'Fill with NaN', 'Forward Fill']

class ExcelReader:
    """Handles Excel file reading with pandas"""
    
    def __init__(self):
        self.file_data = {}  # {filename: (df, metadata)}

    def read_file(self, filepath):
        """Read Excel file with proper format detection"""
        try:
            ext = Path(filepath).suffix.lower()
            engine = 'openpyxl' if ext == '.xlsx' else 'xlrd'
            
            df = pd.read_excel(filepath, engine=engine)
            metadata = {
                'rows': len(df),
                'columns': len(df.columns),
                'modified': datetime.fromtimestamp(Path(filepath).stat().st_mtime),
                'created': datetime.fromtimestamp(Path(filepath).stat().st_ctime)
            }
            
            self.file_data[filepath] = (df, metadata)
            return True
        except Exception as e:
            traceback.print_exc()
            return False

class ExcelMerger:
    """Handles DataFrame merging operations"""
    
    @staticmethod
    def merge_dataframes(file_data, axis=0):
        """Merge multiple DataFrames along specified axis"""
        try:
            if not file_data:
                return None
                
            dfs = [data[0] for data in file_data.values()]
            merged_df = pd.concat(dfs, axis=axis, ignore_index=True)
            return merged_df
        except Exception as e:
            traceback.print_exc()
            return None

class NullHandler:
    """Handles null value processing based on user selection"""
    
    @staticmethod
    def process_nulls(df, method):
        if method == 'Keep':
            return df
        elif method == 'Fill with 0':
            return df.fillna(0)
        elif method == 'Fill with NaN':
            return df.fillna(pd.NA)
        elif method == 'Forward Fill':
            return df.ffill()
        return df

class MainApp:
    """Main application controller with UI"""
    
    def __init__(self):
        self.reader = ExcelReader()
        self.current_preview = None
        self.setup_ui()
        
    def setup_ui(self):
        """Initialize PySimpleGUI components"""
        sg.theme('LightGrey1')

        self.layout = [
            [sg.Text('Excel Processor', font=('Helvetica', 16))],
            [
                sg.Input(key='-FILES-', enable_events=True, visible=False),
                sg.FilesBrowse('Add Files', target='-FILES-', file_types=(("Excel Files", "*.xls*"),)),
                sg.Button('Clear All')
            ],
            [
                sg.Listbox(
                    values=[], 
                    key='-FILELIST-', 
                    size=(40, 6), 
                    enable_events=True,
                    select_mode=sg.LISTBOX_SELECT_MODE_SINGLE
                ),
                sg.Table(
                    values=[], 
                    headings=[], 
                    key='-PREVIEW-',
                    max_col_width=25,
                    auto_size_columns=True,
                    display_row_numbers=True,
                    vertical_scroll_only=False,
                    size=(40, 6)
                )
            ],
            [
                sg.Frame('Merge Options', [
                    [
                        sg.Text('Merge Axis:'),
                        sg.Combo(['Row-wise (0)', 'Column-wise (1)'], default_value='Row-wise (0)', key='-AXIS-'),
                        sg.Text('Null Handling:'),
                        sg.Combo(NULL_HANDLING_OPTIONS, default_value='Keep', key='-NULLS-')
                    ]
                ])
            ],
            [
                sg.Button('Merge Files', size=(15,1)),
                sg.SaveAs('Save Merged', target='-SAVE-', file_types=(("Excel Files", "*.xlsx"),), disabled=True),
                sg.Input(key='-SAVE-', enable_events=True, visible=False)
            ],
            [sg.StatusBar('Ready', key='-STATUS-', size=(100,1))]
        ]

        self.window = sg.Window(
            'Excel Processor', 
            self.layout, 
            finalize=True,
            resizable=True
        )
        
    def update_status(self, message):
        """Update status bar with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.window['-STATUS-'].update(f"{timestamp} | {message}")
        
    def update_filelist(self):
        """Refresh list of loaded files"""
        files = list(self.reader.file_data.keys())
        self.window['-FILELIST-'].update(files)
        
    def update_preview(self, filepath):
        """Update preview table with selected file data"""
        if filepath and filepath in self.reader.file_data:
            df, _ = self.reader.file_data[filepath]
            self.current_preview = filepath
            self.window['-PREVIEW-'].update(
                values=df.head(10).values.tolist(),
                headings=list(df.columns)
        
    def run(self):
        """Main application loop"""
        while True:
            event, values = self.window.read()
            
            if event == sg.WIN_CLOSED:
                break
                
            # File selection handling
            if event == '-FILES-':
                files = values['-FILES-'].split(';')
                for f in files:
                    if Path(f).suffix.lower() in SUPPORTED_FORMATS:
                        success = self.reader.read_file(f)
                        status_msg = f"Loaded {Path(f).name}" if success else f"Failed to load {Path(f).name}"
                        self.update_status(status_msg)
                self.update_filelist()
                
            # File list selection
            if event == '-FILELIST-':
                selected = values['-FILELIST-']
                if selected:
                    self.update_preview(selected[0])
                    
            # Clear all files
            if event == 'Clear All':
                self.reader.file_data.clear()
                self.update_filelist()
                self.window['-PREVIEW-'].update(values=[], headings=[])
                self.update_status("Cleared all files")
                
            # Merge and save handling
            if event == '-SAVE-':
                save_path = values['-SAVE-']
                if save_path and self.current_preview:
                    try:
                        axis = 0 if 'Row' in values['-AXIS-'] else 1
                        merged_df = ExcelMerger.merge_dataframes(
                            self.reader.file_data,
                            axis=axis
                        )
                        if merged_df is not None:
                            null_handler = NullHandler()
                            processed_df = null_handler.process_nulls(
                                merged_df,
                                values['-NULLS-']
                            )
                            processed_df.to_excel(
                                save_path,
                                index=False,
                                engine='openpyxl'
                            )
                            self.update_status(f"Merged file saved to {save_path}")
                    except Exception as e:
                        self.update_status(f"Save failed: {str(e)}")
        
        self.window.close()

if __name__ == '__main__':
    app = MainApp()
    app.run()