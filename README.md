# Thermoelectric Materials DOI Collector

## Stage 1: Collection of Article Identifiers (DOIs)

This project automatically collects Digital Object Identifiers (DOIs) from Elsevier journals for research articles related to thermoelectric materials.

### 🎯 Objective

Find and extract DOIs for all research articles relevant to thermoelectric materials in Elsevier journals, targeting approximately **20,000 DOIs**.

### 🔑 Keywords Used

The collector searches for articles using the following keywords:

- Thermoelectric
- Seebeck Coefficient
- Figure of Merit
- ZT value
- Thermoelectric power
- Thermal conductivity thermoelectric

### 📋 Prerequisites

1. **Python 3.7 or higher**
2. **Elsevier API Key** (Required)
   - Register at: https://dev.elsevier.com/
   - Free tier available with rate limits
3. **Institutional Token** (Optional)
   - Provides enhanced access
   - Contact your institution's library

### 🚀 Installation

1. **Clone or download this repository**

2. **Install required packages:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API credentials:**
   - Open `config.py`
   - Replace `YOUR_API_KEY_HERE` with your actual Elsevier API key
   - (Optional) Add your institutional token if available

### 📖 Usage

#### Basic Usage

```bash
python doi_collector.py
```

This will:

- Query both Scopus and ScienceDirect APIs
- Collect all available DOIs for thermoelectric materials
- Save results in multiple formats (JSON, CSV, TXT)
- Generate a summary report

#### Configuration Options

Edit `config.py` to customize:

- **MAX_RESULTS**: Limit the number of DOIs to collect (default: None for all)
- **API_DELAY**: Delay between API calls in seconds (default: 1.0)
- **CUSTOM_KEYWORDS**: Add additional search keywords
- **DATE_RANGE**: Filter results by publication date

Example configuration:

```python
# Collect only 5,000 DOIs for testing
MAX_RESULTS = 5000

# Use faster API calls (be careful with rate limits)
API_DELAY = 0.5

# Add custom keywords
CUSTOM_KEYWORDS = ["Skutterudite", "Half-Heusler"]
```

### 📊 Output

The script creates a `collected_dois/` directory with the following files:

1. **JSON Format** (`dois_thermoelectric_TIMESTAMP.json`)
   - Structured data with metadata
   - Total count and collection date
   - Complete list of DOIs

2. **CSV Format** (`dois_thermoelectric_TIMESTAMP.csv`)
   - Easy to import into spreadsheets
   - Columns: DOI, URL

3. **Text Format** (`dois_thermoelectric_TIMESTAMP.txt`)
   - Simple list of DOIs
   - One DOI per line

4. **Checkpoint Files** (auto-saved every 1,000 records)
   - Recovery points in case of interruption
   - Format: `checkpoint_SOURCE_TIMESTAMP.json`

### 🔄 Features

✅ **Dual Data Sources**

- Scopus API for comprehensive coverage
- ScienceDirect API for Elsevier-specific content

✅ **Robust Collection**

- Automatic pagination through all results
- Rate limiting to respect API quotas
- Error handling and retry logic
- Progress tracking and logging

✅ **Checkpoint System**

- Auto-save every 1,000 records
- Resume capability after interruption
- Prevents data loss

✅ **Deduplication**

- Automatically removes duplicate DOIs
- Ensures unique results across sources

✅ **Multiple Output Formats**

- JSON for programmatic use
- CSV for data analysis
- TXT for simple lists

### 📝 Example Output

```
============================================================
DOI COLLECTION REPORT
============================================================
Collection Date: 2026-02-15 10:30:45
Total Unique DOIs Collected: 19,847

Keywords Used:
  - Thermoelectric
  - Seebeck Coefficient
  - Figure of Merit
  - ZT value
  - Thermoelectric power
  - Thermal conductivity thermoelectric

Failed Queries: 0
============================================================
```

### 🔍 API Rate Limits

**Elsevier API (Free Tier):**

- 2 requests per second
- 10,000 requests per 7 days
- 20,000 results per API call

**Recommended Settings:**

- API_DELAY: 1.0 second (safe)
- For ~20,000 DOIs: ~200-400 requests needed

### ⚠️ Troubleshooting

**Problem: "No API key provided"**

- Solution: Add your API key to `config.py`

**Problem: "Rate limit exceeded"**

- Solution: Increase `API_DELAY` in `config.py` to 2.0 or higher

**Problem: "Authentication failed"**

- Solution: Verify your API key is correct and active
- Check if your institutional access is required

**Problem: "Timeout errors"**

- Solution: Increase `REQUEST_TIMEOUT` in `config.py`

### 🔧 Advanced Usage

#### Using the Collector Programmatically

```python
from doi_collector import ElsevierDOICollector

# Initialize
collector = ElsevierDOICollector(
    api_key="YOUR_API_KEY",
    inst_token=None
)

# Collect DOIs
dois = collector.collect_all_dois(
    max_results=10000,
    delay=1.0
)

# Access collected DOIs
print(f"Collected {len(dois)} DOIs")
for doi in list(dois)[:5]:
    print(doi)

# Save results
collector.save_results("my_custom_filename")
```

#### Filtering by Date Range

Edit `doi_collector.py` to add date filtering in the `build_query()` method:

```python
def build_query(self, keywords: List[str]) -> str:
    query_parts = [f'TITLE-ABS-KEY("{keyword}")' for keyword in keywords]
    base_query = " OR ".join(query_parts)

    # Add date range
    if hasattr(config, 'DATE_RANGE_START') and config.DATE_RANGE_START:
        base_query += f' AND PUBYEAR > {config.DATE_RANGE_START}'
    if hasattr(config, 'DATE_RANGE_END') and config.DATE_RANGE_END:
        base_query += f' AND PUBYEAR < {config.DATE_RANGE_END}'

    return base_query
```

### 📚 Data Sources

1. **Scopus**
   - Bibliographic database
   - Covers 80+ million records
   - Includes Elsevier and other publishers

2. **ScienceDirect**
   - Elsevier's full-text database
   - 16+ million articles
   - Primarily Elsevier journals

### 🔮 Next Steps

After collecting DOIs, you can:

1. Download full-text articles using the DOIs
2. Extract metadata (authors, abstracts, citations)
3. Perform bibliometric analysis
4. Build a dataset for machine learning

### 📄 License

This tool is for academic and research purposes. Please respect Elsevier's terms of service and API usage policies.

### 🤝 Contributing

To improve this collector:

1. Add support for more publishers (Springer, Wiley, etc.)
2. Implement web scraping for non-API sources
3. Add parallel/async processing for faster collection
4. Create visualization tools for collected data

### 📧 Support

For issues or questions:

- Check `doi_collection.log` for detailed error messages
- Review failed queries in `*_failed_queries.json`
- Consult Elsevier API documentation: https://dev.elsevier.com/

---

**Version:** 1.0  
**Last Updated:** February 15, 2026  
**Target:** ~20,000 DOIs for thermoelectric materials research
# DataMind
