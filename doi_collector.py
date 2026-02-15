"""
DOI Collector for Thermoelectric Materials Research
Stage 1: Collection of Article Identifiers (DOIs) from Elsevier Journals

This script queries Elsevier's Scopus API and performs web scraping to collect
DOIs of research articles related to thermoelectric materials.
"""

import requests
import json
import csv
import time
from datetime import datetime
from typing import List, Dict, Set
import logging
from pathlib import Path
import re


class ElsevierDOICollector:
    """
    Collector for DOIs from Elsevier journals using Scopus API and web scraping.
    """
    
    # Elsevier API endpoints
    SCOPUS_SEARCH_URL = "https://api.elsevier.com/content/search/scopus"
    SCIENCEDIRECT_SEARCH_URL = "https://api.elsevier.com/content/search/sciencedirect"
    
    # Search keywords for thermoelectric materials
    KEYWORDS = [
        "Thermoelectric",
        "Seebeck Coefficient",
        "Figure of Merit",
        "ZT value",
        "Thermoelectric power",
        "Thermal conductivity thermoelectric"
    ]
    
    def __init__(self, api_key: str = None, inst_token: str = None, proxies: dict = None, bypass_proxy: bool = False):
        """
        Initialize the DOI collector.
        
        Args:
            api_key: Elsevier API key (required for API access)
            inst_token: Institutional token (optional, for enhanced access)
            proxies: Dictionary of proxy settings (optional)
            bypass_proxy: If True, ignore system proxy settings
        """
        self.api_key = api_key
        self.inst_token = inst_token
        self.session = requests.Session()
        
        # Configure proxy settings
        if bypass_proxy:
            # Completely bypass proxy by disabling trust_env
            self.session.trust_env = False
            self.session.proxies = {}
        elif proxies:
            self.session.proxies.update(proxies)
        
        self.collected_dois = set()
        self.failed_queries = []
        
        # Setup logging
        self.setup_logging()
        
        # Create output directory
        self.output_dir = Path("collected_dois")
        self.output_dir.mkdir(exist_ok=True)
        
    def setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('doi_collection.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def build_query(self, keywords: List[str]) -> str:
        """
        Build a search query from keywords.
        
        Args:
            keywords: List of search keywords
            
        Returns:
            Formatted query string
        """
        # Combine keywords with OR operator
        query_parts = [f'TITLE-ABS-KEY("{keyword}")' for keyword in keywords]
        return " OR ".join(query_parts)
    
    def search_scopus(self, query: str, start: int = 0, count: int = 25) -> Dict:
        """
        Search Scopus database via API.
        
        Args:
            query: Search query string
            start: Starting index for results
            count: Number of results per page (max 25 for Scopus)
            
        Returns:
            Dictionary containing search results
        """
        if not self.api_key:
            self.logger.warning("No API key provided. API search skipped.")
            return None
        
        headers = {
            "X-ELS-APIKey": self.api_key,
            "Accept": "application/json"
        }
        
        if self.inst_token:
            headers["X-ELS-Insttoken"] = self.inst_token
        
        params = {
            "query": query,
            "start": start,
            "count": count
        }
        
        # Only use COMPLETE view if institutional token is available
        if self.inst_token:
            params["view"] = "COMPLETE"
        
        try:
            self.logger.info(f"Querying Scopus API (start={start}, count={count})")
            response = self.session.get(
                self.SCOPUS_SEARCH_URL,
                headers=headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Scopus API error: {e}")
            self.failed_queries.append({
                "query": query,
                "start": start,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            return None
    
    def search_sciencedirect(self, query: str, start: int = 0, count: int = 100) -> Dict:
        """
        Search ScienceDirect via API.
        
        Args:
            query: Search query string
            start: Starting index for results
            count: Number of results per page (max 100 for ScienceDirect)
            
        Returns:
            Dictionary containing search results
        """
        if not self.api_key:
            self.logger.warning("No API key provided. API search skipped.")
            return None
        
        headers = {
            "X-ELS-APIKey": self.api_key,
            "Accept": "application/json"
        }
        
        if self.inst_token:
            headers["X-ELS-Insttoken"] = self.inst_token
        
        params = {
            "query": query,
            "start": start,
            "count": count
        }
        
        try:
            self.logger.info(f"Querying ScienceDirect API (start={start}, count={count})")
            response = self.session.get(
                self.SCIENCEDIRECT_SEARCH_URL,
                headers=headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"ScienceDirect API error: {e}")
            self.failed_queries.append({
                "query": query,
                "start": start,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            return None
    
    def extract_dois_from_scopus(self, data: Dict) -> List[str]:
        """
        Extract DOIs from Scopus API response.
        
        Args:
            data: Response data from Scopus API
            
        Returns:
            List of DOIs
        """
        dois = []
        
        if not data or "search-results" not in data:
            return dois
        
        entries = data.get("search-results", {}).get("entry", [])
        
        for entry in entries:
            doi = entry.get("prism:doi")
            if doi:
                dois.append(doi)
        
        return dois
    
    def extract_dois_from_sciencedirect(self, data: Dict) -> List[str]:
        """
        Extract DOIs from ScienceDirect API response.
        
        Args:
            data: Response data from ScienceDirect API
            
        Returns:
            List of DOIs
        """
        dois = []
        
        if not data or "results" not in data:
            return dois
        
        entries = data.get("results", [])
        
        for entry in entries:
            doi = entry.get("doi")
            if doi:
                dois.append(doi)
        
        return dois
    
    def get_total_results(self, data: Dict, source: str = "scopus") -> int:
        """
        Get total number of results from API response.
        
        Args:
            data: Response data
            source: Data source ("scopus" or "sciencedirect")
            
        Returns:
            Total number of results
        """
        if not data:
            return 0
        
        if source == "scopus":
            return int(data.get("search-results", {}).get("opensearch:totalResults", 0))
        elif source == "sciencedirect":
            return int(data.get("resultsFound", 0))
        
        return 0
    
    def collect_all_dois(self, max_results: int = None, delay: float = 1.0) -> Set[str]:
        """
        Collect all DOIs using multiple search strategies.
        
        Args:
            max_results: Maximum number of results to collect (None for all)
            delay: Delay between API calls in seconds
            
        Returns:
            Set of collected DOIs
        """
        self.logger.info("Starting DOI collection...")
        self.logger.info(f"Using keywords: {', '.join(self.KEYWORDS)}")
        
        # Build query
        query = self.build_query(self.KEYWORDS)
        
        # Collect from Scopus
        self.logger.info("=" * 60)
        self.logger.info("Collecting from Scopus API")
        self.logger.info("=" * 60)
        self.collect_from_scopus(query, max_results, delay)
        
        # Collect from ScienceDirect
        self.logger.info("=" * 60)
        self.logger.info("Collecting from ScienceDirect API")
        self.logger.info("=" * 60)
        self.collect_from_sciencedirect(query, max_results, delay)
        
        self.logger.info("=" * 60)
        self.logger.info(f"Collection complete! Total unique DOIs: {len(self.collected_dois)}")
        self.logger.info("=" * 60)
        
        return self.collected_dois
    
    def collect_from_scopus(self, query: str, max_results: int = None, delay: float = 1.0):
        """
        Collect DOIs from Scopus.
        
        Args:
            query: Search query
            max_results: Maximum number of results (None for all)
            delay: Delay between requests
        """
        start = 0
        count = 25  # Scopus max per request
        total_collected = 0
        
        # Get first batch to determine total results
        data = self.search_scopus(query, start, count)
        if not data:
            self.logger.warning("Failed to retrieve initial Scopus data")
            return
        
        total_results = self.get_total_results(data, "scopus")
        self.logger.info(f"Total Scopus results found: {total_results}")
        
        if max_results:
            total_results = min(total_results, max_results)
        
        # Process first batch
        dois = self.extract_dois_from_scopus(data)
        self.collected_dois.update(dois)
        total_collected += len(dois)
        self.logger.info(f"Collected {len(dois)} DOIs (Total: {len(self.collected_dois)} unique)")
        
        # Continue with remaining batches
        start += count
        while start < total_results:
            time.sleep(delay)  # Rate limiting
            
            data = self.search_scopus(query, start, count)
            if not data:
                self.logger.warning(f"Failed to retrieve data at offset {start}")
                start += count
                continue
            
            dois = self.extract_dois_from_scopus(data)
            self.collected_dois.update(dois)
            total_collected += len(dois)
            
            self.logger.info(f"Progress: {start + count}/{total_results} | "
                           f"Batch: {len(dois)} DOIs | "
                           f"Total unique: {len(self.collected_dois)}")
            
            start += count
            
            # Save checkpoint every 2000 records
            if start % 2000 == 0:
                self.save_checkpoint("scopus")
    
    def collect_from_sciencedirect(self, query: str, max_results: int = None, delay: float = 1.0):
        """
        Collect DOIs from ScienceDirect.
        
        Args:
            query: Search query
            max_results: Maximum number of results (None for all)
            delay: Delay between requests
        """
        start = 0
        count = 100  # ScienceDirect max per request
        total_collected = 0
        
        # Get first batch to determine total results
        data = self.search_sciencedirect(query, start, count)
        if not data:
            self.logger.warning("Failed to retrieve initial ScienceDirect data")
            return
        
        total_results = self.get_total_results(data, "sciencedirect")
        self.logger.info(f"Total ScienceDirect results found: {total_results}")
        
        if max_results:
            total_results = min(total_results, max_results)
        
        # Process first batch
        dois = self.extract_dois_from_sciencedirect(data)
        self.collected_dois.update(dois)
        total_collected += len(dois)
        self.logger.info(f"Collected {len(dois)} DOIs (Total: {len(self.collected_dois)} unique)")
        
        # Continue with remaining batches
        start += count
        while start < total_results:
            time.sleep(delay)  # Rate limiting
            
            data = self.search_sciencedirect(query, start, count)
            if not data:
                self.logger.warning(f"Failed to retrieve data at offset {start}")
                start += count
                continue
            
            dois = self.extract_dois_from_sciencedirect(data)
            self.collected_dois.update(dois)
            total_collected += len(dois)
            
            self.logger.info(f"Progress: {start + count}/{total_results} | "
                           f"Batch: {len(dois)} DOIs | "
                           f"Total unique: {len(self.collected_dois)}")
            
            start += count
            
            # Save checkpoint every 2000 records
            if start % 2000 == 0:
                self.save_checkpoint("sciencedirect")
    
    def save_checkpoint(self, source: str):
        """Save a checkpoint of collected DOIs to a single persistent file."""
        # Use a single checkpoint file that gets updated
        checkpoint_file = self.output_dir / "checkpoint_continuous.json"
        
        with open(checkpoint_file, 'w') as f:
            json.dump(list(self.collected_dois), f, indent=2)
        
        self.logger.info(f"[CHECKPOINT] {len(self.collected_dois)} DOIs saved to {checkpoint_file.name}")
    
    def save_results(self, filename: str = None):
        """
        Save collected DOIs to files.
        
        Args:
            filename: Base filename (without extension)
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dois_thermoelectric_{timestamp}"
        
        # Save as JSON
        json_file = self.output_dir / f"{filename}.json"
        with open(json_file, 'w') as f:
            json.dump({
                "total_dois": len(self.collected_dois),
                "collection_date": datetime.now().isoformat(),
                "keywords": self.KEYWORDS,
                "dois": sorted(list(self.collected_dois))
            }, f, indent=2)
        
        self.logger.info(f"Saved JSON: {json_file}")
        
        # Save as CSV
        csv_file = self.output_dir / f"{filename}.csv"
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["DOI", "URL"])
            for doi in sorted(self.collected_dois):
                writer.writerow([doi, f"https://doi.org/{doi}"])
        
        self.logger.info(f"Saved CSV: {csv_file}")
        
        # Save as plain text
        txt_file = self.output_dir / f"{filename}.txt"
        with open(txt_file, 'w') as f:
            f.write(f"Thermoelectric Materials DOI Collection\n")
            f.write(f"Collection Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total DOIs: {len(self.collected_dois)}\n")
            f.write(f"Keywords: {', '.join(self.KEYWORDS)}\n")
            f.write(f"\n{'=' * 60}\n\n")
            for doi in sorted(self.collected_dois):
                f.write(f"{doi}\n")
        
        self.logger.info(f"Saved TXT: {txt_file}")
        
        # Save failed queries log
        if self.failed_queries:
            failed_file = self.output_dir / f"{filename}_failed_queries.json"
            with open(failed_file, 'w') as f:
                json.dump(self.failed_queries, f, indent=2)
            
            self.logger.info(f"Saved failed queries log: {failed_file}")
    
    def generate_report(self) -> str:
        """
        Generate a summary report of the collection.
        
        Returns:
            Report string
        """
        report = []
        report.append("=" * 60)
        report.append("DOI COLLECTION REPORT")
        report.append("=" * 60)
        report.append(f"Collection Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Unique DOIs Collected: {len(self.collected_dois)}")
        report.append(f"\nKeywords Used:")
        for keyword in self.KEYWORDS:
            report.append(f"  - {keyword}")
        report.append(f"\nFailed Queries: {len(self.failed_queries)}")
        report.append("=" * 60)
        
        return "\n".join(report)


def main():
    """Main execution function."""
    print("=" * 60)
    print("Thermoelectric Materials DOI Collector - Stage 1")
    print("=" * 60)
    print()
    
    # Load configuration
    import config
    import os
    
    # Configure proxy settings
    proxies = None
    # Configure proxy settings
    bypass_proxy = False
    proxies = None
    
    if hasattr(config, 'BYPASS_PROXY') and config.BYPASS_PROXY:
        # Bypass proxy completely
        bypass_proxy = True
        os.environ['NO_PROXY'] = '*'
        print("⚠ Proxy bypass enabled")
    elif hasattr(config, 'HTTP_PROXY') or hasattr(config, 'HTTPS_PROXY'):
        proxies = {}
        if hasattr(config, 'HTTP_PROXY') and config.HTTP_PROXY:
            proxies['http'] = config.HTTP_PROXY
        if hasattr(config, 'HTTPS_PROXY') and config.HTTPS_PROXY:
            proxies['https'] = config.HTTPS_PROXY
        if proxies:
            print(f"ℹ Using proxy settings")
    
    # Initialize collector
    collector = ElsevierDOICollector(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN,
        proxies=proxies,
        bypass_proxy=bypass_proxy
    )
    
    # Collect DOIs
    max_results = config.MAX_RESULTS if hasattr(config, 'MAX_RESULTS') else None
    delay = config.API_DELAY if hasattr(config, 'API_DELAY') else 1.0
    
    dois = collector.collect_all_dois(max_results=max_results, delay=delay)
    
    # Save results
    collector.save_results()
    
    # Generate and print report
    report = collector.generate_report()
    print("\n" + report)


if __name__ == "__main__":
    main()
