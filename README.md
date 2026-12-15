# DEX Activity Analysis

## Project Overview

A Python data engineering project for collecting, validating and storing decentralised exchange (DEX) activity from blockchain data.

The initial implementation focuses on Uniswap v3 swap events on Ethereum Mainnet, using The Graph's GraphQL API as the data source and PostgreSQL for persistent storage.

## Project Objectives

- Retrieve historical swap data using The Graph's GraphQL API.
- Implement cursor-based pagination for data extraction.
- Transform and validate blockchain data using Python and pandas.
- Store validated swap records in PostgreSQL.
- Track collection runs, record counts and errors for data lineage.
- Build a reusable and reproducible data collection pipeline.

## Technology Stack

- Python 3.13
- GraphQL
- The Graph
- PostgreSQL
- pandas
- psycopg
- requests
- python-dotenv
- Git and GitHub

## Dataset

| Attribute | Value |
|---|---|
| DEX | Uniswap v3 |
| Blockchain | Ethereum Mainnet |
| Trading pair | WETH/USDC |
| Pool fee tier | 0.05% |
| Data source | The Graph |

Pool address:

`0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640`

## Pipeline Architecture

The pipeline consists of four main components:

1. **Extraction (`extract.py`)**
   - Queries Uniswap v3 swap events through GraphQL.
   - Implements cursor-based pagination.
   - Supports configurable batch sizes and record limits.

2. **Transformation (`transform.py`)**
   - Converts extracted records into a pandas DataFrame.
   - Converts timestamps and financial values into appropriate data types.
   - Validates required fields, missing values, duplicate IDs and token amounts.

3. **Database (`database.py`)**
   - Connects to PostgreSQL.
   - Creates and updates collection-run records.
   - Inserts validated swap records.
   - Prevents duplicate swap events using their unique IDs.

4. **Orchestration (`main.py`)**
   - Coordinates extraction, transformation and database storage.
   - Tracks collection statistics.
   - Records successful and failed collection runs.

## Database Schema

Two PostgreSQL tables are used:

- `swaps`: Stores validated swap events.
- `collection_runs`: Records collection metadata, statistics, status and errors.

Each swap is associated with its collection run through a foreign key.

## Project Structure

```text
dex-activity-project/
├── notebooks/
│   └── 01_api_exploration.ipynb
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

Implemented and tested:

- GraphQL API connectivity.
- Cursor-based swap extraction.
- Data transformation and validation.
- PostgreSQL database integration.
- Collection-run tracking and error recording.
- End-to-end pipeline execution.
- Duplicate handling.

Future development:

- Historical date-range collection.
- Larger-scale dataset collection.
- Incremental collection.
- Automated testing.
- Expanded data exploration and analysis.