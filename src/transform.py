import pandas as pd
from decimal import Decimal
from decimal import Decimal, InvalidOperation

def transform_swaps(swaps):
    """
    Convert raw swap records into a pandas DataFrame.

    Parameters:
        swaps (list): List of dictionaries containing swap records.

    Returns:
        pd.DataFrame: Swap records as a DataFrame.
    """
    if not swaps:
        raise ValueError('No swap records provided')

    df = pd.DataFrame(swaps)

    required_columns = [
        'id',
        'timestamp',
        'sender',
        'recipient',
        'amount0',
        'amount1',
        'amountUSD'
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(f'Missing required columns: {missing_columns}')

    df = df[required_columns]

    df['timestamp'] = pd.to_datetime(
        df['timestamp'].astype('int64'),
        unit='s',
        utc=True,
        errors='raise'
    )

    amount_columns = ['amount0', 'amount1', 'amountUSD']

    for col in amount_columns:
        try:
            df[col] = df[col].apply(Decimal)
        except InvalidOperation as e:
            raise ValueError(
                f'Invalid financial value detected in column: {col}'
            ) from e

    # Check for missing values
    if df.isnull().any().any():
        raise ValueError('Swap data contains missing values')

    address_columns = ['sender', 'recipient']

    for col in address_columns:
        if df[col].str.strip().eq('').any():
            raise ValueError(f'Swap records contain empty values in {col}')

    # Check swap IDs
    if df['id'].str.strip().eq('').any():
        raise ValueError('Swap records contain empty IDs')
    
    # Check for duplicate swap IDs
    if df['id'].duplicated().any():
        raise ValueError('Duplicate swap IDs detected')
    
    # Check for invalid financial amountrs
    for col in amount_columns:
        if not df[col].apply(lambda x: x.is_finite()).all():
            raise ValueError(f'Invalid financial values in {col}')

    # Identify records with zero token amounts
    zero_amount_mask = (
        (df['amount0'] == 0) |
        (df['amount1'] == 0)
    )

    rejected_count = zero_amount_mask.sum() 

    if rejected_count > 0:
        print(f"Rejected {rejected_count} records with zero token amounts")

        df = df.loc[~zero_amount_mask].copy()

    # Check remaining token amount signs. 
    valid_signs = (df['amount0'] * df['amount1']) < 0

    if not valid_signs.all():
        raise ValueError('Swap records contain invalid token amount signs')


    return df    