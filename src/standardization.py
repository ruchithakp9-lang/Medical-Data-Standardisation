import json
import logging
import re
import os
import pandas as pd
import numpy as np
from typing import Tuple

logger = logging.getLogger(__name__)

class DataStandardization:
    """
    Standardizes medical data by normalizing test names, genders, dates,
    and extracting numeric values and units from mixed result strings.
    """
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self.test_mapping = self._load_config("test_mapping.json")
        self.unit_mapping = self._load_config("unit_mapping.json")

    def _load_config(self, filename: str) -> dict:
        """Load a JSON configuration file."""
        filepath = os.path.join(self.config_dir, filename)
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                logger.warning(f"Config file not found: {filepath}")
                return {}
        except Exception as e:
            logger.error(f"Failed to load config {filename}: {e}")
            return {}

    def standardize(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardizes the incoming DataFrame according to business rules.
        """
        if df.empty:
            return df
            
        df = df.copy()
        
        if "test" in df.columns:
            df["test"] = df["test"].apply(self._normalize_test_name)
            
        if "gender" in df.columns:
            df["gender"] = df["gender"].apply(self._normalize_gender)
            
        if "date" in df.columns:
            df["date"] = df["date"].apply(self._normalize_date)
            
        if "result" in df.columns:
            # Split result into value and unit
            extracted = df["result"].apply(self._extract_value_and_unit)
            
            # extracted is a Series of tuples (value, unit)
            df["result_value"] = extracted.apply(lambda x: x[0])
            df["unit"] = extracted.apply(lambda x: self._normalize_unit(x[1]))
            
        return df

    def _normalize_test_name(self, test_name: str) -> str:
        if not isinstance(test_name, str):
            return test_name
        
        test_name = test_name.strip()
        # Mapping lookup
        return self.test_mapping.get(test_name, test_name)

    def _normalize_gender(self, gender: str) -> str:
        if not isinstance(gender, str):
            return "Unknown"
            
        g = gender.strip().lower()
        if g in ['m', 'male']:
            return 'Male'
        elif g in ['f', 'female']:
            return 'Female'
        elif g in ['o', 'other']:
            return 'Other'
        return 'Unknown'

    def _normalize_date(self, date_str: str) -> str:
        if pd.isna(date_str):
            return np.nan
            
        date_str = str(date_str).strip()
        
        # Try specific formats first to avoid ambiguity
        formats_to_try = [
            "%Y-%m-%d",  # ISO 8601: 2026-07-03
            "%d-%m-%Y",  # 03-07-2026
            "%d/%m/%y",  # 3/7/26
            "%d/%m/%Y",  # 03/07/2026
        ]
        
        for fmt in formats_to_try:
            try:
                return pd.to_datetime(date_str, format=fmt).strftime('%Y-%m-%d')
            except ValueError:
                continue
                
        # Fallback to general parsing
        try:
            return pd.to_datetime(date_str).strftime('%Y-%m-%d')
        except:
            return np.nan

    def _extract_value_and_unit(self, result: str) -> Tuple[float, str]:
        """
        Extract numeric value and unit string from result.
        Example: '15 gm/dl' -> (15.0, 'gm/dl')
        """
        if pd.isna(result):
            return np.nan, ""
            
        result_str = str(result).strip()
        
        # Regex to match a number (int or float) at the beginning of the string
        match = re.match(r"^([+-]?(?:[0-9]*\.[0-9]+|[0-9]+))\s*(.*)$", result_str)
        if match:
            val = float(match.group(1))
            unit = match.group(2).strip()
            return val, unit
            
        # If it doesn't start with a number, the whole thing might be a categorical result or unit
        return np.nan, result_str

    def _normalize_unit(self, unit: str) -> str:
        if not unit:
            return ""
        
        unit = unit.strip()
        
        # Try direct match
        if unit in self.unit_mapping:
            return self.unit_mapping[unit]
            
        # Try lowercase match (e.g. gm/dl -> g/dL)
        if unit.lower() in self.unit_mapping:
            return self.unit_mapping[unit.lower()]
            
        return unit
