import os
import glob
import json
import logging
import pandas as pd
from typing import List, Dict, Any

# Configure structured logging for the ingestion module
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataIngestion:
    """
    Handles the ingestion of medical reports in JSON format.
    Reads files recursively, validates schema, handles malformed data gracefully,
    and outputs a Pandas DataFrame for downstream processing.
    """
    
    # Define required fields based on expected input schema
    REQUIRED_FIELDS = {"name", "gender", "test", "result"}

    def __init__(self, data_dir: str):
        """
        Initialize the DataIngestion module.
        
        Args:
            data_dir (str): Path to the directory containing JSON files.
        """
        self.data_dir = data_dir

    def read_json_files(self) -> pd.DataFrame:
        """
        Recursively reads all JSON files in the data directory.
        
        Returns:
            pd.DataFrame: A DataFrame containing all valid records.
        """
        if not os.path.exists(self.data_dir):
            logger.error(f"Data directory '{self.data_dir}' does not exist.")
            return pd.DataFrame()

        search_pattern = os.path.join(self.data_dir, "**", "*.json")
        file_paths = glob.glob(search_pattern, recursive=True)
        
        if not file_paths:
            logger.warning(f"No JSON files found in directory '{self.data_dir}'.")
            return pd.DataFrame()
            
        logger.info(f"Found {len(file_paths)} JSON file(s) for ingestion.")

        valid_records: List[Dict[str, Any]] = []
        
        for file_path in file_paths:
            records = self._parse_file(file_path)
            for record in records:
                if self._validate_record(record, file_path):
                    valid_records.append(record)

        df = pd.DataFrame(valid_records)
        logger.info(f"Successfully ingested {len(valid_records)} valid records.")
        return df

    def _parse_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Parse a JSON file and return a list of records.
        Handles both single objects and lists of objects.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
                # Normalize output to a list of dicts
                if isinstance(data, dict):
                    return [data]
                elif isinstance(data, list):
                    return data
                else:
                    logger.warning(f"Unexpected JSON structure in file: {file_path}. Expected object or array of objects.")
                    return []
                    
        except json.JSONDecodeError as e:
            logger.error(f"JSONDecodeError in file '{file_path}': {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error reading file '{file_path}': {str(e)}")
            return []

    def _validate_record(self, record: Any, file_path: str) -> bool:
        """
        Validate that a record contains all required fields.
        """
        if not isinstance(record, dict):
            logger.warning(f"Invalid record format in '{file_path}'. Expected dictionary, got {type(record).__name__}.")
            return False

        missing_fields = self.REQUIRED_FIELDS - set(record.keys())
        if missing_fields:
            logger.warning(f"Record in '{file_path}' missing required fields: {missing_fields}. Record skipped.")
            return False
            
        return True
