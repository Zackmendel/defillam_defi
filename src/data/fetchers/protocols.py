import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
from collections import defaultdict
import math
from urllib.parse import quote_plus
import json
import os

# Use the most recent protocols data file
import glob
protocol_files = glob.glob("../../data/raw/protocols_data_*.json")
if protocol_files:
    latest_protocol_file = max(protocol_files)
    df = pd.read_json(latest_protocol_file)
else:
    raise FileNotFoundError("No protocols data file found in data/raw/")

# Define the DeFi categories to filter for
defi_categories = [
    "Lending",
    "Liquid Staking",
    "Restaking",
    "Liquid Restaking",
    "Bridge",
    "Canonical Bridge",
    "Cross Chain Bridge",
    "Bridge Aggregator",
    "Basis Trading",
    "Yield",
    "Yield Aggregator",
    "Farm",
    "Leveraged Farming",
    "Yield Lottery",
    "CDP",
    "CDP Manager",
    "Onchain Capital Allocator",
    "Dexs",
    "DEX Aggregator",
    "Derivatives",
    "Prediction Market",
    "Synthetics",
    "Indexes",
    "Insurance",
    "Collateral Management",
    "Algo-Stables",
    "Dual-Token Stablecoin",
    "Partially Algorithmic Stablecoin",
    "Reserve Currency",
    "Stablecoin Issuer",
    "Uncollateralized Lending",
    "RWA",
    "RWA Lending",
    "Treasury Manager",
    "Liquidity manager",
    "Liquidity Automation",
    "Options",
    "Options Vault",
    "Restaked BTC",
    "Decentralized BTC",
    "Anchor BTC",
    "DAO Service Provider",
    "Governance Incentives",
    "Oracle",
    "Liquidations"
]

# Filter the dataframe to only include DeFi categories
defi_df = df[df["category"].isin(defi_categories)]

# Display DeFi protocols with their slugs for easy selection
print("Available DeFi protocols:")
print(defi_df[["name", "category", "slug", "tvl"]].head(10))

def fetch_protocol_detail(protocol_slug):
    """Fetch detailed protocol data including historical TVL"""
    try:
        # Use slug directly (already URL-safe in most cases, but encode for safety)
        slug = quote_plus(str(protocol_slug))
        url = f"https://api.llama.fi/protocol/{slug}"
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"Error fetching protocol detail for {protocol_slug}: {str(e)}")
        return None

def get_defi_protocol_by_name(protocol_name):
    """Find a DeFi protocol by name and return its details"""
    protocol = defi_df[defi_df["name"].str.contains(protocol_name, case=False, na=False)]
    if len(protocol) > 0:
        return protocol.iloc[0]
    else:
        print(f"No DeFi protocol found with name containing: {protocol_name}")
        return None

def get_protocol_historical_data(protocol_slug):
    """Get historical TVL data for a specific protocol"""
    protocol_data = fetch_protocol_detail(protocol_slug)
    if protocol_data and 'tvl' in protocol_data:
        # Convert to DataFrame for easier analysis
        tvl_data = protocol_data['tvl']
        df_historical = pd.DataFrame(tvl_data)
        if not df_historical.empty and 'date' in df_historical.columns:
            df_historical['date'] = pd.to_datetime(df_historical['date'], unit='s')
            df_historical = df_historical.sort_values('date')
        return df_historical, protocol_data
    return None, protocol_data

