# Medical Data Standardisation Pipeline Architecture

```mermaid
flowchart TD
    %% Define styles
    classDef file fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef process fill:#e1f5fe,stroke:#0288d1,stroke-width:2px;
    classDef db fill:#f3e5f5,stroke:#8e24aa,stroke-width:2px;
    classDef ui fill:#e8f5e9,stroke:#388e3c,stroke-width:2px;
    classDef config fill:#fff3e0,stroke:#f57c00,stroke-width:2px;

    %% Components
    A1[Clinic 1 JSON]:::file
    A2[Clinic 2 JSON]:::file
    A3[Clinic N JSON]:::file
    
    subgraph Pipeline [Data Processing Pipeline]
        B[Ingestion Module<br/>(Reads & Validates Schema)]:::process
        C[Standardization Module<br/>(Normalizes Data)]:::process
        D[Validation Module<br/>(Checks Reference Ranges)]:::process
    end

    E[(SQLite Database<br/>medical.db)]:::db
    
    subgraph Configs [Configuration Files]
        F1[test_mapping.json]:::config
        F2[unit_mapping.json]:::config
        F3[reference_range.json]:::config
        F4[medicine_mapping.json]:::config
    end
    
    G[Flask Web Dashboard<br/>(Analytics & Inspector)]:::ui
    H[User / Auditor]:::ui

    %% Connections
    A1 --> B
    A2 --> B
    A3 --> B
    
    B --> C
    C --> D
    D --> E
    
    Configs -.-> C
    F3 -.-> D
    
    E <--> G
    G <--> H
```
