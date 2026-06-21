# Local Data Lake (Excel to Parquet with DuckDB)

A highly efficient local analytical database and data lake system. It automatically processes batch or single Excel files, converts them into compressed Parquet format, and indexes them with Hive partitioning (`year` and `month`) using DuckDB. 

## Workflow Overview

```mermaid
graph TD
    A[Excel Source Folder] -->|Glob / Batch File Processing| B(Excel to Parquet All in One.py)
    A_Single[Single Excel File] -->|Incremental Processing| B_Single(EXCEL TO PARQUET ONE BY ONE.py)
    B & B_Single -->|DuckDB Spatial Extension st_read| C[Convert & Partition by Year/Month]
    C -->|Output Target Directory| D[Structured Hive Parquet Storage]
    D -->|Virtual Directory Mounting| E(Query.py)
    E -->|Fast Analytical Queries| F[DuckDB Database View & Results]
```

1. **Extraction**: Read files via DuckDB's Spatial extension `st_read` to parse Excel sheets directly without loading them fully in memory.
2. **Hive Partitioning**: Dynamically parse dates to establish a standard `/year=YYYY/month=MM/` directory structure.
3. **Querying**: Mount the virtual parquet directory using a relational view, enabling lightning-fast analytical SQL queries directly on the filesystem.

---

## Installation & Setup

### Prerequisites
1. **Python 3.8+**
2. **DuckDB Spatial extension** (automatically installed and loaded by scripts).

### Dependencies Installation
Install requirements via `pip`:
```bash
pip install duckdb pandas python-dotenv
```

---

## Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Configure `.env` with your system's directory locations and database parameters:
   - `FOLDER_EXCEL`: Directory containing source Excel sheets.
   - `FILE_EXCEL`: File path to a specific Excel spreadsheet.
   - `FOLDER_MASTER_HIVE`: Target directory to save partitioned Parquet files.
   - `DB_PATH`: Analytical database connection filename.

---

## Usage

### Batch Convert Folder
Process multiple Excel files into a partitioned master parquet store:
```bash
python "Excel to Parquet All in One.py"
```

### Incremental / Single File Convert
Convert one specific file to merge into the partitioned master parquet store:
```bash
python "EXCEL TO PARQUET ONE BY ONE.py"
```

### Querying
Examine and run analytical aggregate queries on your local partitioned data store:
```bash
python Query.py
```
