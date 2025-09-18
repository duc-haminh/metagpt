
import pandas as pd
import os

class FileReaderModule:
    @staticmethod
    def read_file(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"The file {file_path} does not exist.")
        if not (file_path.endswith('.xlsx') or file_path.endswith('.xls')):
            raise ValueError(f"The file {file_path} is not a valid Excel file.")
        return pd.read_excel(file_path)

class DataMergerModule:
    @staticmethod
    def merge_dataframes(dataframes_list):
        return pd.concat(dataframes_list, ignore_index=True)

class NullProcessorModule:
    @staticmethod
    def process_nulls(dataframe, option):
        if option == "replace":
            return dataframe.fillna('N/A')
        elif option == "skip":
            return dataframe.dropna()
        else:
            raise ValueError("Invalid null handling option.")