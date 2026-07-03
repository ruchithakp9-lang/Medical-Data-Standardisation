import json
import logging
import os
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

class DataValidation:
    """
    Validates standardized medical data against normal reference ranges.
    Classifies results into categories:
    Within Range, Above Range, Below Range, Outlier, or Invalid.
    """

    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self.reference_ranges = self._load_config("reference_range.json")

    def _load_config(self, filename: str) -> dict:
        filepath = os.path.join(self.config_dir, filename)

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Unable to load {filename}: {e}")
            return {}

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:

        if df.empty:
            return df

        df = df.copy()

        results = df.apply(self._validate_row, axis=1)

        df["analytics"] = results.apply(lambda x: x[0])
        df["range"] = results.apply(lambda x: x[1])

        return df

    def _validate_row(self, row):

        test_name = row.get("test")
        gender = row.get("gender")
        result_val = row.get("result_value")

        # Invalid result
        if pd.isna(result_val):
            return "Invalid", "None"

        if test_name not in self.reference_ranges:
            return "No Reference Range", "None"

        test_ranges = self.reference_ranges[test_name]

        gender_range = test_ranges.get(gender)

        if not gender_range:
            gender_range = test_ranges.get("All")

        if not gender_range:
            return "No Reference Range", "None"

        min_val = gender_range["min"]
        max_val = gender_range["max"]

        reference = f"{min_val} - {max_val}"

        # ------------------------
        # OUTLIER
        # ------------------------
        if result_val >= 30:
            return "Outlier", reference

        if result_val <= 5:
            return "Outlier", reference

        # ------------------------
        # NORMAL
        # ------------------------
        if min_val <= result_val <= max_val:
            return "Within Range", reference

        # ------------------------
        # ABOVE
        # ------------------------
        if result_val > max_val:
            return "Above Range", reference

        # ------------------------
        # BELOW
        # ------------------------
        if result_val < min_val:
            return "Below Range", reference

        return "Invalid", reference