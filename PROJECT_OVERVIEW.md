# Project Overview: Thermoelectric Materials DOI Collector

## 📋 Project Summary

**Stage 1: Collection of Article Identifiers (DOIs)**

This project implements an automated system to collect approximately 20,000 DOIs (Digital Object Identifiers) from Elsevier journals for research articles related to thermoelectric materials.

## 🎯 Research Domain

**Thermoelectric Materials** - Materials that can convert temperature differences into electrical voltage and vice versa.

### Key Search Terms:

- Thermoelectric
- Seebeck Coefficient
- Figure of Merit (ZT value)
- Thermoelectric power
- Thermal conductivity

## 🏗️ Project Structure

```
Mini-Proj/
├── doi_collector.py           # Main collection script
├── utils.py                    # Utility functions
├── config.py                   # Configuration (API keys, DO NOT COMMIT)
├── config_template.py          # Template for configuration
├── examples.py                 # Example usage scripts
├── verify_setup.py             # Setup verification
├── requirements.txt            # Python dependencies
├── README.md                   # Full documentation
├── QUICKSTART.md              # Quick start guide
├── .gitignore                 # Git ignore patterns
└── collected_dois/            # Output directory (created at runtime)
    ├── dois_thermoelectric_*.json
    ├── dois_thermoelectric_*.csv
    ├── dois_thermoelectric_*.txt
    └── checkpoint_*.json
```

## 📦 Core Components

### 1. doi_collector.py

**Main collection engine**

**Class: ElsevierDOICollector**

- `__init__()` - Initialize with API credentials
- `collect_all_dois()` - Main collection method
- `collect_from_scopus()` - Collect from Scopus API
- `collect_from_sciencedirect()` - Collect from ScienceDirect API
- `save_results()` - Save to multiple formats
- `generate_report()` - Create summary report

**Features:**

- Dual API support (Scopus + ScienceDirect)
- Automatic pagination
- Rate limiting
- Checkpoint system (auto-save every 1000 records)
- Deduplication
- Comprehensive logging

### 2. utils.py

**Utility functions and classes**

**Classes:**

- `DOIValidator` - Validate and normalize DOI strings
- `DOIManager` - Manage DOI collections
- `DOIResolver` - Resolve DOIs to metadata

**Functions:**

- `merge_doi_files()` - Merge multiple DOI files
- `filter_dois_by_pattern()` - Filter DOIs by regex
- `validate_doi_file()` - Validate DOI files

### 3. config.py

**Configuration file**

**Settings:**

- API credentials (ELSEVIER_API_KEY, INSTITUTIONAL_TOKEN)
- Collection parameters (MAX_RESULTS, API_DELAY)
- Search configuration (CUSTOM_KEYWORDS, DATE_RANGE)
- Output configuration
- Advanced settings

### 4. examples.py

**Example scripts**

**Examples:**

1. Basic DOI collection
2. DOI validation
3. DOI manager usage
4. Metadata retrieval
5. Custom keywords

### 5. verify_setup.py

**Setup verification script**

**Checks:**

- Python version (3.7+)
- Dependencies installed
- Configuration valid
- File structure complete
- API connection working

## 🔄 Workflow

### Phase 1: Setup

1. Install Python 3.7+
2. Install dependencies: `pip install -r requirements.txt`
3. Get Elsevier API key from https://dev.elsevier.com/
4. Configure `config.py` with API key
5. Run verification: `python verify_setup.py`

### Phase 2: Collection

1. Run collector: `python doi_collector.py`
2. Monitor progress in console and `doi_collection.log`
3. Checkpoints saved automatically every 1000 records
4. Results saved to `collected_dois/` directory

### Phase 3: Output

1. JSON format - Complete data with metadata
2. CSV format - Spreadsheet compatible
3. TXT format - Simple list
4. Log file - Detailed execution log
5. Failed queries log - Error tracking

## 📊 Expected Results

**Target:** ~20,000 DOIs

**Data Sources:**

- Scopus: 80+ million records across publishers
- ScienceDirect: 16+ million Elsevier articles

**Output Formats:**

- JSON: Structured data with metadata
- CSV: DOI and URL columns
- TXT: One DOI per line

## 🔧 Technical Details

### API Specifications

**Scopus API:**

- Endpoint: https://api.elsevier.com/content/search/scopus
- Results per page: Max 25
- Rate limit: 2 requests/second with API key

**ScienceDirect API:**

- Endpoint: https://api.elsevier.com/content/search/sciencedirect
- Results per page: Max 100
- Rate limit: 2 requests/second with API key

### Search Strategy

**Query Construction:**

```
TITLE-ABS-KEY("Thermoelectric") OR
TITLE-ABS-KEY("Seebeck Coefficient") OR
TITLE-ABS-KEY("Figure of Merit") OR ...
```

