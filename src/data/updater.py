#!/usr/bin/env python3
"""
DeFiLlama Data Updater
======================

A unified script to efficiently update both chains and protocols data from DeFiLlama API.
This script can perform incremental updates by checking existing data timestamps.

Features:
- Unified updating for both chains and protocols data
- Incremental updates based on last fetch timestamps
- Smart retry logic and rate limiting
- Progress tracking and detailed logging
- Automatic file management with timestamps
- Configurable update strategies

Author: AI Assistant
Created: 2025-09-22
"""

import json
import os
import time
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
from urllib.parse import quote_plus
import glob
import logging
from collections import defaultdict

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('defillama_update.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DeFiLlamaUpdater:
    """Unified DeFiLlama data updater with incremental update capabilities"""
    
    def __init__(self, 
                 data_dir: str = None,
                 rate_limit_delay: float = 0.1,
                 max_retries: int = 3,
                 force_full_update: bool = False):
        """
        Initialize the updater
        
        Args:
            data_dir: Directory to store data files (defaults to current directory)
            rate_limit_delay: Delay between API requests in seconds
            max_retries: Maximum number of retries for failed requests
            force_full_update: If True, ignores existing data and fetches everything
        """
        self.data_dir = data_dir or os.getcwd()
        self.rate_limit_delay = rate_limit_delay
        self.max_retries = max_retries
        self.force_full_update = force_full_update
        
        # API endpoints
        self.api_base = "https://api.llama.fi"
        self.chains_endpoint = f"{self.api_base}/chains"
        self.protocols_endpoint = f"{self.api_base}/protocols"
        
        # DeFi categories for filtering
        self.defi_categories = [
            "Lending", "Liquid Staking", "Restaking", "Liquid Restaking",
            "Bridge", "Canonical Bridge", "Cross Chain Bridge", "Bridge Aggregator",
            "Basis Trading", "Yield", "Yield Aggregator", "Farm", "Leveraged Farming",
            "Yield Lottery", "CDP", "CDP Manager", "Onchain Capital Allocator",
            "Dexs", "DEX Aggregator", "Derivatives", "Prediction Market",
            "Synthetics", "Indexes", "Insurance", "Collateral Management",
            "Algo-Stables", "Dual-Token Stablecoin", "Partially Algorithmic Stablecoin",
            "Reserve Currency", "Stablecoin Issuer", "Uncollateralized Lending",
            "RWA", "RWA Lending", "Treasury Manager", "Liquidity manager",
            "Liquidity Automation", "Options", "Options Vault", "Restaked BTC",
            "Decentralized BTC", "Anchor BTC", "DAO Service Provider",
            "Governance Incentives", "Oracle", "Liquidations"
        ]
    
    def get_latest_data_files(self) -> Dict[str, Optional[str]]:
        """Find the most recent data files for each data type"""
        files = {
            'chains': None,
            'protocols': None,
            'defi_historical': None
        }
        
        # Find latest chains data file
        chains_pattern = os.path.join(self.data_dir, "all_chains_historical_data_*.json")
        chains_files = glob.glob(chains_pattern)
        if chains_files:
            files['chains'] = max(chains_files, key=os.path.getctime)
        
        # Find latest protocols data file
        protocols_pattern = os.path.join(self.data_dir, "protocols_data_*.json")
        protocols_files = glob.glob(protocols_pattern)
        if protocols_files:
            files['protocols'] = max(protocols_files, key=os.path.getctime)
        
        # Find latest defi historical data file
        defi_pattern = os.path.join(self.data_dir, "defi_historical_data_*.json")
        defi_files = glob.glob(defi_pattern)
        if defi_files:
            files['defi_historical'] = max(defi_files, key=os.path.getctime)
        
        return files
    
    def load_existing_data(self, filepath: str) -> Optional[Dict]:
        """Load existing data from a JSON file"""
        if not filepath or not os.path.exists(filepath):
            return None
        
        try:
            logger.info(f"Loading existing data from: {os.path.basename(filepath)}")
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded data with {len(data)} entries")
            return data
        except Exception as e:
            logger.error(f"Error loading data from {filepath}: {str(e)}")
            return None
    
    def get_last_update_timestamp(self, data: Dict, data_type: str) -> Optional[datetime]:
        """Extract the last update timestamp from existing data"""
        if not data:
            return None
        
        try:
            if data_type == 'chains':
                # For chains data, look for the most recent fetch_timestamp
                timestamps = []
                for chain_name, chain_data in data.items():
                    if isinstance(chain_data, dict) and 'fetch_timestamp' in chain_data:
                        timestamps.append(datetime.fromisoformat(chain_data['fetch_timestamp']))
                return max(timestamps) if timestamps else None
            
            elif data_type == 'defi_historical':
                # For DeFi historical data, look for the most recent fetch_timestamp
                timestamps = []
                for protocol_slug, protocol_data in data.items():
                    if isinstance(protocol_data, dict) and 'fetch_timestamp' in protocol_data:
                        timestamps.append(datetime.fromisoformat(protocol_data['fetch_timestamp']))
                return max(timestamps) if timestamps else None
            
            elif data_type == 'protocols':
                # For protocols data, use file modification time as there's no timestamp in the data
                latest_files = self.get_latest_data_files()
                if latest_files['protocols']:
                    return datetime.fromtimestamp(os.path.getctime(latest_files['protocols']))
                return None
        
        except Exception as e:
            logger.error(f"Error extracting timestamp from {data_type} data: {str(e)}")
            return None
    
    def should_update_data(self, data_type: str, last_update: Optional[datetime]) -> bool:
        """Determine if data should be updated based on last update time"""
        if self.force_full_update:
            logger.info(f"Force update enabled for {data_type}")
            return True
        
        if not last_update:
            logger.info(f"No previous data found for {data_type}, full update needed")
            return True
        
        # Update if data is older than 24 hours
        update_threshold = datetime.now() - timedelta(hours=24)
        needs_update = last_update < update_threshold
        
        if needs_update:
            age_hours = (datetime.now() - last_update).total_seconds() / 3600
            logger.info(f"{data_type} data is {age_hours:.1f} hours old, update needed")
        else:
            logger.info(f"{data_type} data is recent, skipping update")
        
        return needs_update
    
    def fetch_with_retry(self, url: str, description: str = "") -> Optional[Dict]:
        """Fetch data from API with retry logic"""
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Fetching {description}: {url}")
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/{self.max_retries} failed for {description}: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"All attempts failed for {description}")
                    return None
    
    def fetch_chains_list(self) -> Optional[List[Dict]]:
        """Fetch the list of all available chains"""
        return self.fetch_with_retry(self.chains_endpoint, "chains list")
    
    def fetch_protocols_list(self) -> Optional[List[Dict]]:
        """Fetch the list of all available protocols"""
        return self.fetch_with_retry(self.protocols_endpoint, "protocols list")
    
    def fetch_chain_historical(self, chain_identifier: str) -> Optional[List[Dict]]:
        """Fetch historical TVL data for a specific chain"""
        chain_enc = quote_plus(chain_identifier)
        url = f"{self.api_base}/v2/historicalChainTvl/{chain_enc}"
        return self.fetch_with_retry(url, f"chain historical data for {chain_identifier}")
    
    def fetch_protocol_detail(self, protocol_slug: str) -> Optional[Dict]:
        """Fetch detailed protocol data including historical TVL"""
        slug = quote_plus(str(protocol_slug))
        url = f"{self.api_base}/protocol/{slug}"
        return self.fetch_with_retry(url, f"protocol detail for {protocol_slug}")
    
    def update_chains_data(self, existing_data: Optional[Dict] = None) -> Optional[Dict]:
        """Update chains data with incremental logic"""
        logger.info("Starting chains data update...")
        
        # Get list of all chains
        chains_list = self.fetch_chains_list()
        if not chains_list:
            logger.error("Failed to fetch chains list")
            return None
        
        logger.info(f"Found {len(chains_list)} chains to process")
        
        # Initialize data structure
        all_chains_data = existing_data.copy() if existing_data else {}
        
        # Track progress
        updated_chains = []
        failed_chains = []
        skipped_chains = []
        
        for i, chain_info in enumerate(chains_list, 1):
            chain_name = chain_info.get('name', 'Unknown')
            chain_slug = chain_info.get('slug') or chain_info.get('name', '')
            
            logger.info(f"[{i}/{len(chains_list)}] Processing: {chain_name}")
            
            # Check if we should skip this chain (if we have recent data)
            if (not self.force_full_update and 
                chain_name in all_chains_data and 
                'fetch_timestamp' in all_chains_data[chain_name]):
                
                last_fetch = datetime.fromisoformat(all_chains_data[chain_name]['fetch_timestamp'])
                if datetime.now() - last_fetch < timedelta(hours=24):
                    logger.debug(f"  Skipping {chain_name} (recent data)")
                    skipped_chains.append(chain_name)
                    continue
            
            try:
                # Try with slug first, then with name
                historical_data = self.fetch_chain_historical(chain_slug)
                
                if historical_data is None and chain_slug != chain_name:
                    logger.debug(f"  Retrying with chain name instead of slug...")
                    historical_data = self.fetch_chain_historical(chain_name)
                
                if historical_data:
                    all_chains_data[chain_name] = {
                        'chain_info': chain_info,
                        'historical_data': historical_data,
                        'data_points': len(historical_data) if isinstance(historical_data, list) else 0,
                        'fetch_timestamp': datetime.now().isoformat()
                    }
                    updated_chains.append(chain_name)
                    logger.info(f"  ✓ Success - {len(historical_data) if isinstance(historical_data, list) else 0} data points")
                else:
                    failed_chains.append(chain_name)
                    logger.warning(f"  ✗ Failed to fetch data")
                    
            except Exception as e:
                failed_chains.append(chain_name)
                logger.error(f"  ✗ Error: {str(e)}")
            
            # Rate limiting
            if self.rate_limit_delay > 0:
                time.sleep(self.rate_limit_delay)
        
        # Summary
        logger.info(f"\nChains update summary:")
        logger.info(f"  Total chains: {len(chains_list)}")
        logger.info(f"  Updated: {len(updated_chains)}")
        logger.info(f"  Skipped (recent): {len(skipped_chains)}")
        logger.info(f"  Failed: {len(failed_chains)}")
        
        return all_chains_data
    
    def update_protocols_data(self) -> Optional[List[Dict]]:
        """Update protocols list data"""
        logger.info("Starting protocols data update...")
        
        protocols_data = self.fetch_protocols_list()
        if not protocols_data:
            logger.error("Failed to fetch protocols list")
            return None
        
        logger.info(f"Successfully fetched {len(protocols_data)} protocols")
        return protocols_data
    
    def update_defi_historical_data(self, existing_data: Optional[Dict] = None) -> Optional[Dict]:
        """Update DeFi protocols historical data with incremental logic"""
        logger.info("Starting DeFi historical data update...")
        
        # First get/update the protocols list
        protocols_data = self.update_protocols_data()
        if not protocols_data:
            logger.error("Cannot update DeFi historical data without protocols list")
            return None
        
        # Filter for DeFi protocols
        defi_protocols = [p for p in protocols_data if p.get('category') in self.defi_categories]
        logger.info(f"Found {len(defi_protocols)} DeFi protocols out of {len(protocols_data)} total")
        
        # Initialize data structure
        all_defi_data = existing_data.copy() if existing_data else {}
        
        # Track progress
        updated_protocols = []
        failed_protocols = []
        skipped_protocols = []
        
        for i, protocol in enumerate(defi_protocols, 1):
            protocol_name = protocol['name']
            protocol_slug = protocol['slug']
            
            logger.info(f"[{i}/{len(defi_protocols)}] Processing: {protocol_name}")
            
            # Check if we should skip this protocol (if we have recent data)
            if (not self.force_full_update and 
                protocol_slug in all_defi_data and 
                'fetch_timestamp' in all_defi_data[protocol_slug]):
                
                last_fetch = datetime.fromisoformat(all_defi_data[protocol_slug]['fetch_timestamp'])
                if datetime.now() - last_fetch < timedelta(hours=24):
                    logger.debug(f"  Skipping {protocol_name} (recent data)")
                    skipped_protocols.append(protocol_name)
                    continue
            
            try:
                # Fetch detailed protocol data
                protocol_detail = self.fetch_protocol_detail(protocol_slug)
                
                if protocol_detail and 'tvl' in protocol_detail:
                    # Convert TVL data to records
                    tvl_data = protocol_detail['tvl']
                    if isinstance(tvl_data, list):
                        historical_records = []
                        for point in tvl_data:
                            if isinstance(point, dict) and 'date' in point:
                                historical_records.append({
                                    'date': point['date'],
                                    'tvl': point.get('totalLiquidityUSD', point.get('tvl', 0))
                                })
                        
                        all_defi_data[protocol_slug] = {
                            'protocol_info': {
                                'name': protocol_name,
                                'category': protocol['category'],
                                'slug': protocol_slug,
                                'current_tvl': protocol.get('tvl', 0),
                                'description': protocol_detail.get('description', ''),
                                'url': protocol_detail.get('url', ''),
                                'symbol': protocol_detail.get('symbol', ''),
                                'chains': protocol_detail.get('chains', [])
                            },
                            'historical_tvl': historical_records,
                            'fetch_timestamp': datetime.now().isoformat()
                        }
                        updated_protocols.append(protocol_name)
                        logger.info(f"  ✓ Success - {len(historical_records)} historical records")
                    else:
                        failed_protocols.append(protocol_name)
                        logger.warning(f"  ✗ Invalid TVL data format")
                else:
                    failed_protocols.append(protocol_name)
                    logger.warning(f"  ✗ No historical data available")
                    
            except Exception as e:
                failed_protocols.append(protocol_name)
                logger.error(f"  ✗ Error: {str(e)}")
            
            # Rate limiting
            if self.rate_limit_delay > 0:
                time.sleep(self.rate_limit_delay)
            
            # Progress checkpoint every 50 protocols
            if i % 50 == 0:
                logger.info(f"Progress checkpoint: {i}/{len(defi_protocols)} protocols processed")
        
        # Summary
        logger.info(f"\nDeFi historical data update summary:")
        logger.info(f"  Total DeFi protocols: {len(defi_protocols)}")
        logger.info(f"  Updated: {len(updated_protocols)}")
        logger.info(f"  Skipped (recent): {len(skipped_protocols)}")
        logger.info(f"  Failed: {len(failed_protocols)}")
        
        return all_defi_data
    
    def save_data(self, data: Union[Dict, List], data_type: str) -> Optional[str]:
        """Save data to a timestamped JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if data_type == 'chains':
            filename = f"all_chains_historical_data_{timestamp}.json"
        elif data_type == 'protocols':
            filename = f"protocols_data_{timestamp}.json"
        elif data_type == 'defi_historical':
            filename = f"defi_historical_data_{timestamp}.json"
        else:
            logger.error(f"Unknown data type: {data_type}")
            return None
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            
            file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
            logger.info(f"Saved {data_type} data to: {filename}")
            logger.info(f"   File size: {file_size_mb:.2f} MB")
            
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving {data_type} data: {str(e)}")
            return None
    
    def run_update(self, 
                   update_chains: bool = True,
                   update_protocols: bool = True,
                   update_defi_historical: bool = True) -> Dict[str, Optional[str]]:
        """
        Run the complete update process
        
        Args:
            update_chains: Whether to update chains data
            update_protocols: Whether to update protocols data
            update_defi_historical: Whether to update DeFi historical data
        
        Returns:
            Dictionary with file paths of saved data
        """
        logger.info("Starting DeFiLlama data update process...")
        logger.info(f"   Force full update: {self.force_full_update}")
        logger.info(f"   Rate limit delay: {self.rate_limit_delay}s")
        
        results = {}
        
        # Get existing data files
        latest_files = self.get_latest_data_files()
        
        # 1. Update chains data
        if update_chains:
            logger.info("\n" + "="*60)
            logger.info("UPDATING CHAINS DATA")
            logger.info("="*60)
            
            existing_chains_data = self.load_existing_data(latest_files['chains'])
            last_update = self.get_last_update_timestamp(existing_chains_data, 'chains')
            
            if self.should_update_data('chains', last_update):
                updated_chains_data = self.update_chains_data(existing_chains_data)
                if updated_chains_data:
                    results['chains'] = self.save_data(updated_chains_data, 'chains')
                else:
                    logger.error("Failed to update chains data")
                    results['chains'] = None
            else:
                logger.info("Chains data is up to date, skipping")
                results['chains'] = latest_files['chains']
        
        # 2. Update protocols data
        if update_protocols:
            logger.info("\n" + "="*60)
            logger.info("UPDATING PROTOCOLS DATA")
            logger.info("="*60)
            
            existing_protocols_data = self.load_existing_data(latest_files['protocols'])
            last_update = self.get_last_update_timestamp(existing_protocols_data, 'protocols')
            
            if self.should_update_data('protocols', last_update):
                updated_protocols_data = self.update_protocols_data()
                if updated_protocols_data:
                    results['protocols'] = self.save_data(updated_protocols_data, 'protocols')
                else:
                    logger.error("Failed to update protocols data")
                    results['protocols'] = None
            else:
                logger.info("Protocols data is up to date, skipping")
                results['protocols'] = latest_files['protocols']
        
        # 3. Update DeFi historical data
        if update_defi_historical:
            logger.info("\n" + "="*60)
            logger.info("UPDATING DEFI HISTORICAL DATA")
            logger.info("="*60)
            
            existing_defi_data = self.load_existing_data(latest_files['defi_historical'])
            last_update = self.get_last_update_timestamp(existing_defi_data, 'defi_historical')
            
            if self.should_update_data('defi_historical', last_update):
                updated_defi_data = self.update_defi_historical_data(existing_defi_data)
                if updated_defi_data:
                    results['defi_historical'] = self.save_data(updated_defi_data, 'defi_historical')
                else:
                    logger.error("Failed to update DeFi historical data")
                    results['defi_historical'] = None
            else:
                logger.info("DeFi historical data is up to date, skipping")
                results['defi_historical'] = latest_files['defi_historical']
        
        # Final summary
        logger.info("\n" + "="*60)
        logger.info("UPDATE PROCESS COMPLETE")
        logger.info("="*60)
        
        for data_type, filepath in results.items():
            if filepath:
                logger.info(f"SUCCESS - {data_type.replace('_', ' ').title()}: {os.path.basename(filepath)}")
            else:
                logger.error(f"FAILED - {data_type.replace('_', ' ').title()}: Update failed")
        
        return results


def main():
    """Main function to run the updater"""
    import argparse
    
    parser = argparse.ArgumentParser(description='DeFiLlama Data Updater')
    parser.add_argument('--force', action='store_true', 
                       help='Force full update (ignore existing data)')
    parser.add_argument('--delay', type=float, default=0.1,
                       help='Rate limit delay between requests (seconds)')
    parser.add_argument('--chains-only', action='store_true',
                       help='Update only chains data')
    parser.add_argument('--protocols-only', action='store_true',
                       help='Update only protocols data')
    parser.add_argument('--defi-only', action='store_true',
                       help='Update only DeFi historical data')
    parser.add_argument('--data-dir', type=str,
                       help='Directory to store data files')
    
    args = parser.parse_args()
    
    # Determine what to update
    if args.chains_only:
        update_chains, update_protocols, update_defi = True, False, False
    elif args.protocols_only:
        update_chains, update_protocols, update_defi = False, True, False
    elif args.defi_only:
        update_chains, update_protocols, update_defi = False, False, True
    else:
        update_chains, update_protocols, update_defi = True, True, True
    
    # Create updater instance
    updater = DeFiLlamaUpdater(
        data_dir=args.data_dir,
        rate_limit_delay=args.delay,
        force_full_update=args.force
    )
    
    # Run the update
    results = updater.run_update(
        update_chains=update_chains,
        update_protocols=update_protocols,
        update_defi_historical=update_defi
    )
    
    # Exit with appropriate code
    if all(filepath for filepath in results.values()):
        logger.info("All updates completed successfully!")
        exit(0)
    else:
        logger.error("Some updates failed!")
        exit(1)


if __name__ == "__main__":
    main()
