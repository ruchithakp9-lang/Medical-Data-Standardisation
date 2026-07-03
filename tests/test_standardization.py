import os
import json
import pytest
import numpy as np
import pandas as pd
from src.standardization import DataStandardization

@pytest.fixture
def config_dir(tmp_path):
    """Fixture to create a temporary config directory for standardization."""
    conf_dir = tmp_path / "config"
    conf_dir.mkdir()
    
    (conf_dir / "test_mapping.json").write_text(json.dumps({
        "Hb": "Hemoglobin",
        "Haemoglobin": "Hemoglobin"
    }))
    
    (conf_dir / "unit_mapping.json").write_text(json.dumps({
        "gm/dl": "g/dL",
        "g/dl": "g/dL",
        "mg/dl": "mg/dL"
    }))
    
    return str(conf_dir)

def test_standardize_empty_dataframe(config_dir):
    std = DataStandardization(config_dir)
    df = pd.DataFrame()
    res = std.standardize(df)
    assert res.empty

def test_standardize_test_name(config_dir):
    std = DataStandardization(config_dir)
    df = pd.DataFrame({"test": ["Hb", "Haemoglobin", "Hemoglobin", "UnknownTest"]})
    res = std.standardize(df)
    
    expected = ["Hemoglobin", "Hemoglobin", "Hemoglobin", "UnknownTest"]
    assert res["test"].tolist() == expected

def test_standardize_gender(config_dir):
    std = DataStandardization(config_dir)
    df = pd.DataFrame({"gender": ["M", "m", "Male", "F", "Female", "f", "X", None]})
    res = std.standardize(df)
    
    expected = ["Male", "Male", "Male", "Female", "Female", "Female", "Unknown", "Unknown"]
    assert res["gender"].tolist() == expected

def test_standardize_date(config_dir):
    std = DataStandardization(config_dir)
    # Using dayfirst=True, 03-07-2026 means July 3rd, 2026.
    df = pd.DataFrame({"date": ["03-07-2026", "3/7/26", "2026-07-03", "InvalidDate"]})
    res = std.standardize(df)
    
    # Invalid dates become NaT, which strftime converts to NaN
    dates = res["date"].tolist()
    assert dates[0] == "2026-07-03"
    assert dates[1] == "2026-07-03"
    assert dates[2] == "2026-07-03"
    assert pd.isna(dates[3])

def test_extract_value_and_unit(config_dir):
    std = DataStandardization(config_dir)
    df = pd.DataFrame({"result": ["15 gm/dl", "12.5g/dl", "10", "High", "-5.5 unit", None]})
    res = std.standardize(df)
    
    values = res["result_value"].tolist()
    assert values[0] == 15.0
    assert values[1] == 12.5
    assert values[2] == 10.0
    assert np.isnan(values[3])
    assert values[4] == -5.5
    assert np.isnan(values[5])
    
    units = res["unit"].tolist()
    assert units[0] == "g/dL"  # normalized from gm/dl
    assert units[1] == "g/dL"  # normalized from g/dl
    assert units[2] == ""
    assert units[3] == "High"
    assert units[4] == "unit"
    assert units[5] == ""
