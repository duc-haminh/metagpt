
import unittest
import pandas as pd
from processor import FileReaderModule, DataMergerModule, NullProcessorModule

class TestExcelProcessor(unittest.TestCase):
    def test_read_file_valid(self):
        df = FileReaderModule.read_file('test.xlsx')  # Ensure you have a test.xlsx file
        self.assertIsInstance(df, pd.DataFrame)

    def test_read_file_invalid(self):
        with self.assertRaises(FileNotFoundError):
            FileReaderModule.read_file('non_existent_file.xlsx')

    def test_merge_dataframes(self):
        df1 = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
        df2 = pd.DataFrame({'A': [5, 6], 'B': [7, 8]})
        merged_df = DataMergerModule.merge_dataframes([df1, df2])
        self.assertEqual(len(merged_df), 4)

    def test_process_nulls_replace(self):
        df = pd.DataFrame({'A': [1, None, 3], 'B': [None, 5, 6]})
        processed_df = NullProcessorModule.process_nulls(df, 'replace')
        self.assertTrue((processed_df.isnull().sum() == 0).all())

    def test_process_nulls_skip(self):
        df = pd.DataFrame({'A': [1, None, 3], 'B': [None, 5, 6]})
        processed_df = NullProcessorModule.process_nulls(df, 'skip')
        self.assertEqual(len(processed_df), 1)

if __name__ == '__main__':
    unittest.main()