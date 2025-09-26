import json
import pandas as pd
import os
from datetime import datetime
from collections import defaultdict
import glob

class DeFiDataProcessor:
    """
    Processes DeFi data from JSON files and creates CSV files for visualization
    """
    
    def __init__(self, data_directory="data/raw", output_directory="data/processed"):
        self.data_directory = data_directory
        self.output_directory = output_directory
        
        # Create output directory if it doesn't exist
        os.makedirs(output_directory, exist_ok=True)
        
        # Data storage
        self.chains_data = {}
        self.protocols_data = {}
        self.historical_data = {}
        
    def load_data_files(self):
        """Load all available data files"""
        print("Loading data files...")
        
        # Load chains historical data
        chains_files = glob.glob(os.path.join(self.data_directory, "all_chains_historical_data_*.json"))
        if chains_files:
            latest_chains_file = max(chains_files)
            print(f"Loading chains data from: {latest_chains_file}")
            try:
                with open(latest_chains_file, 'r', encoding='utf-8') as f:
                    self.chains_data = json.load(f)
                print(f"✓ Loaded {len(self.chains_data)} chains")
            except Exception as e:
                print(f"✗ Error loading chains data: {e}")
        
        # Load protocols data
        protocols_files = glob.glob(os.path.join(self.data_directory, "protocols_data_*.json"))
        if protocols_files:
            latest_protocols_file = max(protocols_files)
            print(f"Loading protocols data from: {latest_protocols_file}")
            try:
                with open(latest_protocols_file, 'r', encoding='utf-8') as f:
                    protocols_list = json.load(f)
                    # Convert list to dict for easier processing
                    self.protocols_data = {p.get('slug', p.get('name', str(i))): p for i, p in enumerate(protocols_list)}
                print(f"✓ Loaded {len(self.protocols_data)} protocols")
            except Exception as e:
                print(f"✗ Error loading protocols data: {e}")
        
        # Load historical DeFi data
        defi_files = glob.glob(os.path.join(self.data_directory, "defi_historical_data_*.json"))
        if defi_files:
            latest_defi_file = max(defi_files)
            print(f"Loading DeFi historical data from: {latest_defi_file}")
            try:
                with open(latest_defi_file, 'r', encoding='utf-8') as f:
                    self.historical_data = json.load(f)
                print(f"✓ Loaded historical data for {len(self.historical_data)} protocols")
            except Exception as e:
                print(f"✗ Error loading historical data: {e}")
    
    def process_monthly_adoption(self):
        """
        Process monthly count of blockchains and protocols to show adoption over time
        """
        print("Processing monthly adoption data...")
        
        # Define DeFi categories
        defi_categories = [
            "Lending", "Liquid Staking", "Restaking", "Liquid Restaking", "Bridge", 
            "Canonical Bridge", "Cross Chain Bridge", "Bridge Aggregator", "Basis Trading",
            "Yield", "Yield Aggregator", "Farm", "Leveraged Farming", "Yield Lottery",
            "CDP", "CDP Manager", "Onchain Capital Allocator", "Dexs", "DEX Aggregator",
            "Derivatives", "Prediction Market", "Synthetics", "Indexes", "Insurance",
            "Collateral Management", "Algo-Stables", "Dual-Token Stablecoin", 
            "Partially Algorithmic Stablecoin", "Reserve Currency", "Stablecoin Issuer",
            "Uncollateralized Lending", "RWA", "RWA Lending", "Treasury Manager",
            "Liquidity manager", "Liquidity Automation", "Options", "Options Vault",
            "Restaked BTC", "Decentralized BTC", "Anchor BTC", "DAO Service Provider",
            "Governance Incentives", "Oracle", "Liquidations"
        ]
        
        # Track first appearance of each entity
        chain_first_month = {}
        protocol_first_month = {}
        
        # Process chains data to find first appearance
        for chain_name, chain_info in self.chains_data.items():
            historical = chain_info.get('historical_data', [])
            if isinstance(historical, list) and historical:
                # Sort by date to find first occurrence with TVL > 0
                valid_points = [point for point in historical if point.get('date') and point.get('tvl', 0) > 0]
                if valid_points:
                    first_point = min(valid_points, key=lambda x: x['date'])
                    first_date = datetime.fromtimestamp(first_point['date'])
                    month_key = first_date.strftime('%Y-%m')
                    chain_first_month[chain_name] = month_key
        
        # Process protocols data from historical data to find first appearance
        for protocol_slug, protocol_info in self.historical_data.items():
            protocol_data = protocol_info.get('protocol_info', {})
            category = protocol_data.get('category', '')
            protocol_name = protocol_data.get('name', protocol_slug)
            
            # Only include DeFi protocols
            if category in defi_categories:
                historical = protocol_info.get('historical_tvl', [])
                if historical:
                    valid_points = []
                    for point in historical:
                        # Check for either 'tvl' or 'totalLiquidityUSD' field
                        tvl_value = point.get('tvl', point.get('totalLiquidityUSD', 0))
                        if point.get('date') and tvl_value and tvl_value > 0:
                            # Convert date string to datetime if needed
                            if isinstance(point['date'], str):
                                try:
                                    date = pd.to_datetime(point['date'])
                                    valid_points.append({'date': date.timestamp(), 'tvl': tvl_value})
                                except:
                                    continue
                            else:
                                valid_points.append({'date': point['date'], 'tvl': tvl_value})
                    
                    if valid_points:
                        first_point = min(valid_points, key=lambda x: x['date'])
                        first_date = datetime.fromtimestamp(first_point['date'])
                        month_key = first_date.strftime('%Y-%m')
                        protocol_first_month[protocol_name] = month_key
        
        print(f"Found first appearance data for {len(chain_first_month)} chains and {len(protocol_first_month)} protocols")
        
        # Create monthly adoption counts
        monthly_data = defaultdict(lambda: {"chains": 0, "protocols": 0})
        
        # Count new chains per month
        for chain_name, month_key in chain_first_month.items():
            monthly_data[month_key]["chains"] += 1
        
        # Count new protocols per month  
        for protocol_name, month_key in protocol_first_month.items():
            monthly_data[month_key]["protocols"] += 1
        
        # Convert to DataFrame
        adoption_records = []
        for month, data in sorted(monthly_data.items()):
            adoption_records.append({
                'month': month,
                'date': pd.to_datetime(month + '-01'),
                'chain_count': data["chains"],
                'protocol_count': data["protocols"],
                'total_count': data["chains"] + data["protocols"]
            })
        
        df_adoption = pd.DataFrame(adoption_records)
        
        # Calculate cumulative counts
        df_adoption['cumulative_chains'] = df_adoption['chain_count'].cumsum()
        df_adoption['cumulative_protocols'] = df_adoption['protocol_count'].cumsum()
        df_adoption['cumulative_total'] = df_adoption['total_count'].cumsum()
        
        # Save to CSV
        output_file = os.path.join(self.output_directory, "monthly_adoption.csv")
        df_adoption.to_csv(output_file, index=False)
        print(f"✓ Monthly adoption data saved to: {output_file}")
        print(f"✓ Processed {len(df_adoption)} months of data")
        print(f"✓ Total chains adopted: {df_adoption['cumulative_chains'].iloc[-1] if not df_adoption.empty else 0}")
        print(f"✓ Total protocols adopted: {df_adoption['cumulative_protocols'].iloc[-1] if not df_adoption.empty else 0}")
        
        return df_adoption
    
    def process_current_tvl_share(self):
        """
        Process current TVL share across protocols and chains
        """
        print("Processing current TVL share data...")
        
        # Process chains TVL
        chains_tvl = []
        for chain_name, chain_info in self.chains_data.items():
            chain_data = chain_info.get('chain_info', {})
            current_tvl = chain_data.get('tvl', 0)
            if current_tvl is not None and current_tvl > 0:
                chains_tvl.append({
                    'name': chain_name,
                    'type': 'Chain',
                    'tvl': current_tvl,
                    'symbol': chain_data.get('tokenSymbol', ''),
                    'category': 'Blockchain'
                })
        
        # Process protocols TVL
        protocols_tvl = []
        defi_categories = [
            "Lending", "Liquid Staking", "Restaking", "Liquid Restaking", "Bridge", 
            "Canonical Bridge", "Cross Chain Bridge", "Bridge Aggregator", "Basis Trading",
            "Yield", "Yield Aggregator", "Farm", "Leveraged Farming", "Yield Lottery",
            "CDP", "CDP Manager", "Onchain Capital Allocator", "Dexs", "DEX Aggregator",
            "Derivatives", "Prediction Market", "Synthetics", "Indexes", "Insurance",
            "Collateral Management", "Algo-Stables", "Dual-Token Stablecoin", 
            "Partially Algorithmic Stablecoin", "Reserve Currency", "Stablecoin Issuer",
            "Uncollateralized Lending", "RWA", "RWA Lending", "Treasury Manager",
            "Liquidity manager", "Liquidity Automation", "Options", "Options Vault",
            "Restaked BTC", "Decentralized BTC", "Anchor BTC", "DAO Service Provider",
            "Governance Incentives", "Oracle", "Liquidations"
        ]
        
        for protocol_slug, protocol_data in self.protocols_data.items():
            category = protocol_data.get('category', '')
            current_tvl = protocol_data.get('tvl', 0)
            
            if category in defi_categories and current_tvl is not None and current_tvl > 0:
                protocols_tvl.append({
                    'name': protocol_data.get('name', protocol_slug),
                    'type': 'Protocol',
                    'tvl': current_tvl,
                    'symbol': protocol_data.get('symbol', ''),
                    'category': category
                })
        
        # Combine and create DataFrames
        df_chains = pd.DataFrame(chains_tvl)
        df_protocols = pd.DataFrame(protocols_tvl)
        
        # Save separate files
        if not df_chains.empty:
            chains_output = os.path.join(self.output_directory, "current_chains_tvl.csv")
            df_chains.to_csv(chains_output, index=False)
            print(f"✓ Chains TVL data saved to: {chains_output}")
        
        if not df_protocols.empty:
            protocols_output = os.path.join(self.output_directory, "current_protocols_tvl.csv")
            df_protocols.to_csv(protocols_output, index=False)
            print(f"✓ Protocols TVL data saved to: {protocols_output}")
        
        # Create combined summary
        combined_tvl = []
        if not df_chains.empty:
            combined_tvl.extend(chains_tvl)
        if not df_protocols.empty:
            combined_tvl.extend(protocols_tvl)
        
        if combined_tvl:
            df_combined = pd.DataFrame(combined_tvl)
            # Calculate percentages
            total_tvl = df_combined['tvl'].sum()
            df_combined['tvl_percentage'] = (df_combined['tvl'] / total_tvl * 100).round(2)
            df_combined = df_combined.sort_values('tvl', ascending=False)
            
            combined_output = os.path.join(self.output_directory, "current_tvl_share.csv")
            df_combined.to_csv(combined_output, index=False)
            print(f"✓ Combined TVL share data saved to: {combined_output}")
        
        return df_chains, df_protocols
    
    def calculate_total_tvl(self):
        """
        Calculate current total TVL in DeFi
        """
        print("Calculating total TVL...")
        
        # Get total from chains
        total_chains_tvl = 0
        for chain_name, chain_info in self.chains_data.items():
            chain_data = chain_info.get('chain_info', {})
            tvl = chain_data.get('tvl', 0)
            if tvl is not None:
                total_chains_tvl += tvl
        
        # Get total from DeFi protocols
        defi_categories = [
            "Lending", "Liquid Staking", "Restaking", "Liquid Restaking", "Bridge", 
            "Canonical Bridge", "Cross Chain Bridge", "Bridge Aggregator", "Basis Trading",
            "Yield", "Yield Aggregator", "Farm", "Leveraged Farming", "Yield Lottery",
            "CDP", "CDP Manager", "Onchain Capital Allocator", "Dexs", "DEX Aggregator",
            "Derivatives", "Prediction Market", "Synthetics", "Indexes", "Insurance",
            "Collateral Management", "Algo-Stables", "Dual-Token Stablecoin", 
            "Partially Algorithmic Stablecoin", "Reserve Currency", "Stablecoin Issuer",
            "Uncollateralized Lending", "RWA", "RWA Lending", "Treasury Manager",
            "Liquidity manager", "Liquidity Automation", "Options", "Options Vault",
            "Restaked BTC", "Decentralized BTC", "Anchor BTC", "DAO Service Provider",
            "Governance Incentives", "Oracle", "Liquidations"
        ]
        
        total_protocols_tvl = 0
        for protocol_slug, protocol_data in self.protocols_data.items():
            category = protocol_data.get('category', '')
            if category in defi_categories:
                tvl = protocol_data.get('tvl', 0)
                if tvl is not None:
                    total_protocols_tvl += tvl
        
        # Create summary
        tvl_summary = {
            'total_chains_tvl': total_chains_tvl,
            'total_defi_protocols_tvl': total_protocols_tvl,
            'total_tvl': total_chains_tvl,  # Using chains TVL as the main total to avoid double counting
            'timestamp': datetime.now().isoformat(),
            'chains_count': len(self.chains_data),
            'defi_protocols_count': sum(1 for p in self.protocols_data.values() if p.get('category') in defi_categories)
        }
        
        # Save to CSV
        df_summary = pd.DataFrame([tvl_summary])
        summary_output = os.path.join(self.output_directory, "total_tvl_summary.csv")
        df_summary.to_csv(summary_output, index=False)
        print(f"✓ TVL summary saved to: {summary_output}")
        
        print(f"Total Chains TVL: ${total_chains_tvl:,.0f}")
        print(f"Total DeFi Protocols TVL: ${total_protocols_tvl:,.0f}")
        print(f"Active Chains: {len(self.chains_data)}")
        print(f"Active DeFi Protocols: {tvl_summary['defi_protocols_count']}")
        
        return tvl_summary
    
    def process_all_data(self):
        """
        Process all data and create all CSV files
        """
        print("Starting DeFi data processing...")
        print("=" * 50)
        
        # Load data
        self.load_data_files()
        
        if not any([self.chains_data, self.protocols_data, self.historical_data]):
            print("❌ No data files found to process!")
            return False
        
        # Process each chart type
        try:
            # 1. Monthly adoption
            adoption_df = self.process_monthly_adoption()
            
            # 2. Current TVL share
            chains_df, protocols_df = self.process_current_tvl_share()
            
            # 3. Total TVL
            tvl_summary = self.calculate_total_tvl()
            
            print("\n" + "=" * 50)
            print("✅ Data processing completed successfully!")
            print(f"📁 All CSV files saved to: {self.output_directory}/")
            
            return True
            
        except Exception as e:
            print(f"❌ Error during data processing: {e}")
            return False

if __name__ == "__main__":
    print("DeFi Data Processor")
    print("=" * 30)
    
    # Create processor and run
    processor = DeFiDataProcessor()
    success = processor.process_all_data()
    
    if success:
        print("\n🎉 Ready for visualization!")
        print("Run 'streamlit run src/dashboard/defi_dashboard.py' to view the charts")
    else:
        print("\n❌ Processing failed. Please check your data files.")
