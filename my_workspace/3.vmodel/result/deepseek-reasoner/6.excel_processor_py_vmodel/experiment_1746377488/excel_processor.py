# excel_processor.py
import os
import pandas as pd
import PySimpleGUI as sg
from datetime import datetime
import traceback

class ExcelProcessor:
    def __init__(self):
        self.selected_files = []
        self.current_data = None
        self.processing_strategy = {'null_handling': 'none', 'replacement_value': None}
        self.init_ui()
        
    def init_ui(self):
        sg.theme('LightGray1')
        self.layout = [
            [sg.Text('Excel Files:'), sg.Input(key='-FILELIST-', size=(50,1)), 
             sg.FilesBrowse(file_types=(("Excel Files", "*.xls*"),))],
            [sg.Button('Merge Files'), sg.Button('Clean Data'), sg.Button('Export')],
            [sg.Table(values=[], headings=[], key='-PREVIEW-', 
                     auto_size_columns=False,
                     col_widths=15,
                     display_row_numbers=True,
                     num_rows=25,
                     enable_events=True,
                     justification='left')],
            [sg.StatusBar('Ready', key='-STATUS-', size=55)]
        ]
        self.window = sg.Window('Excel Processor', self.layout, finalize=True)
        
    def read_excel(self, file_path):
        try:
            # Validate file
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if not file_path.lower().endswith(('.xls', '.xlsx')):
                raise ValueError("Invalid file extension")
            
            file_size = os.path.getsize(file_path) / (1024 * 1024)
            if file_size > 250:
                raise MemoryError("File size exceeds 250MB limit")
            
            # Select engine
            engine = 'xlrd' if file_path.endswith('.xls') else 'openpyxl'
            
            # Read file
            df = pd.read_excel(file_path, engine=engine, dtype_backend='pyarrow')
            
            # Standardize columns
            df.columns = df.columns.str.strip().str.lower()
            
            # Add metadata
            df.attrs['source_file'] = file_path
            df.attrs['load_timestamp'] = datetime.now()
            
            return df
            
        except Exception as e:
            self.handle_error(e, 'File_Reader')
            return None
            
    def merge_files(self):
        try:
            if not self.selected_files:
                raise ValueError("No files selected")
            
            dfs = []
            for f in self.selected_files:
                df = self.read_excel(f)
                if df is not None:
                    dfs.append(df)
            
            if not dfs:
                raise ValueError("No valid data to merge")
            
            # Validate columns
            base_cols = dfs[0].columns.tolist()
            for df in dfs[1:]:
                if df.columns.tolist() != base_cols:
                    raise ValueError("Column mismatch between files")
            
            # Merge data
            merged_df = pd.concat(dfs, axis=0, ignore_index=True, copy=False)
            merged_df.attrs['processing_history'] = [{
                'type': 'merge',
                'timestamp': datetime.now(),
                'input_count': len(dfs)
            }]
            
            self.current_data = merged_df
            self.update_preview()
            self.window['-STATUS-'].update(f"Merged {len(dfs)} files")
            
        except Exception as e:
            self.handle_error(e, 'Data_Merger')
    
    def handle_nulls(self):
        try:
            if self.current_data is None:
                raise ValueError("No data to process")
            
            # Open null handling settings
            layout = [
                [sg.Radio('Replace nulls', 'null_strategy', key='-REPLACE-', default=True),
                 sg.Radio('Skip rows', 'null_strategy', key='-SKIP-')],
                [sg.Button('Apply'), sg.Button('Cancel')]
            ]
            win = sg.Window('Null Handling', layout)
            event, values = win.read()
            win.close()
            
            if event != 'Apply':
                return
                
            if values['-REPLACE-']:
                # Replace strategy
                self.current_data = self.current_data.fillna({
                    'numeric': 0,
                    'str': 'N/A',
                    'datetime': pd.NaT
                })
                strategy = 'replace'
            else:
                # Skip strategy
                pre_count = len(self.current_data)
                self.current_data = self.current_data.dropna(axis=0, how='any')
                post_count = len(self.current_data)
                strategy = f'skip (removed {pre_count - post_count} rows)'
            
            self.processing_strategy['null_handling'] = strategy
            self.update_preview()
            self.window['-STATUS-'].update(f"Nulls processed: {strategy}")
            
        except Exception as e:
            self.handle_error(e, 'Null_Handler')
    
    def update_preview(self):
        if self.current_data is not None:
            # Convert to display format
            preview_df = self.current_data.head(100)
            preview_data = preview_df.fillna('∅').astype(str).values.tolist()
            headings = preview_df.columns.tolist()
            self.window['-PREVIEW-'].update(values=preview_data, headings=headings)
    
    def handle_error(self, error, component):
        error_msg = f"{component} Error: {str(error)}"
        self.window['-STATUS-'].update(error_msg, text_color='red')
        # Log detailed error
        traceback.print_exc()
        
    def run(self):
        while True:
            event, values = self.window.read()
            if event == sg.WINDOW_CLOSED:
                break
            
            if event == 'Merge Files':
                self.selected_files = values['-FILELIST-'].split(';')
                self.merge_files()
                
            elif event == 'Clean Data':
                self.handle_nulls()
                
            elif event == 'Export':
                if self.current_data is not None:
                    save_path = sg.popup_get_file('Save As', save_as=True, 
                                                  file_types=(("Excel File", "*.xlsx"),))
                    if save_path:
                        try:
                            self.current_data.to_excel(save_path, index=False)
                            self.window['-STATUS-'].update(f"Exported to {save_path}")
                        except Exception as e:
                            self.handle_error(e, 'Export')
        
        self.window.close()

if __name__ == '__main__':
    processor = ExcelProcessor()
    processor.run()