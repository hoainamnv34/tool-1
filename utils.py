import csv
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
import logging
from config import config

logger = logging.getLogger(__name__)


class DataExporter:
    """Class to export crawled data to various formats"""
    
    def __init__(self, output_dir=None):
        """
        Initialize exporter
        
        Args:
            output_dir (Path): Output directory
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        # self.output_dir.mkdir(exist_ok=True)
    
    def generate_filename(self, prefix, extension):
        """
        Generate filename with timestamp
        
        Args:
            prefix (str): Filename prefix
            extension (str): File extension
            
        Returns:
            str: Full file path
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{prefix}_{timestamp}.{extension}"
        return self.output_dir / filename
    
    def to_csv(self, data, filename_prefix='1688_data'):
        """
        Export data to CSV
        
        Args:
            data (list): List of dictionaries
            filename_prefix (str): Filename prefix
            
        Returns:
            str: File path
        """
        if not data:
            logger.warning("No data to export")
            return None
        
        filepath = self.generate_filename(filename_prefix, 'csv')
        
        try:
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info(f"Data exported to CSV: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Failed to export to CSV: {e}")
            return None
    
    def to_excel(self, data, filename_prefix='1688_data'):
        """
        Export data to Excel
        
        Args:
            data (list): List of dictionaries
            filename_prefix (str): Filename prefix
            
        Returns:
            str: File path
        """
        if not data:
            logger.warning("No data to export")
            return None
        
        filepath = self.generate_filename(filename_prefix, 'xlsx')
        
        try:
            df = pd.DataFrame(data)
            df.to_excel(filepath, index=False, engine='openpyxl')
            logger.info(f"Data exported to Excel: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Failed to export to Excel: {e}")
            return None
    
    def to_json(self, data, filename_prefix='1688_data'):
        """
        Export data to JSON
        
        Args:
            data (list): List of dictionaries
            filename_prefix (str): Filename prefix
            
        Returns:
            str: File path
        """
        if not data:
            logger.warning("No data to export")
            return None
        
        filepath = self.generate_filename(filename_prefix, 'json')
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"Data exported to JSON: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Failed to export to JSON: {e}")
            return None
    
    def export(self, data, format_type=None, filename_prefix='1688_data'):
        """
        Export data to specified format
        
        Args:
            data (list): List of dictionaries
            format_type (str): Format type (csv, excel, json)
            filename_prefix (str): Filename prefix
            
        Returns:
            str: File path
        """
        format_type = format_type or config.OUTPUT_FORMAT
        
        if format_type.lower() == 'csv':
            return self.to_csv(data, filename_prefix)
        elif format_type.lower() in ['excel', 'xlsx']:
            return self.to_excel(data, filename_prefix)
        elif format_type.lower() == 'json':
            return self.to_json(data, filename_prefix)
        else:
            logger.error(f"Unsupported format: {format_type}")
            return None


class Utils:
    """Utility functions"""
    
    @staticmethod
    def read_xlsx_file(filepath, sheet_name=0):
        """
        Read Excel file and return data as list of dictionaries
        
        Args:
            filepath (str): Path to Excel file
            sheet_name (str/int): Sheet name or index
            
        Returns:
            list: List of dictionaries
        """
        try:
            df = pd.read_excel(filepath, sheet_name=sheet_name, engine='openpyxl')
            data = df.to_dict(orient='records')
            logger.info(f"Read {len(data)} records from Excel file: {filepath}")
            return data
        except Exception as e:
            logger.error(f"Failed to read Excel file: {e}")
            return []
    

    @staticmethod
    def get_data_in_excel_column(filepath, column_name, sheet_name=0) -> list:
        """
        Filter data from Excel file by keyword in a specific column
        
        Args:
            filepath (str): Path to Excel file
            column_name (str): Column to filter by
            sheet_name (str/int): Sheet name or index
            
        Returns:
            list: Filtered list of dictionaries
        """
        data = Utils.read_xlsx_file(filepath, sheet_name)
        filtered_data = [row.get(column_name) for row in data]
        logger.info(f"Filtered {len(filtered_data)} records with column '{column_name}' from file: {filepath}")
        return filtered_data