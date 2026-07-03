# Assumptions Document

## Business Assumptions
- **Universal Standards**: It is assumed that Veritas Claims Analytics operates in an environment where standard ISO 8601 (YYYY-MM-DD) date formats and standard metrics (e.g., g/dL for Hemoglobin) are the single source of truth for claims processing.
- **Reporting Frequency**: We assume the data pipeline will run periodically (e.g., nightly batch processing) rather than real-time streaming, hence the directory-scanning architecture.
- **Data Idempotency**: Running the same clinical report multiple times should not create duplicate entries. Unique constraints are based on the combination of Patient Name, Clinic, Date, and Test Name.

## Technical Assumptions
- **Database**: SQLite is sufficient for the current MVP and assignment scope. For a production deployment, this would be swapped with PostgreSQL or Google BigQuery without changing the core business logic.
- **Environment**: The pipeline assumes a Python 3.10+ environment.
- **Filesystem**: Input JSON files will be placed into the `sample-data` directory (potentially heavily nested).

## Data Assumptions
- **Schema Variance**: JSON schemas may vary between clinics, but at a minimum, they must contain keys mapping to `name`, `gender`, `test`, and `result`.
- **Gender Modalities**: Non-binary or unmapped genders will gracefully degrade to 'Unknown' or 'Other' and fall back to broader biological reference ranges ("All") if available, ensuring records aren't dropped.
- **Measurement Interpretation**: Result strings like `"15 gm/dl"` contain both the magnitude and the metric. If the metric is missing, the default standard unit for that test is assumed.

## Scope Exclusions
- **Authentication/Authorization**: The Flask dashboard does not currently feature user login or role-based access control (RBAC). 
- **Complex NLP Extraction**: Extracting data from unstructured PDF or image-based medical reports (OCR) is outside the scope of this structured JSON pipeline.
- **Automated Deployments (CI/CD)**: Pipeline automation scripts (e.g., GitHub Actions, Docker) are excluded from this MVP deliverable but are architecturally supported.
