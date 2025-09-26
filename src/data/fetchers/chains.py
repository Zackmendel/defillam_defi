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





def fetch_chains_list():
    """Fetch the list of all available chains from DeFiLlama API"""
    try:
        url = "https://api.llama.fi/chains"
        r = requests.get(url, timeout=30)
        if r.status_code != 200:
            print(f"Failed to fetch chains list. Status: {r.status_code}")
            return None
        return r.json()
    except Exception as e:
        print(f"Error fetching chains list: {str(e)}")
        return None

def fetch_chain_historical(chain):
    # chain string should be used as-is, but encode spaces
    chain_enc = quote_plus(chain)
    url = f"https://api.llama.fi/v2/historicalChainTvl/{chain_enc}"
    r = requests.get(url, timeout=30)
    if r.status_code != 200:
        return None
    try:
        return r.json()
    except:
        return None

def fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.1):
    """
    Fetch historical TVL data for all available chains from DeFiLlama API
    
    Args:
        save_to_file (bool): Whether to save the data to a JSON file
        rate_limit_delay (float): Delay between requests to respect API limits
    
    Returns:
        dict: Dictionary containing all chains historical data
    """
    print("Starting bulk fetch of historical data for all chains...")
    
    # Step 1: Get list of all chains
    print("Fetching list of available chains...")
    chains_list = fetch_chains_list()
    
    if not chains_list:
        print("Failed to fetch chains list. Aborting.")
        return None
    
    print(f"Found {len(chains_list)} chains to process")
    
    # Step 2: Fetch historical data for each chain
    all_chains_historical = {}
    failed_chains = []
    successful_chains = []
    
    for i, chain_info in enumerate(chains_list, 1):
        chain_name = chain_info.get('name', 'Unknown')
        chain_slug = chain_info.get('slug') or chain_info.get('name', '')
        
        print(f"[{i}/{len(chains_list)}] Fetching historical data for: {chain_name}")
        
        try:
            # Try with slug first, then with name
            historical_data = fetch_chain_historical(chain_slug)
            
            if historical_data is None and chain_slug != chain_name:
                # Fallback to chain name if slug failed
                print(f"  Retrying with chain name instead of slug...")
                historical_data = fetch_chain_historical(chain_name)
            
            if historical_data:
                all_chains_historical[chain_name] = {
                    'chain_info': chain_info,
                    'historical_data': historical_data,
                    'data_points': len(historical_data) if isinstance(historical_data, list) else 0,
                    'fetch_timestamp': datetime.now().isoformat()
                }
                successful_chains.append(chain_name)
                print(f"  ✓ Success - {len(historical_data) if isinstance(historical_data, list) else 0} data points")
            else:
                failed_chains.append(chain_name)
                print(f"  ✗ Failed to fetch data")
                
        except Exception as e:
            failed_chains.append(chain_name)
            print(f"  ✗ Error: {str(e)}")
        
        # Rate limiting
        if rate_limit_delay > 0:
            time.sleep(rate_limit_delay)
    
    # Step 3: Save results
    if save_to_file and all_chains_historical:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"all_chains_historical_data_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(all_chains_historical, f, indent=2, ensure_ascii=False)
            print(f"\n📁 Data saved to: {filename}")
        except Exception as e:
            print(f"\n❌ Error saving file: {str(e)}")
    
    # Step 4: Summary
    print(f"\n📊 SUMMARY:")
    print(f"  Total chains: {len(chains_list)}")
    print(f"  Successful: {len(successful_chains)}")
    print(f"  Failed: {len(failed_chains)}")
    
    if failed_chains:
        print(f"\n❌ Failed chains: {', '.join(failed_chains[:10])}")
        if len(failed_chains) > 10:
            print(f"  ... and {len(failed_chains) - 10} more")
    
    return {
        'data': all_chains_historical,
        'summary': {
            'total_chains': len(chains_list),
            'successful': len(successful_chains),
            'failed': len(failed_chains),
            'successful_chains': successful_chains,
            'failed_chains': failed_chains,
            'fetch_timestamp': datetime.now().isoformat()
        }
    }

def create_chains_summary_csv(historical_data_result, filename=None):
    """
    Create a summary CSV with basic stats for each chain
    
    Args:
        historical_data_result: Result from fetch_all_chains_historical()
        filename: Optional filename for the CSV
    """
    if not historical_data_result or 'data' not in historical_data_result:
        print("No historical data to create summary from")
        return None
    
    summary_rows = []
    
    for chain_name, chain_data in historical_data_result['data'].items():
        chain_info = chain_data.get('chain_info', {})
        historical = chain_data.get('historical_data', [])
        
        if isinstance(historical, list) and historical:
            # Calculate basic statistics
            tvl_values = [float(point.get('tvl', 0)) for point in historical if point.get('tvl')]
            if tvl_values:
                current_tvl = tvl_values[-1] if tvl_values else 0
                max_tvl = max(tvl_values)
                min_tvl = min(tvl_values)
                avg_tvl = sum(tvl_values) / len(tvl_values)
                
                summary_rows.append({
                    'chain_name': chain_name,
                    'current_tvl_usd': current_tvl,
                    'max_tvl_usd': max_tvl,
                    'min_tvl_usd': min_tvl,
                    'avg_tvl_usd': avg_tvl,
                    'data_points': len(historical),
                    'first_date': historical[0].get('date') if historical else None,
                    'last_date': historical[-1].get('date') if historical else None,
                    'symbol': chain_info.get('symbol', ''),
                    'gecko_id': chain_info.get('gecko_id', ''),
                    'cmcId': chain_info.get('cmcId', ''),
                })
    
    if summary_rows:
        df = pd.DataFrame(summary_rows)
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chains_summary_{timestamp}.csv"
        
        df.to_csv(filename, index=False)
        print(f"📊 Summary CSV saved to: {filename}")
        return df
    
    return None

# Example usage and demonstration
if __name__ == "__main__":
    print("DeFiLlama All Chains Historical Data Fetcher")
    print("=" * 50)
    
    # Uncomment the line below to run the full fetch
    result = fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.1)
    
    # For demonstration, let's just fetch the chains list
    chains = fetch_chains_list()
    if chains:
        print(f"\nFound {len(chains)} available chains:")
        for i, chain in enumerate(chains[:10], 1):  # Show first 10
            name = chain.get('name', 'Unknown')
            tvl = chain.get('tvl', 0)
            print(f"  {i:2d}. {name:<20} TVL: ${tvl:,.0f}")
        
        if len(chains) > 10:
            print(f"  ... and {len(chains) - 10} more chains")
        
        print(f"\nTo fetch historical data for all chains, uncomment the fetch line in the code.")
    else:
        print("Failed to fetch chains list")
        
# Simple test with one chain
# print("\nTesting with Ethereum:")
# eth_data = fetch_chain_historical("ethereum")
# if eth_data and isinstance(eth_data, list):
#     print(f"Ethereum historical data: {len(eth_data)} data points")
#     if eth_data:
#         latest = eth_data[-1]
#         print(f"Latest TVL: ${latest.get('tvl', 0):,.0f}")
# else:
#     print("Failed to fetch Ethereum data")