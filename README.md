# Medical Data Standardisation Pipeline for Veritas Claims Analytics

A robust, modular data engineering pipeline built to ingest, standardize, validate, and visualize fragmented clinical JSON reports from various hospitals. 

## 🚀 Project Overview
Veritas Claims Analytics requires a unified platform to standardize medical data across multiple clinics. This pipeline automatically parses JSON records, standardizes nomenclatures (e.g., mapping "Hb" to "Hemoglobin"), extracts numeric values, flags physiological outliers, safely persists them into a SQL database, and provides a professional UI for medical auditors to inspect the results.

## ✨ Features
- **Resilient Data Ingestion**: Recursively scans directories for JSON files, handling malformed data seamlessly with structured logging.
- **Data Standardization**: Employs configurable JSON mappings to normalize test names, genders, dates (ISO 8601), and units.
- **Intelligent Validation**: Flags records as `Within Range`, `Above Range`, `Below Range`, `Outlier`, or `Invalid` based on demographic-specific reference ranges.
- **Idempotent Storage**: Utilizes SQLite with unique constraints (`ON CONFLICT DO NOTHING`) to ensure pipeline reruns never duplicate data.
- **Interactive Dashboard**: A responsive Flask + Bootstrap web interface displaying real-time aggregated metrics, clinic statistics, and a searchable Record Inspector.

## 📁 Folder Structure
```
Medical-Data-Standardisation/
│
├── src/
│   ├── ingestion.py       # JSON reading and schema validation
│   ├── standardization.py # Data normalization logic
│   ├── validation.py      # Reference range checks and outlier flagging
│   ├── database.py        # SQLite access layer and idempotency logic
│   └── app.py             # Flask Web Application
│
├── config/
│   ├── test_mapping.json     # Dictionary mapping synonyms to standard names
│   ├── medicine_mapping.json # Medicine normalization
│   ├── unit_mapping.json     # Unit standardizations
│   └── reference_range.json  # Demographic-specific physiological limits
│
├── sample-data/           # Directory for incoming hospital JSON reports
├── database/              # Stores the medical.db SQLite database
├── templates/             # HTML templates (Dashboard, Inspector, Flagged)
├── static/                # Custom CSS styling
├── docs/                  # Architecture and Assumptions documentation
├── tests/                 # Comprehensive pytest suite
├── README.md              # Project documentation
└── requirements.txt       # Python dependencies
```

## 🛠️ Technologies Used
- **Backend & Pipeline**: Python 3.10+
- **Data Processing**: Pandas, Regex
- **Database**: SQLite
- **Web Framework**: Flask
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Testing**: Pytest

## ⚙️ Installation & Setup

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd Medical-Data-Standardisation
   ```

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🏃‍♂️ How to Run the Pipeline & Dashboard

1. **Run the Data Pipeline**: This reads the JSON files, processes them, and inserts them into the database.
```bash
python run_pipeline.py
```

2. **Start the Dashboard**: Launch the Flask application to view the results.
```bash
python src/app.py
```
Then open [http://localhost:5000](http://localhost:5000) in your web browser.

## 🧪 How to Run the Tests

The project includes a robust test suite covering ingestion error handling, standardization algorithms, validation boundary limits, and database deduplication.

Run all unit tests using `pytest`:
```bash
python -m pytest tests/ -v
```

## 🔄 Project Workflow
1. **Hospital -> JSON**: Clinics deposit JSON files into `sample-data/`.
2. **Ingestion**: `ingestion.py` reads, validates schemas, and drops malformed files safely.
3. **Standardization**: `standardization.py` cleanses the data (Dates, Strings -> Floats, Regex Extraction).
4. **Validation**: `validation.py` assesses the numerical result against `config/reference_range.json`.
5. **Database**: `database.py` idempotently inserts the cleansed records into `medical.db`.
6. **Dashboard**: The auditor reviews the metrics via the Flask UI.

## 🎯 Functional & Non-Functional Requirements Addressed
- **Processing large files**: Batch processing via Pandas DataFrames.
- **Easy onboarding**: New clinics only require modifying the `config/*.json` files; zero code changes needed.
- **Fault Tolerance**: Invalid JSONs or missing keys are logged and skipped without crashing the pipeline.
- **Idempotency**: SQLite `UNIQUE` constraints guarantee duplicate runs yield identical database states.
- **Monitoring**: Python's `logging` library is used extensively to track success/failure rates.

## 🔮 Future Enhancements
- Migrate from SQLite to PostgreSQL/BigQuery for concurrent writes.
- Implement Docker for containerized deployment.
- Integrate Apache Airflow for automated scheduled batch runs.
- Add JWT Authentication to the Flask Dashboard.
