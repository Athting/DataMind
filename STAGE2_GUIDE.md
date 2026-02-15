# Stage 2: Article Retrieval Guide

## Overview
Stage 2 downloads full-text scientific articles in XML format using the DOIs collected in Stage 1.

## Features

### ✅ XML Format
- **Structured Content**: Preserves document structure (headings, paragraphs, tables, figures)
- **Machine-Friendly**: Easy to parse programmatically
- **Complete Metadata**: Includes authors, affiliations, references, etc.

### ✅ Smart Retrieval
- **Rate Limiting**: Respects API limits (2s delay between requests)
- **Authentication**: Uses your Elsevier API key
- **Error Handling**: Handles 404, 403, rate limits gracefully
- **Checkpointing**: Saves progress every 100 articles
- **Resumability**: Can resume from checkpoints if interrupted

### ✅ Organized Storage
```
downloaded_articles/
├── xml/              # Full-text XML files
├── metadata/         # Article metadata (JSON)
└── checkpoints/      # Progress checkpoints
```

## Quick Start

### 1. Verify API Key
```python
python test_api_key.py
```

### 2. Download Articles
```python
python article_retriever.py
```

This will:
- Load DOIs from `collected_dois/checkpoint_continuous.json`
- Download up to 1000 articles (configurable in `config.py`)
- Save XML files to `downloaded_articles/xml/`
- Save checkpoints every 100 articles

### 3. Monitor Progress
Check the log file:
```
article_retrieval.log
```

## Configuration

Edit `config.py`:

```python
# Maximum articles to download
MAX_ARTICLES_TO_DOWNLOAD = 1000

# API delay (seconds)
ARTICLE_API_DELAY = 2.0

# Checkpoint frequency
ARTICLE_CHECKPOINT_FREQUENCY = 100
```

## API Rate Limits

**Elsevier API Limits:**
- **With API Key**: 2 requests/second
- **With Institutional Token**: Higher limits

**Recommendations:**
- Use `ARTICLE_API_DELAY = 2.0` (0.5 requests/second) to be safe
- Download during off-peak hours
- Start with small batches (100-1000 articles)

## File Naming

DOIs are sanitized for filenames:
- `/` → `_`
- `:` → `_`

**Example:**
- DOI: `10.1016/j.energy.2023.12345`
- Filename: `10.1016_j.energy.2023.12345.xml`

## Handling Errors

### Common Issues:

**1. 404 Not Found**
- Article doesn't exist in Elsevier database
- Logged in `failed_dois_*.json`

**2. 403 Forbidden**
- No institutional access to article
- Need subscription or institutional token
- Logged separately

**3. 429 Rate Limit**
- Too many requests
- Script automatically waits 60s and retries

**4. Network Timeout**
- Connection issues
- Check internet connection
- Retry failed DOIs later

## Resume Interrupted Downloads

If download is interrupted:

```python
python article_retriever.py
```

The script automatically:
- Skips already downloaded articles
- Continues from where it stopped
- Uses existing checkpoints

## Output Files

### XML Files
Located in `downloaded_articles/xml/`
- Full-text article content
- Structured XML format
- Includes all sections, tables, figures

### Metadata Files
Located in `downloaded_articles/metadata/`
- Download date/time
- Source information
- Format details

### Checkpoint Files
Located in `downloaded_articles/checkpoints/`
- List of downloaded DOIs
- Failed DOIs with reasons
- Timestamp information

## Next Steps

After downloading articles:
1. **Verify XMLs**: Check a few files are valid XML
2. **Count Downloads**: See how many succeeded
3. **Retry Failed**: Re-run for failed DOIs
4. **Stage 3**: Extract thermoelectric data from XML files

## Example Usage

```python
from article_retriever import ElsevierArticleRetriever
import json

# Initialize
retriever = ElsevierArticleRetriever(
    api_key="YOUR_API_KEY"
)

# Load DOIs
with open("collected_dois/checkpoint_continuous.json") as f:
    dois = json.load(f)

# Download first 100 articles
retriever.download_articles(
    dois=dois[:100],
    delay=2.0,
    checkpoint_interval=25
)
```

## Troubleshooting

**Problem**: No articles downloaded
- ✅ Check API key is valid
- ✅ Check internet connection
- ✅ Verify DOI list is loaded

**Problem**: All articles fail with 403
- ✅ Need institutional access
- ✅ Add `INSTITUTIONAL_TOKEN` to config
- ✅ Contact your library

**Problem**: Rate limit errors
- ✅ Increase `ARTICLE_API_DELAY` to 3.0 or higher
- ✅ Reduce batch size
- ✅ Wait and retry later

## Performance Tips

1. **Start Small**: Test with 10-50 articles first
2. **Monitor Logs**: Watch `article_retrieval.log`
3. **Check Quotas**: Track your API usage
4. **Night Runs**: Schedule large downloads overnight
5. **Batch Processing**: Download in batches of 500-1000

## Statistics

Track your progress:
- **Success Rate**: Successful / Total
- **Access Rate**: Non-403 / Total
- **Download Speed**: Articles / Hour
- **Storage Used**: GB of XML files

---

**Ready for Stage 3?**
Once you have XML files, proceed to data extraction!
