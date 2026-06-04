# Azentrix Fullstack Task 1 - Automated ETL Pipeline

This repository contains the backend database and automated ETL pipeline component of the Azentrix Fullstack project. The pipeline extracts user data from a public REST API, performs transformation/normalization using Pandas, saves data in JSON/CSV formats, loads it into an SQLite database, and schedules it to run automatically.

---

## 📂 Folder Structure

```
Azentrix-fullstack-task1/
│
├── data/                    # Local storage for raw and processed datasets
│   ├── users.json           # Raw JSON data fetched from REST API
│   ├── transformed_users.json # Transformed user records (JSON format)
│   └── transformed_users.csv  # Transformed user records (CSV format)
│
├── database/                # SQLite database directory
│   └── users.db             # SQLite database housing the transformed 'users' table
│
├── logs/                    # Application event traces
│   └── pipeline.log         # Pipeline execution logs (SUCCESS/FAILURE, timestamp, rows)
│
├── screenshots/             # Pipeline visualization assets
│   ├── architecture-diagram.png # ETL Flow Architecture diagram
│   ├── pipeline-execution.png   # Terminal manual validation screenshot
│   ├── sqlite-database.png      # Database browser loaded records screenshot
│   └── pipeline-log.png         # pipeline.log file execution traces screenshot
│
├── main.py                  # ETL Pipeline script (standalone one-shot execution)
├── scheduler.py             # Pipeline Scheduler (daemon running every 24 hours)
├── requirements.txt         # Project package dependencies (pandas, requests, apscheduler)
└── README.md                # Project documentation
```

---

## 🛠️ Getting Started & Setup

### 1. Prerequisites
- Python 3.8 or above installed on your system.

### 2. Installation
Install the project dependencies defined in [requirements.txt](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/requirements.txt):
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run

### Option A: Run ETL Pipeline Once (Standalone)
To execute a single run of the ETL pipeline (fetching, transforming, and saving data immediately):
```bash
python main.py
```

### Option B: Run Scheduled Pipeline (Production Daemon)
To start the blocking scheduler daemon which executes the pipeline **immediately on startup**, and then continues to run it **every 24 hours**:
```bash
python scheduler.py
```

---

## ⚙️ Detailed ETL Flow

The application executes a robust 6-stage ETL process wrapped in comprehensive exception handling:

### 1. Extract
- Fetches raw JSON user records from the public REST API at `https://jsonplaceholder.typicode.com/users`.
- Saves raw data to [data/users.json](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/data/users.json).

### 2. Transform & Flatten
- **Address Flattening**: Extracts nested `address.city` and stores it under a top-level `city` column.
- **Company Flattening**: Extracts nested `company.name` and stores it under a top-level `company` column.
- **Derived Column 1 (`email_domain`)**: Extracts domain suffix from email address (e.g., `sincere@april.biz` ➔ `april.biz`).
- **Derived Column 2 (`website_extension`)**: Extracts top-level domain suffix from website (e.g., `hildegard.org` ➔ `org`).
- **Derived Column 3 (`username_length`)**: Calculates length of username (e.g., `Bret` ➔ `4`).

### 3. Normalize Formats
- Converts `email` strings to lowercase.
- Converts `website` strings to lowercase.
- Converts `name` strings to Title Case (e.g. `LEANNE GRAHAM` ➔ `Leanne Graham`).

### 4. Handle Null Values
- Fills any missing or null values inside the DataFrame with `"Unknown"` using:
  ```python
  df_transformed.fillna("Unknown", inplace=True)
  ```

### 5. Load (SQLite Database)
- Connects to SQLite database at [database/users.db](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/database/users.db).
- Overwrites the `users` table with the newly transformed DataFrame:
  ```python
  df.to_sql("users", conn, if_exists="replace", index=False)
  ```
- Automatically verifies the ingestion by querying and displaying the first 5 records of the newly loaded database table in console.

### 6. Logging
- Saves run status to [logs/pipeline.log](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/logs/pipeline.log).
- **Success Trace**: Logs success timestamp and loaded row count:
  `2026-06-04 23:15:10 - INFO - SUCCESS - Rows Loaded: 10`
- **Failure Trace**: Catches any exception (e.g., network failure, database lockout) and logs error trace:
  `2026-06-04 23:18:22 - ERROR - FAILED - API Connection Error`

---

## 🎨 Visualizing Pipeline Assets & Validation

Following data engineering best practices, below are the flow diagrams, execution traces, database contents, and logs validating the execution of the ETL task.

### Architecture Diagram
Describes the end-to-end flow of data from JSONPlaceholder REST API up to the automated APScheduler trigger and SQLite database ingestion.

![Architecture Diagram](screenshots/architecture-diagram.png)

### Pipeline Execution
Manual one-shot run of `python main.py` displaying the cleaned database record view inside the terminal output.

![Pipeline Execution](screenshots/pipeline-execution.png)

### SQLite Database Output
Transformed users dataset successfully loaded into the SQLite table as seen via DB Browser for SQLite.

![SQLite Database](screenshots/sqlite-database.png)

### Pipeline Logs
Execution logs demonstrating timestamps, pipeline status (SUCCESS/ERROR), and loaded row count entries inside [logs/pipeline.log](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/logs/pipeline.log).

![Pipeline Logs](screenshots/pipeline-log.png)

---

## 🛢️ SQLite Table Schema

The target `users` table created inside [database/users.db](file:///c:/Users/USER/OneDrive/Desktop/abhi/Azentrix-%20fullstack-task1/database/users.db) is structured as follows:

| Column | Data Type | Description |
| :--- | :--- | :--- |
| `id` | INTEGER (PK) | Unique user identifier |
| `name` | TEXT | Standardized name (Title Case) |
| `username` | TEXT | Raw username |
| `email` | TEXT | Standardized email (lowercase) |
| `phone` | TEXT | Contact phone number |
| `website` | TEXT | Standardized website (lowercase) |
| `company` | TEXT | Flattened company name |
| `city` | TEXT | Flattened city name |
| `email_domain` | TEXT | Derived email domain |
| `website_extension` | TEXT | Derived website extension |
| `username_length` | INTEGER | Derived length of username |

---

## 🎯 Task 1 Requirement Checklist

| Requirement | Status | Implementation Details |
| :--- | :---: | :--- |
| Extract from REST API | ✅ | Fetches data from JSONPlaceholder API |
| Handle Null Values | ✅ | Fills missing values with `"Unknown"` |
| Normalize Formats | ✅ | Title Case name, lowercased email/website |
| Derive 3 New Columns | ✅ | `email_domain`, `website_extension`, `username_length` |
| Load into SQLite | ✅ | Loads to `database/users.db` with `if_exists="replace"` |
| Log SUCCESS status | ✅ | Written to `logs/pipeline.log` |
| Log FAILURE status | ✅ | Wrapped in try-except block and logged to `logs/pipeline.log` |
| Log Row Count | ✅ | Logged inside SUCCESS entry |
| Log Timestamp | ✅ | Standard logger timestamp format |
| Schedule Every 24 Hours | ✅ | Managed via APScheduler in `scheduler.py` |
