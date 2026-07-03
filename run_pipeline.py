import os
import logging
import glob
from src.ingestion import DataIngestion
from src.standardization import DataStandardization
from src.validation import DataValidation
from src.database import Database

# Set up logging for the pipeline runner
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'sample-data')
    config_dir = os.path.join(base_dir, 'config')
    db_path = os.path.join(base_dir, 'database', 'medical.db')
    
    logger.info("--- Starting Medical Data Standardisation Pipeline ---")
    
    # 1. Database Setup
    db = Database(db_path)
    db.setup()
    
    # 2. Ingestion
    logger.info("Stage: Data Ingestion")
    ingestor = DataIngestion(data_dir)
    df = ingestor.read_json_files()
    
    # Count files for analytics
    search_pattern = os.path.join(data_dir, "**", "*.json")
    files_processed = len(glob.glob(search_pattern, recursive=True))
    total_records = len(df)
    
    if df.empty:
        logger.warning("No valid records ingested. Exiting pipeline.")
        db.insert_pipeline_stats(files_processed, 0, 0, 0, 0)
        return
        
    # 3. Standardization
    logger.info("Stage: Data Standardization")
    standardizer = DataStandardization(config_dir)
    df_std = standardizer.standardize(df)
    
    # 4. Validation
    logger.info("Stage: Data Validation")
    validator = DataValidation(config_dir)
    df_val = validator.validate(df_std)
    
    # 5. Database Insertion
    logger.info("Stage: Database Integration")
    stats = db.insert_records(df_val)
    
    # 6. Save Run Metrics to Dashboard
    db.insert_pipeline_stats(
        files_processed=files_processed,
        total_records=total_records,
        failed_records=stats.get('failed', 0),
        duplicate_records=stats.get('duplicates', 0),
        inserted_records=stats.get('inserted', 0)
    )
    
    logger.info("--- Pipeline Execution Complete ---")

if __name__ == "__main__":
    main()
