import os
import sqlite3
import pytest
import pandas as pd
from src.database import Database

@pytest.fixture
def test_db(tmp_path):
    """Fixture to create an in-memory or temporary database for testing."""
    db_path = tmp_path / "test_medical.db"
    db = Database(str(db_path))
    db.setup()
    return db

def test_database_setup(test_db):
    """Test that the schema is created properly."""
    with test_db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Patient_Report'")
        table = cursor.fetchone()
        assert table is not None
        assert table[0] == 'Patient_Report'

def test_database_insertion(test_db):
    """Test inserting valid records."""
    df = pd.DataFrame([
        {
            "name": "Riya", "age": 25, "gender": "Female", "clinic": "Clinic1",
            "date": "2026-07-03", "test": "Hemoglobin", "result_value": 15.0,
            "range": "12-16", "unit": "g/dL", "analytics": "Within Range"
        }
    ])
    
    stats = test_db.insert_records(df)
    assert stats["inserted"] == 1
    assert stats["duplicates"] == 0
    assert stats["failed"] == 0
    
    # Retrieve and verify
    records = test_db.get_all_records()
    assert len(records) == 1
    assert records.iloc[0]["Name"] == "Riya"
    assert records.iloc[0]["Result"] == 15.0
    assert records.iloc[0]["Analytics"] == "Within Range"

def test_database_idempotency_duplicates(test_db):
    """Test that duplicate inserts are gracefully ignored (idempotency)."""
    df = pd.DataFrame([
        {
            "name": "John", "clinic": "Clinic A", "date": "2026-01-01", 
            "test": "Glucose", "result_value": 90.0
        }
    ])
    
    # First insert should succeed
    stats1 = test_db.insert_records(df)
    assert stats1["inserted"] == 1
    
    # Second insert with identical unique keys should be ignored
    stats2 = test_db.insert_records(df)
    assert stats2["inserted"] == 0
    assert stats2["duplicates"] == 1
    
    # Check total records in DB is still 1
    records = test_db.get_all_records()
    assert len(records) == 1

def test_database_missing_columns(test_db):
    """Test insertion of a DataFrame that is missing some expected columns."""
    df = pd.DataFrame([
        {"name": "MissingColsUser", "test": "Test X"}
    ])
    
    stats = test_db.insert_records(df)
    assert stats["inserted"] == 1
    
    records = test_db.get_all_records()
    assert len(records) == 1
    assert records.iloc[0]["Name"] == "MissingColsUser"
    # Non-provided numeric cols might be NaN or None in pandas df
    assert pd.isna(records.iloc[0]["Age"]) or records.iloc[0]["Age"] is None

def test_database_empty_dataframe(test_db):
    """Test insertion behavior when DataFrame is completely empty."""
    stats = test_db.insert_records(pd.DataFrame())
    assert stats["inserted"] == 0
    assert stats["duplicates"] == 0