def fetch_all_defi_historical_data():
    """Fetch historical data for all DeFi protocols and save to JSON file"""
    print(f"Starting to fetch historical data for {len(defi_df)} DeFi protocols...")
    
    all_historical_data = {}
    successful_fetches = 0
    failed_fetches = 0
    
    # Get current timestamp for filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"defi_historical_data_{timestamp}.json"
    
    for index, protocol in defi_df.iterrows():
        protocol_name = protocol['name']
        protocol_slug = protocol['slug']
        
        print(f"Processing {index + 1}/{len(defi_df)}: {protocol_name} ({protocol_slug})")
        
        try:
            # Fetch historical data
            historical_df, full_data = get_protocol_historical_data(protocol_slug)
            
            if historical_df is not None and not historical_df.empty:
                # Convert DataFrame to records for JSON serialization
                historical_records = historical_df.to_dict('records')
                
                # Store both basic info and historical data
                all_historical_data[protocol_slug] = {
                    'protocol_info': {
                        'name': protocol_name,
                        'category': protocol['category'],
                        'slug': protocol_slug,
                        'current_tvl': protocol['tvl'],
                        'description': full_data.get('description', '') if full_data else '',
                        'url': full_data.get('url', '') if full_data else ''
                    },
                    'historical_tvl': historical_records,
                    'fetch_timestamp': timestamp
                }
                successful_fetches += 1
                print(f"✓ Successfully fetched {len(historical_records)} historical records")
            else:
                print(f"✗ No historical data available")
                failed_fetches += 1
                
        except Exception as e:
            print(f"✗ Error fetching data: {str(e)}")
            failed_fetches += 1
            
        # Add a small delay to be respectful to the API
        time.sleep(0.5)
        
        # Save progress every 50 protocols
        if (index + 1) % 50 == 0:
            print(f"Progress checkpoint: {index + 1}/{len(defi_df)} protocols processed")
            print(f"Successful: {successful_fetches}, Failed: {failed_fetches}")
    
    # Save all data to JSON file
    try:
        data_dir = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'raw')
        filepath = os.path.join(data_dir, output_file)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(all_historical_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n🎉 Successfully saved historical data to: {filepath}")
        print(f"📊 Summary:")
        print(f"   - Total protocols processed: {len(defi_df)}")
        print(f"   - Successful fetches: {successful_fetches}")
        print(f"   - Failed fetches: {failed_fetches}")
        print(f"   - Success rate: {(successful_fetches/len(defi_df)*100):.1f}%")
        print(f"   - File size: {os.path.getsize(filepath) / (1024*1024):.2f} MB")
        
        return filepath
        
    except Exception as e:
        print(f"❌ Error saving data to file: {str(e)}")
        return None

def fetch_sample_defi_protocols(limit=5):
    """Fetch historical data for a small sample of DeFi protocols for testing"""
    print(f"Fetching sample data for {limit} DeFi protocols...")
    
    sample_data = {}
    sample_protocols = defi_df.head(limit)
    
    for index, protocol in sample_protocols.iterrows():
        protocol_name = protocol['name']
        protocol_slug = protocol['slug']
        
        print(f"Processing {index + 1}/{limit}: {protocol_name}")
        
        try:
            historical_df, full_data = get_protocol_historical_data(protocol_slug)
            
            if historical_df is not None and not historical_df.empty:
                historical_records = historical_df.to_dict('records')
                
                sample_data[protocol_slug] = {
                    'protocol_info': {
                        'name': protocol_name,
                        'category': protocol['category'],
                        'slug': protocol_slug,
                        'current_tvl': protocol['tvl']
                    },
                    'historical_tvl': historical_records
                }
                print(f"✓ Fetched {len(historical_records)} records")
            else:
                print(f"✗ No data available")
                
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            
        time.sleep(0.5)
    
    return sample_data

# Example usage - uncomment the line you want to run:
# 
# For testing with a small sample (recommended first):
# sample_data = fetch_sample_defi_protocols(5)
# 
# For fetching ALL DeFi protocols (this will take a while!):
fetch_all_defi_historical_data()

print(f"\nReady to fetch historical data for {len(defi_df)} DeFi protocols.")
print("Options:")
print("1. Run 'fetch_sample_defi_protocols(5)' to test with 5 protocols")
print("2. Run 'fetch_all_defi_historical_data()' to fetch all protocols")
print("Note: Fetching all protocols may take 30-60 minutes depending on API response times.")

