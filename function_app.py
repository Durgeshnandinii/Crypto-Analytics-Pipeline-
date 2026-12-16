import os
import json
import logging
import datetime

import requests
import azure.functions as func
from azure.storage.blob import BlobServiceClient

# Initialize Function App
app = func.FunctionApp()

# CoinGecko API
URL = "https://api.coingecko.com/api/v3/coins/markets"


@app.timer_trigger(
    schedule="%TIMER_SCHEDULE%",
    arg_name="timer",
    run_on_startup=False
)
def coin_market_data(timer: func.TimerRequest) -> None:

    logging.info("Crypto market data collection started")

    # Read environment variables
    api_key = os.environ.get("CG_KEY")
    storage_connection = os.environ.get(
        "AzureWebJobsStorage"
    )

    if not api_key:
        raise ValueError("CG_KEY is missing")

    if not storage_connection:
        raise ValueError("Storage connection is missing")

    # API parameters
    params = {
        "vs_currency": "usd",
        "ids": "bitcoin,ethereum,solana,tether,binancecoin,ripple,chainlink,dogecoin,hyperliquid",
        "order": "market_cap_desc",
        "per_page": 100,
        "page": 1
    }

    # API authentication
    headers = {
        "x-cg-demo-api-key": api_key
    }

    # Fetch data
    response = requests.get(
        URL,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    coins = response.json()

    if not isinstance(coins, list):
        raise ValueError("Unexpected API response")

    # Ingestion timestamp
    ingestion_time = datetime.datetime.now(
        datetime.timezone.utc
    ).isoformat()

    # Prepare raw JSON payload
    raw_data = {
        "ingestion_time": ingestion_time,
        "source": "coingecko",
        "vs_currency": "usd",
        "data": coins
    }

    # Convert JSON to bytes
    json_bytes = json.dumps(
        raw_data,
        indent=2
    ).encode("utf-8")

    # Unique blob filename
    timestamp = datetime.datetime.now(
        datetime.timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    blob_name = f"coingecko/raw/{timestamp}.json"

    # Connect to Azure Blob Storage
    blob_service = BlobServiceClient.from_connection_string(
        storage_connection
    )

    blob_client = blob_service.get_blob_client(
        container="raw",
        blob=blob_name
    )

    # Upload JSON
    blob_client.upload_blob(
        json_bytes,
        overwrite=False
    )

    logging.info(
        "Successfully saved %s coins to Azure Blob Storage",
        len(coins)
    )