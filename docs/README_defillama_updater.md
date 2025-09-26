# DeFiLlama Data Updater

A unified, intelligent script to efficiently update your DeFiLlama chains and protocols data with incremental updates based on timestamps.

## Features

🚀 **Unified Updates**: Single script handles both chains and protocols data  
⚡ **Incremental Updates**: Only fetches new/changed data since last run  
🕒 **Smart Timestamps**: Checks existing data timestamps to avoid unnecessary API calls  
🔄 **Retry Logic**: Robust error handling with exponential backoff  
📊 **Progress Tracking**: Detailed logging and progress indicators  
⚙️ **Configurable**: Flexible options for different update strategies  
📁 **Auto File Management**: Timestamped files with automatic cleanup  

## Quick Start

### Basic Usage (Update Everything)
```bash
python defillama_updater.py
```

### Incremental Update (Recommended)
```bash
# Only updates data older than 24 hours
python defillama_updater.py --delay 0.1
```

### Force Full Update
```bash
# Ignores existing data and fetches everything
python defillama_updater.py --force
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--force` | Force full update (ignore existing data) | False |
| `--delay` | Rate limit delay between requests (seconds) | 0.1 |
| `--chains-only` | Update only chains data | False |
| `--protocols-only` | Update only protocols data | False |
| `--defi-only` | Update only DeFi historical data | False |
| `--data-dir` | Directory to store data files | Current directory |

## Update Strategies

### 1. Daily Incremental Updates (Recommended)
```bash
# Run this daily - only updates if data is >24 hours old
python defillama_updater.py
```
**Time**: 1-30 minutes (depending on how much new data)
**Use case**: Regular maintenance, automated cron jobs

### 2. Selective Updates
```bash
# Update only chains data
python defillama_updater.py --chains-only

# Update only protocols list
python defillama_updater.py --protocols-only

# Update only DeFi historical data
python defillama_updater.py --defi-only
```
**Time**: 5-60 minutes per data type
**Use case**: When you only need specific data updated

### 3. Force Full Update
```bash
# Complete refresh of all data (use sparingly)
python defillama_updater.py --force --delay 0.2
```
**Time**: 2-4 hours (same as your original scripts)
**Use case**: First run, data corruption recovery, major updates

## How Incremental Updates Work

The script intelligently checks your existing data:

1. **Finds Latest Files**: Automatically detects your most recent data files
2. **Checks Timestamps**: Examines `fetch_timestamp` fields in the data
3. **Calculates Age**: Determines how old each piece of data is
4. **Smart Updates**: Only fetches data that's older than 24 hours
5. **Preserves Recent Data**: Keeps existing recent data to save time

### Example Incremental Behavior

```
2025-09-22 09:00 - First run: Full update (4 hours)
2025-09-22 15:00 - Second run: All data recent, skipped (30 seconds)
2025-09-23 10:00 - Third run: Partial update, 150 protocols updated (45 minutes)
```

## File Outputs

The script creates timestamped files:

```
all_chains_historical_data_20250922_151234.json
protocols_data_20250922_151245.json
defi_historical_data_20250922_152130.json
defillama_update.log
```

## Integration Examples

### Daily Cron Job (Linux/Mac)
```bash
# Add to crontab: Run daily at 6 AM
0 6 * * * cd /path/to/your/project && python defillama_updater.py >> daily_update.log 2>&1
```

### Windows Task Scheduler
```batch
# Create a batch file: daily_update.bat
cd /d "C:\Users\User\Plotly projects"
python defillama_updater.py
```

### Python Integration
```python
from defillama_updater import DeFiLlamaUpdater

# Create updater with custom settings
updater = DeFiLlamaUpdater(
    rate_limit_delay=0.05,  # Faster updates
    force_full_update=False  # Incremental mode
)

# Run selective update
results = updater.run_update(
    update_chains=True,
    update_protocols=False,  # Skip protocols
    update_defi_historical=True
)

# Check results
for data_type, filepath in results.items():
    if filepath:
        print(f"✅ {data_type}: {filepath}")
    else:
        print(f"❌ {data_type}: Failed")
```

## Performance Comparison

| Update Type | Time | API Calls | Use Case |
|-------------|------|-----------|----------|
| **Incremental** (recommended) | 1-30 min | 50-500 | Daily updates |
| **Selective** (chains only) | 5-15 min | ~100 | Chain analysis |
| **Selective** (DeFi only) | 20-60 min | ~800 | Protocol research |
| **Full Update** | 2-4 hours | ~2000+ | Initial setup |

## Error Handling

The script includes robust error handling:

- **Retry Logic**: Failed requests are retried up to 3 times with exponential backoff
- **Rate Limiting**: Configurable delays prevent API rate limiting
- **Graceful Degradation**: Continues processing even if some requests fail
- **Detailed Logging**: All errors and progress logged to file and console
- **Data Validation**: Validates data structure before saving

## Troubleshooting

### Common Issues

**"No existing data found"**
- Normal on first run - will perform full update

**"Rate limited by API"**
- Increase `--delay` parameter (try 0.5 or 1.0)

**"Some updates failed"**
- Check the log file for specific errors
- Usually temporary API issues, try running again

**"File permission error"**
- Ensure write permissions to the data directory
- Close any applications that might have the files open

### Performance Tips

1. **Use incremental mode** - Don't force full updates unless necessary
2. **Increase rate limiting** - If you get API errors, use `--delay 0.5`
3. **Run during off-peak hours** - APIs are typically faster at night
4. **Monitor log files** - Check `defillama_update.log` for issues

## Requirements

```bash
pip install requests pandas plotly
```

## Migration from Original Scripts

Your existing files will continue to work! The updater:

1. ✅ **Automatically detects** your existing data files
2. ✅ **Preserves data format** - same structure as your original scripts  
3. ✅ **Incremental updates** - saves hours of time
4. ✅ **Backward compatible** - works with your current analysis scripts

Simply run `python defillama_updater.py` and it will find and update your existing data.

---

*Created to solve the problem of long update times while maintaining data freshness and API efficiency.*
