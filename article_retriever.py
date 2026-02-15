"""
Stage 2: Article Retrieval via Elsevier API
Downloads full-text articles in XML format for data extraction

Features:
- Fetches articles using DOIs from Stage 1
- Downloads XML format for structured parsing
- Handles authentication and rate limiting
- Implements checkpoint system for resumability
- Error handling and retry logic
"""

import requests
import json
import time
from datetime import datetime
from pathlib import Path
import logging
from typing import List, Dict, Set
import xml.etree.ElementTree as ET


class ElsevierArticleRetriever:
    """
    Retrieves full-text articles from Elsevier API in XML format.
    """
    
    # Elsevier API endpoints
    ARTICLE_RETRIEVAL_URL = "https://api.elsevier.com/content/article/doi/{doi}"
    
    def __init__(self, api_key: str = None, inst_token: str = None, 
                 proxies: dict = None, bypass_proxy: bool = False):
        """
        Initialize the article retriever.
        
        Args:
            api_key: Elsevier API key (required)
            inst_token: Institutional token (optional, for enhanced access)
            proxies: Dictionary of proxy settings (optional)
            bypass_proxy: If True, ignore system proxy settings
        """
        self.api_key = api_key
        self.inst_token = inst_token
        self.session = requests.Session()
        
        # Configure proxy settings
        if bypass_proxy:
            self.session.trust_env = False
            self.session.proxies = {}
        elif proxies:
            self.session.proxies.update(proxies)
        
        self.downloaded_dois = set()
        self.failed_dois = []
        self.skipped_dois = []
        
        # Setup logging
        self.setup_logging()
        
        # Create output directories
        self.xml_dir = Path("downloaded_articles/xml")
        self.xml_dir.mkdir(parents=True, exist_ok=True)
        
        self.metadata_dir = Path("downloaded_articles/metadata")
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        self.checkpoint_dir = Path("downloaded_articles/checkpoints")
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('article_retrieval.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def fetch_article_xml(self, doi: str) -> Dict:
        """
        Fetch full-text article in XML format using DOI.
        
        Args:
            doi: Article DOI
            
        Returns:
            Dictionary with XML content and metadata, or None if failed
        """
        if not self.api_key:
            self.logger.warning("No API key provided. Cannot retrieve articles.")
            return None
        
        headers = {
            "X-ELS-APIKey": self.api_key,
            "Accept": "text/xml"  # Request XML format
        }
        
        if self.inst_token:
            headers["X-ELS-Insttoken"] = self.inst_token
        
        url = self.ARTICLE_RETRIEVAL_URL.format(doi=doi)
        
        try:
            self.logger.info(f"Fetching article: {doi}")
            response = self.session.get(
                url,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return {
                    "doi": doi,
                    "xml_content": response.text,
                    "status": "success",
                    "timestamp": datetime.now().isoformat()
                }
            elif response.status_code == 404:
                self.logger.warning(f"Article not found: {doi}")
                return {
                    "doi": doi,
                    "status": "not_found",
                    "timestamp": datetime.now().isoformat()
                }
            elif response.status_code == 403:
                self.logger.warning(f"Access forbidden (no subscription): {doi}")
                return {
                    "doi": doi,
                    "status": "forbidden",
                    "timestamp": datetime.now().isoformat()
                }
            elif response.status_code == 429:
                self.logger.warning(f"Rate limit exceeded. Waiting...")
                return {
                    "doi": doi,
                    "status": "rate_limit",
                    "timestamp": datetime.now().isoformat()
                }
            else:
                self.logger.error(f"HTTP {response.status_code}: {doi}")
                return {
                    "doi": doi,
                    "status": f"error_{response.status_code}",
                    "timestamp": datetime.now().isoformat()
                }
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request error for {doi}: {e}")
            return {
                "doi": doi,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def save_article_xml(self, doi: str, xml_content: str, metadata: Dict):
        """
        Save article XML and metadata to files.
        
        Args:
            doi: Article DOI
            xml_content: XML content string
            metadata: Metadata dictionary
        """
        # Sanitize DOI for filename (replace / with _)
        safe_doi = doi.replace("/", "_").replace(":", "_")
        
        # Save XML content
        xml_file = self.xml_dir / f"{safe_doi}.xml"
        with open(xml_file, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        # Save metadata
        meta_file = self.metadata_dir / f"{safe_doi}.json"
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        self.logger.info(f"Saved: {xml_file.name}")
    
    def download_articles(self, dois: List[str], delay: float = 1.0, 
                         checkpoint_interval: int = 100, max_articles: int = None):
        """
        Download multiple articles with rate limiting and checkpointing.
        
        Args:
            dois: List of DOIs to download
            delay: Delay between requests (seconds)
            checkpoint_interval: Save checkpoint every N articles
            max_articles: Maximum number of articles to download (None for all)
        """
        total_dois = len(dois)
        if max_articles:
            total_dois = min(total_dois, max_articles)
        
        self.logger.info(f"Starting article download: {total_dois} articles")
        self.logger.info(f"Rate limit delay: {delay}s")
        self.logger.info(f"Checkpoint interval: {checkpoint_interval} articles")
        
        success_count = 0
        failed_count = 0
        skipped_count = 0
        
        for idx, doi in enumerate(dois[:total_dois], 1):
            # Skip if already downloaded
            safe_doi = doi.replace("/", "_").replace(":", "_")
            xml_file = self.xml_dir / f"{safe_doi}.xml"
            
            if xml_file.exists():
                self.logger.info(f"[{idx}/{total_dois}] Already downloaded: {doi}")
                self.downloaded_dois.add(doi)
                skipped_count += 1
                continue
            
            # Fetch article
            result = self.fetch_article_xml(doi)
            
            if result:
                if result["status"] == "success":
                    # Save XML and metadata
                    self.save_article_xml(
                        doi, 
                        result["xml_content"],
                        {
                            "doi": doi,
                            "download_date": result["timestamp"],
                            "format": "xml",
                            "source": "Elsevier API"
                        }
                    )
                    self.downloaded_dois.add(doi)
                    success_count += 1
                    self.logger.info(f"[{idx}/{total_dois}] Success: {doi}")
                
                elif result["status"] == "rate_limit":
                    # Handle rate limit - wait longer and retry
                    self.logger.warning(f"Rate limit hit. Waiting 60s...")
                    time.sleep(60)
                    # Retry this DOI
                    result = self.fetch_article_xml(doi)
                    if result and result["status"] == "success":
                        self.save_article_xml(doi, result["xml_content"], 
                                             {"doi": doi, "download_date": result["timestamp"]})
                        self.downloaded_dois.add(doi)
                        success_count += 1
                    else:
                        self.failed_dois.append({"doi": doi, "reason": "rate_limit_retry_failed"})
                        failed_count += 1
                
                else:
                    # Other failures
                    self.failed_dois.append({"doi": doi, "reason": result["status"]})
                    failed_count += 1
                    self.logger.warning(f"[{idx}/{total_dois}] Failed: {doi} ({result['status']})")
            
            # Rate limiting delay
            if idx < total_dois:
                time.sleep(delay)
            
            # Checkpoint
            if idx % checkpoint_interval == 0:
                self.save_checkpoint(f"progress_{idx}")
                self.logger.info(f"[CHECKPOINT] Saved at {idx}/{total_dois}")
        
        # Final summary
        self.logger.info("=" * 70)
        self.logger.info("Download Complete!")
        self.logger.info(f"Total processed: {total_dois}")
        self.logger.info(f"Successfully downloaded: {success_count}")
        self.logger.info(f"Failed: {failed_count}")
        self.logger.info(f"Skipped (already downloaded): {skipped_count}")
        self.logger.info("=" * 70)
        
        # Save final checkpoint
        self.save_checkpoint("final")
        self.save_failed_dois()
    
    def save_checkpoint(self, name: str):
        """Save checkpoint of downloaded DOIs."""
        checkpoint_file = self.checkpoint_dir / f"checkpoint_{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(checkpoint_file, 'w') as f:
            json.dump({
                "downloaded_dois": list(self.downloaded_dois),
                "failed_dois": self.failed_dois,
                "timestamp": datetime.now().isoformat()
            }, f, indent=2)
        
        self.logger.info(f"Checkpoint saved: {checkpoint_file.name}")
    
    def save_failed_dois(self):
        """Save list of failed DOIs."""
        failed_file = self.checkpoint_dir / f"failed_dois_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(failed_file, 'w') as f:
            json.dump(self.failed_dois, f, indent=2)
        
        self.logger.info(f"Failed DOIs saved: {failed_file.name}")
    
    def load_checkpoint(self, checkpoint_file: Path) -> Set[str]:
        """Load previously downloaded DOIs from checkpoint."""
        if checkpoint_file.exists():
            with open(checkpoint_file, 'r') as f:
                data = json.load(f)
                return set(data.get("downloaded_dois", []))
        return set()


def main():
    """Main execution for article retrieval"""
    print("=" * 70)
    print("Stage 2: Article Retrieval (XML Format)")
    print("=" * 70)
    print()
    
    import config
    import os
    
    # Configure proxy bypass
    bypass_proxy = False
    if hasattr(config, 'BYPASS_PROXY') and config.BYPASS_PROXY:
        bypass_proxy = True
        os.environ['NO_PROXY'] = '*'
        print("[WARNING] Proxy bypass enabled")
    
    # Initialize retriever
    retriever = ElsevierArticleRetriever(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN,
        proxies=None,
        bypass_proxy=bypass_proxy
    )
    
    # Load DOIs from checkpoint
    dois_file = Path("collected_dois/checkpoint_continuous.json")
    if not dois_file.exists():
        # Try latest checkpoint
        dois_dir = Path("collected_dois")
        checkpoints = sorted(dois_dir.glob("*.json"))
        if checkpoints:
            dois_file = checkpoints[-1]
        else:
            print("[ERROR] No DOI files found!")
            return
    
    print(f"[INFO] Loading DOIs from: {dois_file.name}")
    with open(dois_file, 'r') as f:
        dois = json.load(f)
        if isinstance(dois, dict):
            dois = dois.get("dois", [])
    
    print(f"[INFO] Loaded {len(dois)} DOIs")
    print()
    
    # Get configuration
    delay = config.API_DELAY if hasattr(config, 'API_DELAY') else 2.0  # Slower for article retrieval
    max_articles = config.MAX_RESULTS if hasattr(config, 'MAX_RESULTS') else 1000  # Limit for testing
    
    print(f"Configuration:")
    print(f"  API delay: {delay}s")
    print(f"  Max articles to download: {max_articles}")
    print(f"  Checkpoint interval: 100 articles")
    print()
    
    # Download articles
    retriever.download_articles(
        dois=dois,
        delay=delay,
        checkpoint_interval=100,
        max_articles=max_articles
    )
    
    print()
    print("[COMPLETE] Article retrieval finished!")
    print(f"XML files saved in: downloaded_articles/xml/")
    print(f"Metadata saved in: downloaded_articles/metadata/")


if __name__ == "__main__":
    main()
