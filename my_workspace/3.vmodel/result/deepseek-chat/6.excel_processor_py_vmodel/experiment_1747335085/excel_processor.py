# excel_processor.py
import os
import pandas as pd
import PySimpleGUI as sg
from datetime import datetime
import traceback

class FileBrowser:
    def __init__(self):
        self.file_paths = []
        
    def get_file_paths(self):
        """Opens file dialog for multiple Excel file selection"""
        paths = sg.popup_get_file('Select Excel Files', 
                                multiple_files=True, 
                                file_types=(("Excel Files", "*.xlsx *.xls *.xlsm"),))
        if paths:
            self.file_paths = paths.split(';') if isinstance(paths, str) else paths
        return self.file_paths
    
    def get_save_path(self):
        """Opens save dialog for output Excel file"""
        return sg.popup_get_file('Save Merged File', 
                               save_as=True, 
                               default_extension='.xlsx',
                               file_types=(("Excel Files", "*.xlsx"),))
    
    def validate_paths(self, paths):
        """Checks if selected files exist and are Excel format"""
        valid_paths = []
        errors = []
        for path in paths:
            if not os.path.exists(path):
                errors.append(f"File not found: {path}")
                continue
            ext = os.path.splitext(path)[1].lower()
            if ext not in ['.xlsx', '.xls', '.xlsm']:
                errors.append(f"Invalid file format: {path}")
                continue
            valid_paths.append(path)
        return valid_paths, errors

class DataDisplay:
    def __init__(self):
        self.table = None
        
    def create_table(self, headings, data):
        """Creates a table element for display"""
        return sg.Table(values=data, 
                      headings=headings, 
                      auto_size_columns=True,
                      display_row_numbers=True,
                      justification='left',
                      num_rows=20,
                      key='-TABLE-',
                      enable_events=True,
                      expand_x=True,
                      expand_y=True,
                      enable_click_events=True)
    
    def show_preview(self, df):
        """Displays first 100 rows of selected DataFrame"""
        if df is None or df.empty:
            return [], []
        data = df.head(100).values.tolist()
        headings = list(df.columns)
        return headings, data
    
    def update_display(self, window, df):
        """Refreshes table with new data"""
        headings, data = self.show_preview(df)
        if headings and data:
            window['-TABLE-'].update(values=data)
            window['-TABLE-'].Widget.configure(columns=headings)
            for col, heading in enumerate(headings):
                window['-TABLE-'].Widget.heading(col, text=heading)
    
    def clear_display(self, window):
        """Clears the table view"""
        window['-TABLE-'].update(values=[[]])

class ExcelProcessor:
    def __init__(self):
        self.loaded_files = {}  # {filepath: {'data': DataFrame, 'metadata': dict}}
        self.merged_data = None
        self.merge_history = []
        
    def read_excel(self, file_path):
        """Loads Excel file into pandas DataFrame"""
        try:
            ext = os.path.splitext(file_path)[1].lower()
            
            # Determine engine based on file extension
            if ext == '.xls':
                engine = 'xlrd'
            else:
                engine = 'openpyxl'
                
            df = pd.read_excel(file_path, engine=engine, header=0)
            
            # Validate DataFrame
            if df.empty:
                raise ValueError("Empty DataFrame")
                
            # Extract metadata
            metadata = {
                'file_source': file_path,
                'load_timestamp': datetime.now().isoformat(),
                'dimensions': df.shape,
                'column_stats': self._get_column_stats(df)
            }
            
            return df, metadata
            
        except Exception as e:
            raise Exception(f"Error reading {file_path}: {str(e)}")
    
    def _get_column_stats(self, df):
        """Extracts column statistics for metadata"""
        stats = []
        for col in df.columns:
            stats.append({
                'name': col,
                'dtype': str(df[col].dtype),
                'null_count': df[col].isna().sum()
            })
        return stats
    
    def validate_data(self, df):
        """Checks DataFrame structure and content"""
        if not isinstance(df, pd.DataFrame):
            return False, "Not a pandas DataFrame"
        if df.empty:
            return False, "Empty DataFrame"
        if len(df.columns) > 100:
            return False, "Too many columns (max 100)"
        if len(df) > 1000000:
            return False, "Too many rows (max 1,000,000)"
        return True, "Valid DataFrame"
    
    def concatenate(self, dataframes):
        """Vertically stacks multiple DataFrames"""
        if len(dataframes) < 2:
            raise ValueError("Need at least 2 DataFrames to merge")
            
        # Get column union and align columns
        all_columns = set()
        for df in dataframes:
            all_columns.update(df.columns)
            
        # Use columns from first DataFrame as reference
        ref_columns = dataframes[0].columns
        aligned_dfs = []
        
        for df in dataframes:
            # Add missing columns filled with nulls
            for col in all_columns:
                if col not in df.columns:
                    df[col] = pd.NA
                    
            # Reorder columns to match reference
            df = df[ref_columns]
            aligned_dfs.append(df)
        
        # Concatenate DataFrames
        merged_df = pd.concat(aligned_dfs, ignore_index=True)
        
        # Validate row count
        expected_rows = sum(len(df) for df in dataframes)
        if abs(len(merged_df) - expected_rows) > (0.05 * expected_rows):
            raise ValueError("Significant row count discrepancy after merge")
            
        return merged_df
    
    def handle_nulls(self, df, strategy='skip', fill_value='N/A'):
        """Processes null/missing values in DataFrame"""
        original_count = df.isna().sum().sum()
        
        if strategy == 'skip':
            df = df.dropna()
            dropped = original_count - df.isna().sum().sum()
            return df, {'dropped_rows': dropped}
            
        elif strategy == 'fill_na':
            df = df.fillna(fill_value)
            filled = original_count - df.isna().sum().sum()
            return df, {'filled_values': filled}
            
        elif strategy == 'interpolate':
            numeric_cols = df.select_dtypes(include=['number']).columns
            df[numeric_cols] = df[numeric_cols].interpolate()
            df = df.fillna(fill_value)
            interpolated = original_count - df.isna().sum().sum()
            return df, {'interpolated_values': interpolated}
            
        else:
            raise ValueError(f"Unknown null handling strategy: {strategy}")

