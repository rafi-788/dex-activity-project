from src.extract import fetch_all_swaps
from src.transform import transform_swaps
from src.database import (
    get_connection,
    create_collection_run,
    update_collection_run,
    insert_swaps
)
import os
import argparse
from dotenv import load_dotenv

def run_pipeline(
    url,
    pool_address,
    batch_size=100,
    max_records=None,
    git_commit=None,
    start_timestamp=None,
    end_timestamp=None,
    preloaded_swaps=None
):
    """
    Run the complete DEX data collection pipeline.

    Extract swaps, validate and transform them,
    then store them in PostgreSQL.

    Returns:
        dict: Summary of the collection run.
    """

    connection = get_connection()

    run_id = None
    records_retrieved = 0
    records_validated = 0
    records_stored = 0

    endpoint = (
        "https://gateway.thegraph.com/api/[REDACTED]/"
        "subgraphs/id/5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV"
    )

    query_parameters = {
        "batch_size": batch_size,
        "max_records": max_records,
        "start_timestamp": start_timestamp,
        "end_timestamp": end_timestamp
    }

    try:
        run_id = create_collection_run(
            connection,
            data_source="The Graph",
            endpoint=endpoint,
            pool_address=pool_address,
            query_parameters=query_parameters,
            git_commit=git_commit
        )

        if preloaded_swaps is None:
            swaps = fetch_all_swaps(
                url,
                pool_address,
                batch_size=batch_size,
                max_records=max_records,
                start_timestamp=start_timestamp,
                end_timestamp=end_timestamp
            )
        else:
            swaps = preloaded_swaps

        records_retrieved = len(swaps)

        df = transform_swaps(swaps)

        records_validated = len(df)

        records_stored = insert_swaps(
            connection,
            df,
            run_id
        )

        update_collection_run(
            connection,
            run_id=run_id,
            records_retrieved=records_retrieved,
            records_validated=records_validated,
            records_rejected=records_retrieved - records_validated,
            records_stored=records_stored,
            status="success",
            historical_start=df["timestamp"].min(),
            historical_end=df["timestamp"].max()
        )

        return {
            "run_id": run_id,
            "status": "success",
            "records_retrieved": records_retrieved,
            "records_validated": records_validated,
            "records_stored": records_stored
        }

    except Exception as error:

        connection.rollback()

        if run_id is not None:
            update_collection_run(
                connection,
                run_id=run_id,
                records_retrieved=records_retrieved,
                records_validated=records_validated,
                records_rejected=records_retrieved - records_validated,
                records_stored=records_stored,
                status="failed",
                error_message=str(error)
            )

        raise

    finally:
        connection.close()


def main():

    load_dotenv()

    api_key = os.getenv("GRAPH_API_KEY")

    if not api_key:
        raise ValueError("GRAPH_API_KEY not found in .env file")

    url = (
        f"https://gateway.thegraph.com/api/{api_key}/"
        "subgraphs/id/5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV"
    )

    pool_address = "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"

    parser = argparse.ArgumentParser(
        description="Collect Uniswap v3 swap data"
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=100
    )

    parser.add_argument(
        "--max-records",
        type=int,
        default=None
    )

    args = parser.parse_args()

    result = run_pipeline(
        url=url,
        pool_address=pool_address,
        batch_size=args.batch_size,
        max_records=args.max_records
    )

    print("\nPipeline completed:")
    print(result)


if __name__ == "__main__":
    main()