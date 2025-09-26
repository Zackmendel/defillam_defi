# 📊 DeFi Analytics Dashboard

A comprehensive analytics dashboard for DeFi (Decentralized Finance) data visualization, showing adoption trends and TVL (Total Value Locked) distribution across chains and protocols.

## 🎯 Features

### 1. Monthly DeFi Adoption Over Time
- **Cumulative Growth**: Track the cumulative growth of chains and protocols
- **Monthly New Additions**: See new entities joining the ecosystem each month  
- **Growth Trends**: Analyze adoption patterns with moving averages

### 2. Current TVL Distribution
- **Top Entities**: Rankings by Total Value Locked
- **Chains vs Protocols**: Compare TVL distribution between chains and protocols
- **By Category**: Breakdown by DeFi categories (Lending, DEX, etc.)
- **Market Concentration**: Analysis of TVL concentration across entities

### 3. Current Total TVL in DeFi
- **Total TVL Metrics**: Current total value locked across all chains
- **DeFi Protocol Share**: Specific TVL from DeFi protocols
- **Ecosystem Overview**: Key statistics and trends

## 🏗️ System Architecture

The system consists of two main components:

### 1. Data Processor (`data_processor.py`)
- Processes raw JSON data from DefiLlama API
- Creates optimized CSV files for visualization
- Handles data cleaning and aggregation
- Outputs files to `chart_files/` directory

### 2. Dashboard App (`defi_dashboard.py`)  
- Interactive Streamlit web application
- Reads processed CSV data
- Creates dynamic charts and visualizations
- Provides filtering and analysis tools

## 📁 File Structure

```
├── data_processor.py          # Data processing script
├── defi_dashboard.py          # Streamlit dashboard app
├── requirements.txt           # Python dependencies
├── chart_files/              # Generated CSV files
│   ├── monthly_adoption.csv
│   ├── current_chains_tvl.csv
│   ├── current_protocols_tvl.csv
│   ├── current_tvl_share.csv
│   └── total_tvl_summary.csv
└── [JSON data files]         # Raw data from DefiLlama
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Required data files from DefiLlama API:
  - `all_chains_historical_data_*.json`
  - `protocols_data_*.json` 
  - `defi_historical_data_*.json`

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Process the data:**
   ```bash
   python data_processor.py
   ```
   This creates CSV files in the `chart_files/` directory.

3. **Launch the dashboard:**
   ```bash
   streamlit run defi_dashboard.py
   ```
   Open your browser to the provided URL (usually http://localhost:8501)

## 📈 Dashboard Features

### Navigation
- **Overview**: Key metrics and summary statistics
- **Chart Selection**: Choose specific visualizations or view all charts
- **Interactive Controls**: Filter data, adjust parameters, and explore details

### Chart Types

#### Monthly DeFi Adoption
- Line charts showing cumulative growth
- Bar charts for monthly new additions
- Trend analysis with moving averages

#### TVL Distribution  
- Horizontal bar charts for top entities
- Pie charts comparing chains vs protocols
- Treemap visualization by category
- Concentration analysis curves

#### Total TVL Summary
- Key performance indicators
- Comparative metrics
- Historical context

### Data Insights
- **Market concentration**: How TVL is distributed across entities
- **Adoption trends**: Growth patterns over time
- **Category analysis**: Which DeFi sectors are largest
- **Chain vs Protocol**: Comparison of different ecosystem components

## 🔧 Customization

### Adding New Charts
1. Extend the `DeFiDashboard` class in `defi_dashboard.py`
2. Add new processing methods in `DeFiDataProcessor` class
3. Update the navigation menu

### Data Sources
The system processes data from:
- **DefiLlama API**: Chains, protocols, and historical TVL data
- **DeFi Categories**: 40+ categories including Lending, DEX, Staking, etc.
- **Time Series**: Historical data going back to 2018

### Performance Optimization
- CSV files are pre-processed for fast loading
- Data is aggregated to reduce file sizes
- Interactive charts use efficient rendering

## 📊 Data Processing Details

### Monthly Adoption Processing
- Extracts first occurrence of TVL > 0 for each entity
- Groups by month to track new additions
- Calculates cumulative counts over time
- Separates chains and protocols

### TVL Share Processing  
- Filters for active entities (TVL > 0)
- Calculates percentage share of total TVL
- Sorts by TVL amount for rankings
- Groups by type and category

### Total TVL Calculation
- Aggregates across all chains
- Filters DeFi protocols by category
- Provides summary statistics
- Timestamps for data freshness

## 🔍 Troubleshooting

### Common Issues

**No data files found:**
- Ensure JSON data files are in the project directory
- Run your data fetching scripts first (e.g., `chains.py`, `protocol.py`)

**Processing errors:**
- Check for corrupted JSON files
- Verify data file naming patterns
- Look for missing required fields

**Dashboard not loading:**
- Confirm CSV files exist in `chart_files/`
- Check file permissions
- Verify Streamlit installation

**Charts not displaying:**
- Ensure data files have content
- Check for data type mismatches
- Verify column names in CSV files

### Data Validation
The system includes built-in validation:
- Null value handling
- Data type checking  
- File existence verification
- Error reporting with specific details

## 📝 Data Sources & Methodology

### DefiLlama API
- **Chains**: https://api.llama.fi/chains
- **Protocols**: https://api.llama.fi/protocols
- **Historical TVL**: https://api.llama.fi/v2/historicalChainTvl

### DeFi Categories
The system recognizes 40+ DeFi categories:
- Lending, Liquid Staking, Restaking
- DEX, Bridge, Derivatives
- CDP, Yield Farming, Insurance
- And many more...

### Data Quality
- Real-time data from DefiLlama
- Regular updates (run processing script as needed)
- Comprehensive error handling
- Data validation and cleaning

## 🤝 Contributing

To extend or modify the dashboard:

1. **Add new data sources**: Update the data processor
2. **Create new visualizations**: Extend the dashboard class
3. **Improve performance**: Optimize data processing
4. **Add features**: Enhance interactivity and filtering

## 📄 License

This project is for educational and analytical purposes. Data is sourced from DefiLlama's public API.

---

**Last Updated**: September 2025  
**Data Source**: DefiLlama API  
**Built with**: Streamlit, Plotly, Pandas
