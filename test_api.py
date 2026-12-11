import os
import requests
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

api_key = os.getenv('GRAPH_API_KEY')

if api_key is None:
    raise ValueError('Graph API key not found')

print('API key successfuly loaded')

subgraph_id = "5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV"

url = f"https://gateway.thegraph.com/api/{api_key}/subgraphs/id/{subgraph_id}"

query = """
{
    swaps(
        first: 5
        orderBy: timestamp
        orderDirection: desc
        where: {
            pool: "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"
        }
    ) {
        id
        timestamp
        sender
        recipient
        amount0
        amount1
        amountUSD
    }
}
"""

response = requests.post(url, json={'query': query})

print('Status code:', response.status_code)

data = response.json()

if 'errors' in data:
    print('GraphQL errors:', data['errors'])
else:
    swaps = data['data']['swaps']
    df = pd.DataFrame(swaps)
    print(df)
    df.info()
    print(df.head())
    print(df.dtypes)

print('Number of swaps:', len(swaps))
print('First swap:')
print(swaps[0])

print('Available fields:')
print(swaps[0].keys())