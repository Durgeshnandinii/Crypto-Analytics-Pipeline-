import os
import json
import requests

# Read API key
api_key = os.environ.get("CG_KEY")

if not api_key:
    raise ValueError("CG_KEY environment variable is missing")

# CoinGecko API URL
url = "https://api.coingecko.com/api/v3/coins/markets"

# Request parameters
params = {
    "vs_currency": "usd",
    "ids": "bitcoin,ethereum,solana,tether,binancecoin,ripple,chainlink,dogecoin,hyperliquid,cardano",
    "per_page": 10,
    "page": 1
}

# API authentication
headers = {
    "x-cg-demo-api-key": api_key
}

# Send request
response = requests.get(
    url,
    params=params,
    headers=headers,
    timeout=30
)

# Check HTTP response
print("Status Code:", response.status_code)

response.raise_for_status()

# Convert JSON response into Python data
data = response.json()

print("Total Coins Received:", len(data))

# Display first coin
print("\nFirst Coin:")
print(json.dumps(data[0], indent=2))

# Save complete response
with open("sample.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=2)

print("\nSample JSON saved successfully!")
