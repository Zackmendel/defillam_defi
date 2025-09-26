# DeFiLlama All Chains Historical Data Fetcher

This project provides tools to fetch historical TVL (Total Value Locked) data for all available chains from the DeFiLlama API.

## Features

- 📊 Fetch complete list of available chains (418+ chains)
- 📈 Download historical TVL data for all chains
- 🛡️ Built-in error handling and retry logic
- ⏱️ Rate limiting to respect API limits
- 💾 Automatic data saving to JSON and CSV formats
- 📋 Comprehensive summary statistics
- 🔍 Progress tracking and detailed logging

## Quick Start

### 1. Basic Usage

```python
from chains import fetch_all_chains_historical, create_chains_summary_csv

# Fetch historical data for all chains
result = fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.1)

# Create summary CSV with statistics
summary_df = create_chains_summary_csv(result)
```

### 2. Run the Demo Script

```bash
python fetch_all_chains_demo.py
```

### 3. Individual Chain Data

```python
from chains import fetch_chain_historical, fetch_chains_list

# Get list of all available chains
chains = fetch_chains_list()
print(f"Found {len(chains)} chains")

# Fetch data for a specific chain
eth_data = fetch_chain_historical("ethereum")
print(f"Ethereum has {len(eth_data)} historical data points")
```

## Output Files

### JSON File: `all_chains_historical_data_YYYYMMDD_HHMMSS.json`

Contains complete historical data for all chains:

```json
{
  "Ethereum": {
    "chain_info": {
      "name": "Ethereum",
      "slug": "ethereum",
      "tvl": 91804073704,
      "symbol": "ETH",
      "gecko_id": "ethereum"
    },
    "historical_data": [
      {
        "date": 1577836800,
        "tvl": 680000000
      },
      ...
    ],
    "data_points": 2918,
    "fetch_timestamp": "2024-09-22T12:34:56"
  },
  ...
}
```

### CSV File: `chains_summary_YYYYMMDD_HHMMSS.csv`

Summary statistics for each chain:

| chain_name | current_tvl_usd | max_tvl_usd | min_tvl_usd | avg_tvl_usd | data_points | first_date | last_date |
|------------|----------------|-------------|-------------|-------------|-------------|------------|-----------|
| Ethereum   | 91,804,073,704 | 180,000,000,000 | 680,000,000 | 45,000,000,000 | 2918 | 1577836800 | 1726934400 |

## API Rate Limiting

The fetcher includes configurable rate limiting:

- **Fast**: `rate_limit_delay=0.05` (50ms between requests)
- **Standard**: `rate_limit_delay=0.1` (100ms between requests) - **Recommended**
- **Conservative**: `rate_limit_delay=0.2` (200ms between requests)

## Error Handling

The tool handles various error scenarios:

- ✅ API timeouts and connection errors
- ✅ Invalid chain names or slugs
- ✅ Missing or malformed data
- ✅ Rate limit responses
- ✅ File writing permissions

## Performance

**Estimated execution time** (for ~418 chains):
- Fast mode: ~3-5 minutes
- Standard mode: ~5-8 minutes  
- Conservative mode: ~8-12 minutes

**Data size**: 
- JSON file: ~50-200 MB (depending on chain count and history length)
- CSV file: ~50-100 KB

## Example Output

```
🚀 Starting bulk fetch of ALL chains historical data...
==================================================

Fetching list of available chains...
Found 418 chains to process

[1/418] Fetching historical data for: Harmony
  ✓ Success - 1245 data points
[2/418] Fetching historical data for: Aurora  
  ✓ Success - 892 data points
[3/418] Fetching historical data for: Ink
  ✗ Failed to fetch data
...

📊 SUMMARY:
  Total chains: 418
  Successful: 385
  Failed: 33

📁 Data saved to: all_chains_historical_data_20240922_123456.json
📊 Summary CSV saved to: chains_summary_20240922_123456.csv

✅ Bulk fetch completed successfully!
```

## Dependencies

```python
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
```

## Available Functions

### Core Functions

- `fetch_chains_list()`: Get list of all available chains
- `fetch_chain_historical(chain)`: Get historical data for one chain
- `fetch_all_chains_historical()`: Bulk fetch all chains historical data
- `create_chains_summary_csv()`: Create summary statistics CSV

### Key Parameters

- `save_to_file` (bool): Whether to save data to JSON file
- `rate_limit_delay` (float): Delay between API requests in seconds
- `filename` (str): Custom filename for CSV output

## Chain Information Available

Each chain includes:
- Name and slug
- Current TVL in USD
- Symbol and token information
- CoinGecko ID and CoinMarketCap ID
- Historical TVL data with timestamps
- Data quality metrics (number of data points, date range)

## Use Cases

1. **Research & Analytics**: Historical DeFi adoption analysis
2. **Data Science**: Time series analysis of blockchain TVL
3. **Investment Research**: Cross-chain TVL comparison and trends  
4. **Academic Studies**: DeFi ecosystem growth patterns
5. **Dashboard Creation**: Real-time DeFi monitoring applications

## Tips

1. **Start Small**: Test with a few chains first using the individual fetch function
2. **Monitor Progress**: Watch the console output for failed chains
3. **Check File Sizes**: JSON files can be large - ensure sufficient disk space
4. **Rate Limiting**: Use conservative delays if you encounter API errors
5. **Data Validation**: Always check the summary statistics for data quality

---

Happy analyzing! 📊🚀
