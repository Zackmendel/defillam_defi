#!/usr/bin/env python3
"""
Demo script to fetch historical data for all chains from DeFiLlama API
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from src.data.fetchers.chains import fetch_all_chains_historical, create_chains_summary_csv
import time

def main():
    print("🚀 Starting bulk fetch of ALL chains historical data...")
    print("This may take several minutes depending on the number of chains")
    print("=" * 60)
    
    # Option 1: Fetch with faster rate (more aggressive, might hit rate limits)
    # result = fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.05)
    
    # Option 2: Fetch with conservative rate limiting (recommended)
    result = fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.1)
    
    # Option 3: Fetch with slower rate (safest for large datasets)
    # result = fetch_all_chains_historical(save_to_file=True, rate_limit_delay=0.2)
    
    if result:
        print("\n✅ Bulk fetch completed successfully!")
        
        # Create a summary CSV with key statistics
        print("\n📊 Creating summary CSV...")
        summary_df = create_chains_summary_csv(result)
        
        if summary_df is not None:
            print("\nTop 10 chains by current TVL:")
            top_chains = summary_df.nlargest(10, 'current_tvl_usd')
            for i, row in top_chains.iterrows():
                name = row['chain_name']
                tvl = row['current_tvl_usd']
                points = row['data_points']
                print(f"  {name:<20} ${tvl:15,.0f} ({points:,} data points)")
        
        print(f"\n🎉 All done! Check the generated files:")
        print(f"  - JSON file with all historical data")
        print(f"  - CSV file with summary statistics")
        
    else:
        print("\n❌ Failed to fetch historical data")

if __name__ == "__main__":
    start_time = time.time()
    main()
    end_time = time.time()
    print(f"\n⏱️  Total execution time: {end_time - start_time:.1f} seconds")
