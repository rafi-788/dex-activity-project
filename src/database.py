import psycopg
import os
from dotenv import load_dotenv

def get_connection():
    """
    Establish and return a connection to the PostgreSQL database.
    """

    load_dotenv()

    connection = psycopg.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD')
    )

    return connection

def create_collection_run(
        connection,
        data_source,
        endpoint,
        pool_address,
        query_parameters=None,
        git_commit=None
        ):
    """
    Create a new collection-run record.

    Returns:
        int: The ID of the newly created collection run.
    """

    query = """
        INSERT INTO collection_runs (
            data_source,
            endpoint,
            pool_address,
            query_parameters,
            git_commit
        )
        VALUES (%s, %s, %s, %s, %s)
        RETURNING run_id;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (
                data_source,
                endpoint,
                pool_address,
                psycopg.types.json.Jsonb(query_parameters)
                if query_parameters is not None else None,
                git_commit
            )
        )

        run_id = cursor.fetchone()[0]

    connection.commit()

    return run_id

def update_collection_run(
    connection,
    run_id,
    records_retrieved,
    records_validated,
    records_rejected,
    records_stored,
    status,
    error_message=None,
    historical_start=None,
    historical_end=None
):
    """
    Update collection-run statistics and final status.
    """

    query = """
        UPDATE collection_runs
        SET
            records_retrieved = %s,
            records_validated = %s,
            records_rejected = %s,
            records_stored = %s,
            status = %s,
            error_message = %s,
            historical_start = %s,
            historical_end = %s,
            collection_completed_at = NOW()
        WHERE run_id = %s;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (
                records_retrieved,
                records_validated,
                records_rejected,
                records_stored,
                status,
                error_message,
                historical_start,
                historical_end,
                run_id
            )
        )

    connection.commit()

def insert_swaps(connection, df, run_id):
    """
    Insert validated swap records into PostgreSQL.

    Returns:
        int: Number of records inserted.
    """

    query = """
        INSERT INTO swaps (
            id,
            run_id,
            timestamp,
            sender,
            recipient,
            amount0,
            amount1,
            amount_usd
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING;
    """

    records = [
        (
            row.id,
            run_id,
            row.timestamp,
            row.sender,
            row.recipient,
            row.amount0,
            row.amount1,
            row.amountUSD
        )
        for row in df.itertuples(index=False)
    ]

    with connection.cursor() as cursor:
        cursor.executemany(query, records)
        inserted_count = cursor.rowcount

    connection.commit()

    return inserted_count