# DEX Activity Data Engineering Pipeline

## Project Overview

A Python data engineering project for collecting, validating and storing decentralised exchange (DEX) activity from blockchain data.

The project focuses on Uniswap v3 swap events on Ethereum Mainnet, using The Graph's GraphQL API as the data source and PostgreSQL for persistent storage.

The pipeline is designed to support historical data collection, reliable pagination, data quality validation and reproducible downstream analysis.

## Project Objectives

- Retrieve historical swap data using The Graph's GraphQL API.
- Implement cursor-based pagination for large-scale data extraction.
- Transform and validate blockchain data using Python and pandas.
- Store validated swap records in PostgreSQL.
- Track collection runs, record counts and errors for data lineage.
- Support reproducible historical data collection.

## Technology Stack

- Python 3.13
- GraphQL
- The Graph
- PostgreSQL
- pandas
- psycopg
- requests
- python-dotenv
- Jupyter Notebook
- Git and GitHub

## Dataset

| Attribute | Value |
|---|---|
| DEX | Uniswap v3 |
| Blockchain | Ethereum Mainnet |
| Trading pair | WETH/USDC |
| Pool fee tier | 0.05% |
| Data source | The Graph |

**Pool address:**

`0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640`

The dataset contains individual swap events, including timestamps, sender and recipient addresses, token amounts and USD-denominated swap values.

## Pipeline Architecture

The pipeline consists of four main components:

### 1. Extraction (`extract.py`)

- Queries Uniswap v3 swap events through GraphQL.
- Implements cursor-based pagination using swap IDs.
- Supports configurable batch sizes and maximum record limits.
- Supports historical extraction using timestamp filters.
- Includes API response and error handling.

### 2. Transformation (`transform.py`)

- Converts extracted records into a pandas DataFrame.
- Converts timestamps into UTC datetime values.
- Converts financial values into appropriate decimal types.
- Validates required fields and missing values.
- Checks duplicate IDs and invalid token amounts.
- Rejects records that fail data quality checks.

### 3. Database (`database.py`)

- Connects to PostgreSQL.
- Creates and updates collection-run records.
- Inserts validated swap records.
- Prevents duplicate swap events using their unique IDs.
- Maintains relationships between swap records and collection runs.

### 4. Orchestration (`main.py`)

- Coordinates extraction, transformation and database storage.
- Tracks collection statistics.
- Records successful and failed collection runs.
- Supports both API-extracted and preloaded swap records.

## Database Schema

Two PostgreSQL tables are used:

**`swaps`**

Stores validated swap events, including:

- Unique swap event ID.
- Collection run ID.
- Timestamp.
- Sender and recipient addresses.
- Token amounts.
- USD-denominated swap value.

**`collection_runs`**

Records collection metadata, including:

- Data source and endpoint.
- Pool address and query parameters.
- Historical extraction boundaries.
- Records retrieved, validated, rejected and stored.
- Collection status and error information.

Each swap is associated with its original collection run through a foreign key.

## Historical Data Collection

## Historical Data Collection

### Dataset Overview

The project collects historical swap data from the Uniswap v3 WETH/USDC 0.05% liquidity pool on Ethereum Mainnet using The Graph's GraphQL API.

**Collection period:** 18 December 2025 – 18 December 2026 (UTC)

### Full-Year Extraction

An initial extraction was capped at 50,000 records to test the historical collection pipeline. Subsequent analysis established that approximately 2.17 million swaps were available during the target period, so a full extraction was performed.

The completed extraction (Run 9) produced the following results:

| Metric | Records |
|---|---:|
| Records retrieved | 2,173,737 |
| Records validated | 2,173,473 |
| Records rejected | 264 |
| Records stored | 2,133,733 |

The 264 rejected records contained zero token amounts and were excluded during transformation and validation.

Some validated records already existed in the database from earlier collection runs. PostgreSQL's `ON CONFLICT (id) DO NOTHING` prevented duplicate event IDs from being inserted.

### Database Verification

The final database verification returned:

| Metric | Result |
|---|---:|
| Total swaps in target period | 2,183,729 |
| Unique swap IDs | 2,183,729 |
| Earliest recorded swap | 18 December 2025, 00:00:35 UTC |
| Latest recorded swap | 18 December 2026, 18:43:23 UTC |

The database contains records from multiple collection runs. Previously stored records were retained rather than deleted and recollected.

### Data Quality and Collection Notes

- Swap event IDs are used as primary keys to prevent duplicate records.
- Pagination uses an ID-based cursor to retrieve successive batches.
- Timestamp filters are applied through GraphQL to restrict collection to the target historical period.
- Records are validated and transformed before database insertion.
- Collection runs are tracked in PostgreSQL, including retrieval, validation, rejection and insertion counts.
- The final database contains more than 2.18 million unique swap records.

An earlier independent GraphQL counting exercise returned 2,173,762 swaps, compared with 2,173,737 retrieved during the full extraction. This 25-record difference remains unreconciled and is documented rather than assumed to be resolved.

## Project Structure

```text
dex-activity-project/
├── notebooks/
│   ├── 01_api_exploration.ipynb
│   ├── 02_historical_data_expansion.ipynb
│   └── 03_extract_function_testing.ipynb
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── extract.py
│   ├── main.py
│   └── transform.py
├── .env
├── .gitignore
├── README.md
├── requirements.txt
└── test_api.py
```

## Configuration

Create a `.env` file in the project root containing:

```text
GRAPH_API_KEY=your_graph_api_key
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dex_activity
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Never commit `.env` or expose API keys and database credentials.

## Current Status

### Implemented

- GraphQL API connectivity.
- Cursor-based swap extraction.
- Historical timestamp filtering.
- Configurable extraction batch sizes.
- Data transformation and validation.
- PostgreSQL database integration.
- Collection-run tracking and error recording.
- End-to-end pipeline execution.
- Duplicate handling.
- Initial historical extraction and data quality checks.

### Planned

- Complete full-year historical extraction.
- Improve extraction reliability for large datasets.
- Incremental data collection.
- Expanded automated testing.
- Further data quality and completeness checks.
- Support downstream DEX analytics and machine learning projects.