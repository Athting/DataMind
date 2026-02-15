# Quick Start Guide

## Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Get Your API Key

1. Go to https://dev.elsevier.com/
2. Create a free account
3. Generate an API key
4. Copy your API key

### Step 3: Configure

Open `config.py` and replace:

```python
ELSEVIER_API_KEY = "YOUR_API_KEY_HERE"
```

with:

```python
ELSEVIER_API_KEY = "your-actual-api-key"
```

### Step 4: Run

```bash
python doi_collector.py
```

## Test Run (Small Sample)

To test with only 100 DOIs first:

Edit `config.py`:

```python
MAX_RESULTS = 100
```

Then run:

```bash
python doi_collector.py
```

## Output Location

All results are saved in `collected_dois/` directory:

- `dois_thermoelectric_TIMESTAMP.json` - Complete data
- `dois_thermoelectric_TIMESTAMP.csv` - Spreadsheet format
- `dois_thermoelectric_TIMESTAMP.txt` - Simple list

## Common Issues

**"No API key"**
→ Add your key to config.py

**"Rate limit exceeded"**
→ Increase API_DELAY in config.py to 2.0

**Want to resume?**
→ Script auto-saves checkpoints every 1000 records

## Next Steps

After collecting DOIs:

1. Check the log file: `doi_collection.log`
2. Review results in `collected_dois/` folder
3. Use the DOIs for your research!

## Need Help?

Check the full README.md for detailed documentation.
