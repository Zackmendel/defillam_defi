import json
import sys

# Debug script to examine data structure
try:
    print("Loading DeFi historical data...")
    with open('../../data/raw/defi_historical_data_20250921_172315.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Total protocols in historical data: {len(data)}")
    
    # Get first few keys
    sample_keys = list(data.keys())[:3]
    print(f"Sample keys: {sample_keys}")
    
    # Examine structure of first entry
    first_key = sample_keys[0]
    first_entry = data[first_key]
    
    print(f"\nStructure of first entry (key: {first_key}):")
    print(f"Top-level keys: {list(first_entry.keys())}")
    
    if 'protocol_info' in first_entry:
        protocol_info = first_entry['protocol_info']
        print(f"Protocol info keys: {list(protocol_info.keys())}")
        print(f"Protocol name: {protocol_info.get('name')}")
        print(f"Protocol category: {protocol_info.get('category')}")
        
    if 'historical_tvl' in first_entry:
        historical_tvl = first_entry['historical_tvl']
        print(f"Historical TVL data points: {len(historical_tvl)}")
        if historical_tvl:
            print(f"Sample historical point: {historical_tvl[0]}")
            print(f"Date type: {type(historical_tvl[0].get('date'))}")
            
    # Check a few more entries to understand patterns
    print(f"\nChecking categories of first 10 protocols:")
    for i, key in enumerate(sample_keys[:10]):
        if key in data:
            category = data[key].get('protocol_info', {}).get('category', 'Unknown')
            name = data[key].get('protocol_info', {}).get('name', 'Unknown')
            historical_count = len(data[key].get('historical_tvl', []))
            print(f"{i+1}. {name} | Category: {category} | Historical points: {historical_count}")
            
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