**Pagination:**

- Automatic offset calculation
- Batch processing
- Progress tracking

### Robustness Features

1. **Error Handling**
   - Request timeouts
   - HTTP error catching
   - Failed query logging

2. **Rate Limiting**
   - Configurable delay between requests
   - Respect API quotas

3. **Checkpoint System**
   - Auto-save every N records
   - Resume capability
   - Data loss prevention

4. **Deduplication**
   - Set-based storage
   - Automatic duplicate removal
   - Merge across sources

## 📈 Performance Estimates

**For ~20,000 DOIs:**

With Scopus (25 results/request):

- Requests needed: ~800
- Time with 1s delay: ~13 minutes
- Time with 2s delay: ~27 minutes

With ScienceDirect (100 results/request):

- Requests needed: ~200
- Time with 1s delay: ~3.3 minutes
- Time with 2s delay: ~6.7 minutes

**Combined (with overlap removal):** ~15-30 minutes

## 🛠️ Customization Options

### 1. Change Keywords

Edit `doi_collector.py` or use `CUSTOM_KEYWORDS` in config:

```python
collector.KEYWORDS = ["Your", "Custom", "Keywords"]
```

### 2. Add Date Filtering

Modify `build_query()` method:

```python
query += " AND PUBYEAR > 2015"
```

### 3. Filter by Journal

Add to query:

```python
query += ' AND SRCTITLE("Journal Name")'
```

### 4. Limit by Document Type

Add to query:

```python
query += ' AND DOCTYPE(ar)'  # ar = article
```

## 📚 Use Cases

### Academic Research

- Literature review for thermoelectric materials
- Citation analysis
- Trend identification

### Data Science

- Build training datasets
- Text mining corpus
- Bibliometric analysis

### Library Science

- Collection management
- Research impact assessment
- Acquisition recommendations

## 🔮 Future Enhancements

### Stage 2 (Metadata Extraction)

- Download full metadata for each DOI
- Extract: authors, abstracts, citations, keywords
- Build structured database

### Stage 3 (Content Analysis)

- Download full-text articles
- Extract figures and tables
- Mine experimental data

### Stage 4 (Data Processing)

- Natural language processing
- Machine learning on abstracts
- Network analysis of citations

## 🐛 Troubleshooting

### Common Issues

1. **"No API key"**
   - Add key to `config.py`

2. **"Rate limit exceeded"**
   - Increase `API_DELAY` in config

3. **"Authentication failed"**
   - Verify API key is correct
   - Check if key is active

4. **"No results found"**
   - Check keywords
   - Verify API connectivity

5. **"Timeout errors"**
   - Increase `REQUEST_TIMEOUT`
   - Check internet connection

## 📋 Requirements

### System Requirements

- Python 3.7 or higher
- Internet connection
- 100 MB free disk space (for ~20,000 DOIs)

### Python Dependencies

- requests ≥ 2.28.0
- beautifulsoup4 ≥ 4.12.0
- lxml ≥ 4.9.0
- pandas ≥ 1.5.0
- numpy ≥ 1.23.0

### API Requirements

- Elsevier API Key (free tier available)
- Optional: Institutional token

## 📄 License & Ethics

**Academic Use:**

- Respect Elsevier's terms of service
- Follow API usage policies
- Cite sources appropriately

**Rate Limiting:**

- Default 1 second delay is recommended
- 2 requests/second is API maximum
- Be courteous to API resources

**Data Usage:**

- DOIs are public identifiers
- Metadata is subject to publisher terms
- Full-text requires access rights

## 🎓 Research Context

**Thermoelectric Materials Research:**

Thermoelectrics are crucial for:

- Waste heat recovery
- Solid-state cooling
- Renewable energy
- Space applications

**Key Parameters:**

- Seebeck coefficient (S)
- Electrical conductivity (σ)
- Thermal conductivity (κ)
- Figure of merit (ZT = S²σT/κ)

**Research Areas:**

- Material synthesis
- Property characterization
- Device fabrication
- Applications development

## 📞 Support

**Resources:**

- README.md - Full documentation
- QUICKSTART.md - 5-minute guide
- examples.py - Code examples
- doi_collection.log - Runtime logs

**External Links:**

- Elsevier Developer Portal: https://dev.elsevier.com/
- Scopus API Docs: https://dev.elsevier.com/documentation/ScopusSearchAPI.wadl
- DOI System: https://www.doi.org/

---

**Project Version:** 1.0  
**Created:** February 15, 2026  
**Purpose:** Stage 1 - DOI Collection for Thermoelectric Materials Research  
**Expected Output:** ~20,000 DOIs from Elsevier journals
