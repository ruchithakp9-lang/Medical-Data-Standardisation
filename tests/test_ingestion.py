import os
import json
import pytest
import pandas as pd
from src.ingestion import DataIngestion

@pytest.fixture
def sample_data_dir(tmp_path):
    """Fixture to create a temporary directory with valid and invalid JSON files."""
    data_dir = tmp_path / "sample-data"
    data_dir.mkdir()
    
    # 1. Valid single JSON object
    valid_file1 = data_dir / "valid1.json"
    valid_file1.write_text(json.dumps({
        "name": "Riya", "gender": "F", "test": "Hb", "result": "15 gm/dl"
    }))
    
    # 2. Valid list of JSON objects
    valid_file2 = data_dir / "valid2.json"
    valid_file2.write_text(json.dumps([
        {"name": "John", "gender": "M", "test": "Glucose", "result": "100 mg/dl"},
        {"name": "Jane", "gender": "F", "test": "Hb", "result": "13 gm/dl"}
    ]))
    
    # 3. Invalid JSON (malformed format to cause JSONDecodeError)
    invalid_json_file = data_dir / "malformed.json"
    invalid_json_file.write_text("{ 'name': 'Invalid' }") # Invalid JSON format (single quotes)
    
    # 4. Missing required fields (should be skipped)
    missing_fields_file = data_dir / "missing.json"
    missing_fields_file.write_text(json.dumps({
        "name": "Alex", "test": "Hb" # Missing 'gender' and 'result'
    }))
    
    # 5. Nested folder with valid JSON
    nested_dir = data_dir / "nested_clinic"
    nested_dir.mkdir()
    valid_nested_file = nested_dir / "valid_nested.json"
    valid_nested_file.write_text(json.dumps({
        "name": "NestedUser", "gender": "M", "test": "RBC", "result": "4.5 million/mcL"
    }))
    
    return str(data_dir)

def test_ingestion_reads_valid_data(sample_data_dir):
    """Test if valid data is read correctly, including nested directories."""
    ingestor = DataIngestion(sample_data_dir)
    df = ingestor.read_json_files()
    
    assert isinstance(df, pd.DataFrame)
    # 1 from valid1, 2 from valid2, 1 from nested_clinic = 4 total valid records
    assert len(df) == 4
    assert set(df.columns) >= ingestor.REQUIRED_FIELDS

def test_ingestion_handles_missing_directory():
    """Test behavior when directory doesn't exist."""
    ingestor = DataIngestion("non_existent_dir")
    df = ingestor.read_json_files()
    
    assert isinstance(df, pd.DataFrame)
    assert df.empty

def test_ingestion_handles_empty_directory(tmp_path):
    """Test behavior when directory is empty."""
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    
    ingestor = DataIngestion(str(empty_dir))
    df = ingestor.read_json_files()
    
    assert isinstance(df, pd.DataFrame)
    assert df.empty

def test_ingestion_handles_malformed_json(sample_data_dir, caplog):
    """Test that malformed JSON is skipped and logged properly."""
    ingestor = DataIngestion(sample_data_dir)
    ingestor.read_json_files()
    
    # Verify that JSON decoding error was logged for malformed.json
    assert "JSONDecodeError" in caplog.text
    assert "malformed.json" in caplog.text

def test_ingestion_handles_missing_fields(sample_data_dir, caplog):
    """Test that records missing required fields are skipped and logged."""
    ingestor = DataIngestion(sample_data_dir)
    ingestor.read_json_files()
    
    # Verify that missing fields warning was logged for missing.json
    assert "missing required fields" in caplog.text
    assert "missing.json" in caplog.text
