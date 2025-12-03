# Traffic Bot

A Python-based traffic bot that uses Playwright and residential proxies to simulate human interactions with websites via SERP searches. Built for branded keyword traffic generation with advanced stealth and anti-detection features.

## Features

- ✅ **Residential Proxy Rotation** with IP usage tracking
- ✅ **Stealth Browser Automation** using Playwright with anti-detection
- ✅ **Human-like Behavior Simulation** (scrolling, clicking, mouse movement)
- ✅ **Google SERP Search & Listing Detection** (top 20 positions)
- ✅ **Keyword Queue Management** with CSV import
- ✅ **Comprehensive Logging** (file + JSON logs)
- ✅ **SQLite Database** for IP tracking and session history
- ✅ **CAPTCHA Detection** and handling

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Configuration

```bash
# Copy example config
cp config.yaml.example config.yaml

# Edit config.yaml and add your settings
nano config.yaml
```

**Key settings to configure:**
- `proxy.api_key`: Your proxy provider API key
- `target.domain`: Your target website domain
- `target.brand_name`: Your brand name

### 3. Prepare Keywords

Edit `data/keywords.csv` with your branded keywords:

```csv
keyword,brand_name,target_url
drug rehab Newport Beach,Renaissance Recovery,https://renaissancerecovery.com
alcohol rehab Orange County,Renaissance Recovery,https://renaissancerecovery.com/alcohol-rehab
```

### 4. Run the Bot

```bash
# Process all keywords
python src/main.py

# Process first 5 keywords only
python src/main.py --max 5

# Use custom config/keywords file
python src/main.py --config custom_config.yaml --keywords custom_keywords.csv
```

## Project Structure

```
traffic-bot/
├── src/
│   ├── main.py              # Main application
│   ├── config/
│   │   └── settings.py      # Configuration management
│   ├── proxy/
│   │   ├── manager.py       # Proxy rotation
│   │   └── tracker.py       # IP usage tracking
│   ├── browser/
│   │   ├── stealth.py       # Stealth browser
│   │   └── human_behavior.py # Human simulation
│   ├── serp/
│   │   ├── search.py        # Google search
│   │   └── detector.py      # Listing detection
│   ├── queue/
│   │   └── keyword_queue.py # Keyword management
│   └── logging/
│       └── logger.py        # Logging setup
├── data/
│   ├── keywords.csv         # Input keywords
│   ├── traffic_bot.db       # SQLite database
│   └── logs/                # Log files
├── config.yaml              # Configuration
└── requirements.txt         # Dependencies
```

## Configuration Guide

### Proxy Providers

Supported providers (configured in `config.yaml`):
- **IPburger** (default)
- **BrightData**
- **Smartproxy**
- **Manual** (for testing)

### Behavior Customization

Adjust human-like behavior in `config.yaml`:

```yaml
behavior:
  scroll_min_times: 2
  scroll_max_times: 5
  dwell_time_min: 10      # seconds
  dwell_time_max: 60
  click_targets:
    - "contact us"
    - "contact"
    - "gallery"
```

### Logging

Logs are saved to `data/logs/`:
- `traffic_bot_YYYY-MM-DD.log` - Human-readable logs
- `traffic_bot_YYYY-MM-DD.json` - Structured JSON logs

## Database Schema

### IP Usage Tracking

```sql
CREATE TABLE ip_usage (
    ip_address VARCHAR(45) PRIMARY KEY,
    last_used TIMESTAMP,
    monthly_count INTEGER,
    created_at TIMESTAMP
);
```

### Session History

```sql
CREATE TABLE keyword_sessions (
    id INTEGER PRIMARY KEY,
    keyword VARCHAR(500),
    ip_address VARCHAR(45),
    serp_position INTEGER,
    clicked BOOLEAN,
    interactions TEXT,
    status VARCHAR(50),
    created_at TIMESTAMP
);
```

## Stealth Features

- Chrome automation flags disabled
- WebDriver property hidden
- Randomized viewport sizes
- Randomized user agents
- Browser fingerprint randomization
- Human-like timing patterns
- Bezier curve mouse movements

## Usage Examples

### Basic Run

```bash
# Process all keywords with default config
python src/main.py
```

### Limited Run

```bash
# Process only 3 keywords for testing
python src/main.py --max 3
```

### Custom Configuration

```bash
# Use staging configuration
python src/main.py --config config.staging.yaml --keywords staging_keywords.csv
```

## Monitoring & Statistics

The bot logs comprehensive statistics:

```
=== Bot Run Complete ===
Total Keywords: 10
Completed: 7
Not Found: 2
Failed: 0
CAPTCHA: 1
Progress: 90.0%
```

## Troubleshooting

### CAPTCHA Issues

If you encounter frequent CAPTCHAs:
1. Reduce search frequency (increase delay between keywords)
2. Check proxy quality (residential > datacenter)
3. Review stealth settings
4. Consider CAPTCHA solving service integration

### Proxy Errors

If proxies fail:
1. Verify API key in `config.yaml`
2. Check proxy provider account status
3. Review proxy pool size and limits
4. Monitor IP usage in database

### Not Finding Listings

If target listings aren't found:
1. Verify `target.domain` matches exactly
2. Check if rankings are actually in top 20
3. Review SERP extraction logic for your market
4. Test search manually in incognito

## Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_proxy_manager.py
```

### Adding New Proxy Provider

1. Add provider config to `config.yaml`
2. Implement `_fetch_PROVIDER_proxies()` in `proxy/manager.py`
3. Test with `--max 1` flag

## Deployment

### VM Setup (Ubuntu 22.04)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
sudo apt install python3 python3-pip

# Clone repository
git clone <your-repo>
cd traffic-bot

# Install dependencies
pip3 install -r requirements.txt
playwright install chromium
playwright install-deps

# Configure
cp config.yaml.example config.yaml
nano config.yaml  # Add your settings

# Run in background
screen -S traffic-bot
python3 src/main.py
```

## Cost Estimates

- **Residential Proxies**: $500-1,000/month
- **VPS Hosting**: $20-50/month (2-4 CPU, 4-8GB RAM)
- **Total**: ~$520-1,050/month

## License

Private/Proprietary

## Support

For issues or questions, contact the development team.
