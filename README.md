# DeFi Analytics Dashboard

A comprehensive analytics dashboard for DeFi (Decentralized Finance) data using DefiLlama API. This project provides real-time and historical analysis of blockchain TVL (Total Value Locked), protocol adoption, and market distribution.

## 📁 Project Structure

```
plotly-defi-analytics/
├── src/                              # Source code
│   ├── dashboard/                    # Streamlit dashboard
│   │   └── defi_dashboard.py        # Main dashboard application
│   ├── data/                        # Data processing modules
│   │   ├── processor.py             # Data processing utilities
│   │   ├── updater.py               # Unified data updater
│   │   └── fetchers/                # Data fetching modules
│   │       ├── chains.py            # Chain data fetching
│   │       └── protocols.py         # Protocol data fetching
│   └── utils/                       # Utility scripts
│       └── debug_data.py            # Data structure debugging
├── data/                            # Data storage
│   ├── raw/                         # Raw JSON data from APIs
│   │   ├── all_chains_historical_data_*.json
│   │   ├── defi_historical_data_*.json
│   │   └── protocols_data_*.json
│   └── processed/                   # Processed CSV data for visualization
│       ├── current_chains_tvl.csv
│       ├── current_protocols_tvl.csv
│       ├── current_tvl_share.csv
│       ├── monthly_adoption.csv
│       └── total_tvl_summary.csv
├── scripts/                         # Standalone scripts
│   └── fetch_all_chains_demo.py     # Demo script for data fetching
├── docs/                           # Documentation
│   ├── README_chains_fetcher.md
│   ├── README_defi_dashboard.md
│   └── README_defillama_updater.md
├── logs/                           # Application logs
│   └── defillama_update.log
└── requirements.txt                # Python dependencies
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Fetch Data (Optional - sample data is included)
```bash
# Fetch all data (takes 30-60 minutes)
python src/data/updater.py

# Or run the demo script for a quick test
python scripts/fetch_all_chains_demo.py
```

### 3. Process Data
```bash
python src/data/processor.py
```

### 4. Launch Dashboard
```bash
streamlit run src/dashboard/defi_dashboard.py
```

## 📊 Features

### Dashboard Views
- **🏛️ DeFi Eras**: Historical TVL evolution with era annotations
- **📈 Adoption**: Monthly adoption trends of chains and protocols
- **🏆 Distribution**: TVL distribution analysis and market concentration
- **💰 TVL Summary**: Current TVL metrics and breakdowns

### Data Analysis
- **Real-time Data**: Fresh data from DefiLlama API
- **Historical Trends**: Long-term adoption and growth patterns
- **Market Analysis**: TVL concentration and distribution metrics
- **Interactive Charts**: Plotly-powered visualizations

## 🔧 Configuration

### Data Processing
The data processor can be configured in `src/data/processor.py`:
- Input directory: `data/raw` (JSON files)
- Output directory: `data/processed` (CSV files)
- DeFi categories filter for protocol analysis

### Dashboard Settings
The dashboard can be configured in `src/dashboard/defi_dashboard.py`:
- Data directory: `data/processed`
- Chart themes and styling
- Metrics calculation methods

## 🛠️ Advanced Usage

### Custom Data Fetching
```python
from src.data.updater import DeFiLlamaUpdater

# Create updater with custom settings
updater = DeFiLlamaUpdater(
    rate_limit_delay=0.1,
    force_full_update=True
)

# Run specific updates
results = updater.run_update(
    update_chains=True,
    update_protocols=True,
    update_defi_historical=True
)
```

### Data Processing
```python
from src.data.processor import DeFiDataProcessor

# Process with custom directories
processor = DeFiDataProcessor(
    data_directory="data/raw",
    output_directory="data/processed"
)
processor.process_all_data()
```

## 📋 Data Sources

- **Chains Data**: All blockchain networks with TVL data
- **Protocols Data**: DeFi protocols across multiple categories
- **Historical Data**: Time-series TVL data for trend analysis

### DeFi Categories Tracked
- Lending, Liquid Staking, Restaking
- DEXs, DEX Aggregators, Derivatives
- Bridges, CDPs, Yield Farming
- Insurance, Oracles, and more

## 🔍 Troubleshooting

### Common Issues

1. **Missing Data Files**
   - Run the data updater: `python src/data/updater.py`
   - Check `data/raw/` for JSON files

2. **Dashboard Not Loading**
   - Ensure processed data exists: `data/processed/*.csv`
   - Run data processor: `python src/data/processor.py`

3. **Import Errors**
   - Verify Python path includes project root
   - Check all `__init__.py` files are present

### Logging
Check `logs/defillama_update.log` for detailed operation logs.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Update documentation as needed
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- [DefiLlama](https://defillama.com/) for providing comprehensive DeFi data
- [Streamlit](https://streamlit.io/) for the dashboard framework
- [Plotly](https://plotly.com/) for interactive visualizations
