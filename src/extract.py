import requests

def execute_query(url, query):
    """
    Execute a GraphQL query and return the response data.

    Parameters:
        url (str): GraphQL API endpoint.
        query (str): GraphQL query string.

    Returns:
        dict: Data returned by the GraphQL API.
    """

    try:
        response = requests.post(url, json={'query': query}, timeout=30)
        response.raise_for_status()

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f'API request failed: {e}') from e

    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError as e:
        raise ValueError('API returned an invalid JSON response') from e
    
    if 'errors' in data:
        raise ValueError(f"GraphQL query failed: {data['errors']}")

    if 'data' not in data or data['data'] is None:
        raise ValueError('API response does not contain valid data')
    
    return data['data']

def fetch_swaps(url, pool_address,
                limit=100,
                last_id=None,
                start_timestamp=None, 
                end_timestamp=None):

    cursor_filter = f'id_gt: "{last_id}"' if last_id else ""

    timestamp_filters = []

    if start_timestamp is not None:
        timestamp_filters.append(f'timestamp_gte: {start_timestamp}')

    if end_timestamp is not None:
        timestamp_filters.append(f'timestamp_lte: {end_timestamp}')

    where_filters = [
        f'pool: "{pool_address}"'
    ]

    if cursor_filter:
        where_filters.append(cursor_filter)

    where_filters.extend(timestamp_filters)

    where_clause = "\n".join(where_filters)

    query = f"""
    {{
        swaps(
            first: {limit}
            orderBy: id
            orderDirection: asc
            where: {{
                {where_clause}
            }}
        ) {{
            id
            timestamp
            sender
            recipient
            amount0
            amount1
            amountUSD
        }}
    }}
    """

    result = execute_query(url, query)
    return result["swaps"]



# def fetch_all_swaps(url, pool_address, batch_size=100, max_records=None):

#     if type(batch_size) is not int or batch_size <= 0:
#         raise ValueError('batch_size must be a positive integer')

#     if max_records is not None:
#         if type(max_records) is not int or max_records <= 0:
#             raise ValueError('max_records muust be a positive integer')

#     all_swaps = []
#     last_id = None

#     while True:

#         request_size = batch_size

#         if max_records is not None:
#             remaining = max_records - len(all_swaps)
#             request_size  = min(batch_size, remaining)

#         batch = fetch_swaps(
#             url,
#             pool_address, 
#             limit = request_size,
#             last_id = last_id
#         )

#         if not batch:
#             break

#         all_swaps.extend(batch)

#         new_last_id = batch[-1]['id']

#         if last_id is not None and new_last_id <= last_id:
#             raise RuntimeError('Pagination cursor has not advanced')

#         last_id = new_last_id

#         print(f"Retrieved {len(all_swaps)}")

#         if max_records is not None and len(all_swaps) >= max_records:
#             all_swaps = all_swaps[:max_records]
#             break

#     return all_swaps

def fetch_all_swaps(
    url,
    pool_address,
    batch_size=100,
    max_records=None,
    start_timestamp=None,
    end_timestamp=None
):
    if type(batch_size) is not int or batch_size <= 0:
        raise ValueError('batch_size must be a positive integer')

    if max_records is not None:
        if type(max_records) is not int or max_records <= 0:
            raise ValueError('max_records must be a positive integer')

    all_swaps = []
    last_id = None

    while True:
        request_size = batch_size

        if max_records is not None:
            remaining = max_records - len(all_swaps)
            request_size = min(batch_size, remaining)

        batch = fetch_swaps(
            url,
            pool_address,
            limit=request_size,
            last_id=last_id,
            start_timestamp=start_timestamp,
            end_timestamp=end_timestamp
        )

        if not batch:
            break

        all_swaps.extend(batch)

        new_last_id = batch[-1]['id']

        if last_id is not None and new_last_id <= last_id:
            raise RuntimeError('Pagination cursor has not advanced')

        last_id = new_last_id

        print(f"Retrieved {len(all_swaps):,}")

        if max_records is not None and len(all_swaps) >= max_records:
            break

    return all_swaps