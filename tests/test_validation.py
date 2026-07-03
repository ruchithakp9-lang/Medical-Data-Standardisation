import os
import json
import pytest
import numpy as np
import pandas as pd
from src.validation import DataValidation

@pytest.fixture
def config_dir(tmp_path):
    """Fixture to create a temporary config directory for validation."""
    conf_dir = tmp_path / "config"
    conf_dir.mkdir()
    
    (conf_dir / "reference_range.json").write_text(json.dumps({
        "Hemoglobin": {
            "Male": {"min": 13.8, "max": 17.2},
            "Female": {"min": 12.0, "max": 16.0},
            "All": {"min": 12.0, "max": 17.2}
        },
        "Glucose": {
            "All": {"min": 70.0, "max": 100.0}
        },
        "IncompleteTest": {
            "All": {"min": 5.0} # Missing max
        }
    }))
    return str(conf_dir)

def test_validation_within_range(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        {"test": "Hemoglobin", "gender": "Female", "result_value": 15.0},
        {"test": "Glucose", "gender": "Male", "result_value": 85.0}
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Within Range", "Within Range"]

def test_validation_above_below_range(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        # Female max is 16.0 -> 18.0 is Above Range
        {"test": "Hemoglobin", "gender": "Female", "result_value": 18.0}, 
        # Male min is 13.8 -> 10.0 is Below Range
        {"test": "Hemoglobin", "gender": "Male", "result_value": 10.0},   
        # Female min is 12.0 -> 5.0 is Below Range (12 * 0.3 = 3.6, so 5 is not outlier)
        {"test": "Hemoglobin", "gender": "Female", "result_value": 5.0}   
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Above Range", "Below Range", "Below Range"]

def test_validation_outlier(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        # Female max 16 * 3 = 48 -> 999 is Outlier
        {"test": "Hemoglobin", "gender": "Female", "result_value": 999.0}, 
        # Male min 13.8 * 0.3 = 4.14 -> 2.0 is Outlier
        {"test": "Hemoglobin", "gender": "Male", "result_value": 2.0}      
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Outlier", "Outlier"]

def test_validation_invalid_results(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        {"test": "Hemoglobin", "gender": "Female", "result_value": np.nan},
        {"test": "Hemoglobin", "gender": "Female", "result_value": "Not a number"}
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Invalid", "Invalid"]

def test_validation_missing_reference(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        {"test": "UnknownTest", "gender": "Female", "result_value": 15.0}
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["No Reference Range"]

def test_validation_incomplete_config(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        {"test": "IncompleteTest", "gender": "Male", "result_value": 10.0}
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Invalid Reference Config"]

def test_validation_fallback_to_all(config_dir):
    val = DataValidation(config_dir)
    df = pd.DataFrame([
        {"test": "Glucose", "gender": "Female", "result_value": 90.0} # Glucose only has 'All'
    ])
    res = val.validate(df)
    assert res["analytics"].tolist() == ["Within Range"]