class ErrorHandler:
    def __init__(self):
        self.error_log = []
        
    def log_error(self, error_type, message, context):
        """Records error details to log file"""
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'error_type': str(error_type),
            'message': str(message),
            'context': context,
            'traceback': traceback.format_exc()
        }
        self.error_log.append(error_entry)
        return error_entry
    
    def user_message(self, error):
        """Generates user-friendly error message"""
        if isinstance(error, FileNotFoundError):
            return "File not found. Please check the file exists and path is correct."
        elif isinstance(error, pd.errors.EmptyDataError):
            return "Selected file contains no readable data."
        elif isinstance(error, ValueError):
            return f"Invalid operation: {str(error)}"
        else:
            return f"An error occurred: {str(error)}"
    
    def recovery(self, error):
        """Attempts to restore stable state after error"""
        # Basic recovery - in a real app this would be more sophisticated
        if isinstance(error, (FileNotFoundError, pd.errors.EmptyDataError)):
            return "Please select valid Excel files and try again."
        return "Please check your data and try again."

class ExcelProcessorUI:
    def __init__(self):
        self.file_browser = FileBrowser()
        self.data_display = DataDisplay()
        self.processor = ExcelProcessor()
        self.error_handler = ErrorHandler()
        self.current_preview = None
        self.null_strategy = 'skip'
        
        # Initialize UI
        self.layout = self.create_layout()
        self.window = sg.Window('Excel Processor', self.layout, resizable=True, finalize=True)
        self.update_ui_state()
        
    def create_layout(self):
        """Builds the main window with all UI elements"""
        file_browse_col = [
            [sg.Text('Select Excel Files:')],
            [sg.Input(key='-FILEPATHS-', enable_events=True, readonly=True), 
             sg.FilesBrowse('Browse', target='-FILEPATHS-', file_types=(("Excel Files", "*.xlsx *.xls *.xlsm"),))],
            [sg.Listbox(values=[], size=(60, 6), key='-FILELIST-')]
        ]
        
        controls_col = [
            [sg.Button('Merge Files', key='-MERGE-', disabled=True)],
            [sg.Button('Save Merged', key='-SAVE-', disabled=True)],
            [sg.Text('Null Handling:')],
            [sg.Combo(['Skip nulls', 'Fill with N/A', 'Interpolate'], 
                     default_value='Skip nulls', 
                     key='-NULLSTRATEGY-', 
                     enable_events=True)]
        ]
        
        layout = [
            [sg.Frame('File Browser', file_browse_col, expand_x=True)],
            [sg.Column(controls_col), sg.VSeparator(), self.data_display.create_table([], [])],
            [sg.StatusBar('Ready', key='-STATUS-', size=(100, 1), expand_x=True)]
        ]
        
        return layout
    
    def update_ui_state(self):
        """Updates the state of UI elements based on current data"""
        # Update merge button state
        self.window['-MERGE-'].update(disabled=len(self.processor.loaded_files) < 2)
        
        # Update save button state
        self.window['-SAVE-'].update(disabled=self.processor.merged_data is None)
        
        # Update file list
        file_list = list(self.processor.loaded_files.keys())
        self.window['-FILELIST-'].update(file_list)
        
    def show_status(self, message):
        """Displays processing messages to user"""
        self.window['-STATUS-'].update(message)
        
    def handle_file_selection(self, paths):
        """Handles file selection event"""
        try:
            valid_paths, errors = self.file_browser.validate_paths(paths)
            
            if errors:
                self.show_status("; ".join(errors))
                return
                
            if not valid_paths:
                self.show_status("No valid Excel files selected")
                return
                
            # Load selected files
            success_count = 0
            for path in valid_paths:
                if path in self.processor.loaded_files:
                    continue  # Skip already loaded files
                    
                try:
                    df, metadata = self.processor.read_excel(path)
                    is_valid, valid_msg = self.processor.validate_data(df)
                    
                    if is_valid:
                        self.processor.loaded_files[path] = {
                            'data': df,
                            'metadata': metadata
                        }
                        success_count += 1
                    else:
                        errors.append(f"{path}: {valid_msg}")
                except Exception as e:
                    errors.append(f"{path}: {str(e)}")
            
            # Update UI
            self.update_ui_state()
            if success_count > 0:
                # Show preview of first file
                first_file = next(iter(self.processor.loaded_files.values()))
                self.current_preview = first_file['data']
                self.data_display.update_display(self.window, self.current_preview)
                
            status_msg = f"Loaded {success_count} files"
            if errors:
                status_msg += f" | Errors: {'; '.join(errors)}"
            self.show_status(status_msg)
            
        except Exception as e:
            error_entry = self.error_handler.log_error(type(e), str(e), "File selection")
            self.show_status(self.error_handler.user_message(e))
    
    def handle_merge(self):
        """Handles merge button click"""
        try:
            if len(self.processor.loaded_files) < 2:
                self.show_status("Need at least 2 files to merge")
                return
                
            # Get all DataFrames
            dataframes = [file_data['data'] for file_data in self.processor.loaded_files.values()]
            
            # Merge DataFrames
            merged_df = self.processor.concatenate(dataframes)
            
            # Handle null values based on selected strategy
            strategy_map = {
                'Skip nulls': 'skip',
                'Fill with N/A': 'fill_na',
                'Interpolate': 'interpolate'
            }
            strategy = strategy_map.get(self.null_strategy, 'skip')
            
            merged_df, stats = self.processor.handle_nulls(merged_df, strategy=strategy)
            
            # Store merged data
            self.processor.merged_data = merged_df
            self.processor.merge_history.append({
                'data': merged_df.copy(),
                'timestamp': datetime.now().isoformat(),
                'stats': {
                    'total_rows': sum(len(df) for df in dataframes),
                    'merged_rows': len(merged_df),
                    'null_counts': merged_df.isna().sum().to_dict()
                }
            })
            
            # Keep only last 3 versions
            if len(self.processor.merge_history) > 3:
                self.processor.merge_history.pop(0)
            
            # Update UI
            self.data_display.update_display(self.window, merged_df)
            self.update_ui_state()
            
            # Show stats
            dropped = stats.get('dropped_rows', 0)
            filled = stats.get('filled_values', 0)
            interpolated = stats.get('interpolated_values', 0)
            
            stats_msg = []
            if dropped > 0:
                stats_msg.append(f"Dropped {dropped} rows with nulls")
            if filled > 0:
                stats_msg.append(f"Filled {filled} null values")
            if interpolated > 0:
                stats_msg.append(f"Interpolated {interpolated} values")
                
            self.show_status(f"Merged {len(dataframes)} files ({len(merged_df)} rows)" + 
                           (f" | {'; '.join(stats_msg)}" if stats_msg else ""))
            
        except Exception as e:
            error_entry = self.error_handler.log_error(type(e), str(e), "Data merging")
            self.show_status(self.error_handler.user_message(e))
    
    def handle_save(self):
        """Handles save button click"""
        try:
            if self.processor.merged_data is None:
                self.show_status("No merged data to save")
                return
                
            save_path = self.file_browser.get_save_path()
            if not save_path:
                return  # User cancelled
                
            try:
                self.processor.merged_data.to_excel(save_path, index=False, sheet_name='Merged_Data')
                self.show_status(f"Saved merged data to {save_path}")
            except Exception as e:
                raise Exception(f"Error saving file: {str(e)}")
                
        except Exception as e:
            error_entry = self.error_handler.log_error(type(e), str(e), "File save")
            self.show_status(self.error_handler.user_message(e))
    
    def run(self):
        """Main event loop"""
        while True:
            event, values = self.window.read()
            
            if event == sg.WINDOW_CLOSED:
                break
                
            elif event == '-FILEPATHS-':
                paths = values['-FILEPATHS-'].split(';') if values['-FILEPATHS-'] else []
                self.handle_file_selection(paths)
                
            elif event == '-MERGE-':
                self.handle_merge()
                
            elif event == '-SAVE-':
                self.handle_save()
                
            elif event == '-NULLSTRATEGY-':
                self.null_strategy = values['-NULLSTRATEGY-']
                self.show_status(f"Null handling strategy set to: {self.null_strategy}")
                
        self.window.close()

if __name__ == '__main__':
    app = ExcelProcessorUI()
    app.run()