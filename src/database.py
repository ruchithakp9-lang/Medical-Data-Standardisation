import sqlite3
import logging
import os
import pandas as pd
from typing import Dict

logger = logging.getLogger(__name__)

class Database:
    """
    Database access layer for storing medical records.
    Handles schema initialization, idempotent inserts, error handling, 
    and structured logging.
    """
    
    def __init__(self, db_path: str = "database/medical.db"):
        self.db_path = db_path
        self._ensure_dir()

    def _ensure_dir(self):
        """Ensures the directory for the SQLite database exists."""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

    def get_connection(self) -> sqlite3.Connection:
        """Returns a connection to the SQLite database."""
        return sqlite3.connect(self.db_path)

    def setup(self):
        """Initializes the database schema."""
        query = """
        CREATE TABLE IF NOT EXISTS Patient_Report (
            Patient_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT,
            Age INTEGER,
            Gender TEXT,
            Clinic TEXT,
            Date TEXT,
            Test_Name TEXT,
            Result REAL,
            Reference_Range TEXT,
            Unit TEXT,
            Analytics TEXT,
            UNIQUE(Name, Clinic, Date, Test_Name)
        );
        CREATE TABLE IF NOT EXISTS Pipeline_Stats (
            Run_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            Files_Processed INTEGER,
            Total_Records INTEGER,
            Failed_Records INTEGER,
            Duplicate_Records INTEGER,
            Inserted_Records INTEGER
        );
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                # Use executescript to run multiple statements
                cursor.executescript(query)
                conn.commit()
            logger.info(f"Database schema initialized successfully at {self.db_path}.")
        except sqlite3.Error as e:
            logger.error(f"Error setting up database schema: {e}")
            raise

    def insert_records(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Idempotent insertion of DataFrame records into the database.
        Returns a dictionary with insertion statistics.
        """
        stats = {"inserted": 0, "duplicates": 0, "failed": 0}
        
        if df.empty:
            logger.info("No records to insert.")
            return stats
            
        # Ensure expected columns are present, fill missing with None
        expected_cols = [
            "name", "age", "gender", "clinic", "date", 
            "test", "result_value", "range", "unit", "analytics"
        ]
        
        # Prepare records for executemany
        records = []
        for _, row in df.iterrows():
            record = (
                row.get("name") if "name" in df.columns else None,
                row.get("age") if "age" in df.columns else None,
                row.get("gender") if "gender" in df.columns else None,
                row.get("clinic") if "clinic" in df.columns else None,
                row.get("date") if "date" in df.columns else None,
                row.get("test") if "test" in df.columns else None,
                row.get("result_value") if "result_value" in df.columns and pd.notna(row.get("result_value")) else None,
                row.get("range") if "range" in df.columns else None,
                row.get("unit") if "unit" in df.columns else None,
                row.get("analytics") if "analytics" in df.columns else None
            )
            records.append(record)

        query = """
        INSERT INTO Patient_Report (
            Name, Age, Gender, Clinic, Date, Test_Name, Result, Reference_Range, Unit, Analytics
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(Name, Clinic, Date, Test_Name) DO NOTHING;
        """
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.executemany(query, records)
                
                stats["inserted"] = cursor.rowcount
                stats["duplicates"] = len(records) - cursor.rowcount
                conn.commit()
                
            logger.info(f"DB Insert complete. Inserted: {stats['inserted']}, Duplicates ignored: {stats['duplicates']}")
            return stats
            
        except sqlite3.Error as e:
            logger.error(f"Database insertion failed: {e}")
            stats["failed"] = len(records)
            return stats

    def get_all_records(self) -> pd.DataFrame:
        """Retrieves all records from the database as a Pandas DataFrame."""
        query = "SELECT * FROM Patient_Report"
        try:
            with self.get_connection() as conn:
                return pd.read_sql_query(query, conn)
        except sqlite3.Error as e:
            logger.error(f"Failed to fetch records: {e}")
            return pd.DataFrame()

    def insert_pipeline_stats(self, files_processed: int, total_records: int, failed_records: int, duplicate_records: int, inserted_records: int):
        """Stores the statistics of a pipeline run."""
        query = """
        INSERT INTO Pipeline_Stats (Files_Processed, Total_Records, Failed_Records, Duplicate_Records, Inserted_Records)
        VALUES (?, ?, ?, ?, ?)
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (files_processed, total_records, failed_records, duplicate_records, inserted_records))
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to insert pipeline stats: {e}")

    def get_dashboard_stats(self) -> dict:
        """Fetches aggregated statistics for the dashboard."""
        stats = {}
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get pipeline stats (sum over all runs)
                cursor.execute("SELECT SUM(Files_Processed), SUM(Total_Records), SUM(Failed_Records), SUM(Duplicate_Records) FROM Pipeline_Stats")
                pipe_row = cursor.fetchone()
                stats["files_processed"] = pipe_row[0] or 0
                stats["total_processed"] = pipe_row[1] or 0
                stats["failed_records"] = pipe_row[2] or 0
                stats["duplicate_records"] = pipe_row[3] or 0
                
                # Analytics counts
                cursor.execute("SELECT Analytics, COUNT(*) FROM Patient_Report GROUP BY Analytics")
                analytics_counts = dict(cursor.fetchall())
                stats["analytics"] = analytics_counts
                
                # Total DB records
                cursor.execute("SELECT COUNT(*) FROM Patient_Report")
                stats["total_db_records"] = cursor.fetchone()[0]
                
                # Clinic stats
                cursor.execute("SELECT Clinic, COUNT(*) FROM Patient_Report GROUP BY Clinic")
                stats["clinic_stats"] = dict(cursor.fetchall())
                
        except sqlite3.Error as e:
            logger.error(f"Failed to fetch dashboard stats: {e}")
            
        return stats

    def get_flagged_records(self) -> pd.DataFrame:
        """Retrieves records classified as Above Range, Below Range, Outlier, or Invalid."""
        query = "SELECT * FROM Patient_Report WHERE Analytics IN ('Above Range', 'Below Range', 'Outlier', 'Invalid')"
        try:
            with self.get_connection() as conn:
                return pd.read_sql_query(query, conn)
        except sqlite3.Error as e:
            logger.error(f"Failed to fetch flagged records: {e}")
            return pd.DataFrame()
            
    def search_records(self, query: str) -> pd.DataFrame:
        """Searches patient records by Name or Patient_ID."""
        sql = "SELECT * FROM Patient_Report WHERE Name LIKE ? OR Patient_ID = ?"
        try:
            with self.get_connection() as conn:
                return pd.read_sql_query(sql, conn, params=(f"%{query}%", query if query.isdigit() else -1))
        except sqlite3.Error as e:
            logger.error(f"Failed to search records: {e}")
            return pd.DataFrame()
