"""
Enhanced DOI Collector - Bypasses 5000 result pagination limit
Splits queries by year ranges to collect more results
"""

import requests
import json
import time
from datetime import datetime
from pathlib import Path
import logging
from doi_collector import ElsevierDOICollector


class EnhancedDOICollector(ElsevierDOICollector):
    """Enhanced collector that bypasses pagination limits using year-based splitting"""
    
    def collect_with_year_splitting(self, start_year=2000, end_year=2026, results_per_year=5000, delay=1.0, target_total=None):
        """
        Collect DOIs by splitting into year ranges to bypass pagination limits.
        
        Args:
            start_year: Starting year for collection
            end_year: Ending year for collection
            results_per_year: Max results to collect per year
            delay: Delay between requests
            target_total: Stop when this many total DOIs collected (None for no limit)
            
        Returns:
            Set of collected DOIs
        """
        self.logger.info(f"Starting year-based collection from {start_year} to {end_year}")
        if target_total:
            self.logger.info(f"Target: {target_total} total DOIs")
        
        # Track for checkpointing based on total count
        last_checkpoint_count = (len(self.collected_dois) // 2000) * 2000
        
        for year in range(start_year, end_year + 1):
            # Check if we've reached target
            if target_total and len(self.collected_dois) >= target_total:
                self.logger.info(f"\n✓ Reached target of {target_total} DOIs!")
                break
            
            self.logger.info(f"\n{'=' * 60}")
            self.logger.info(f"Collecting DOIs for year: {year}")
            self.logger.info(f"{'=' * 60}")
            
            # Build query with year filter
            base_query = self.build_query(self.KEYWORDS)
            year_query = f"({base_query}) AND PUBYEAR = {year}"
            
            # Collect from Scopus for this year
            remaining = target_total - len(self.collected_dois) if target_total else results_per_year
            max_for_year = min(results_per_year, remaining) if target_total else results_per_year
            
            self.collect_from_scopus_with_limit(year_query, max_for_year, delay)
            
            self.logger.info(f"Year {year} complete. Total unique DOIs: {len(self.collected_dois)}")
            
            # Save checkpoint after each year
            self.save_checkpoint(f"year_{year}")
            
            # Also save checkpoint at 2000-record intervals based on total count
            current_checkpoint_milestone = (len(self.collected_dois) // 2000) * 2000
            if current_checkpoint_milestone > last_checkpoint_count and current_checkpoint_milestone > 0:
                self.logger.info(f"[MILESTONE] Reached {current_checkpoint_milestone}+ DOIs")
                last_checkpoint_count = current_checkpoint_milestone
        
        return self.collected_dois
    
    def collect_from_scopus_with_limit(self, query, max_results, delay, start_offset=0):
        """
        Collect from Scopus with a result limit.
        
        Args:
            query: Search query
            max_results: Max results to collect
            delay: Delay between requests
            start_offset: Starting offset for collection (default: 0)
        """
        start = start_offset
        count = 25
        collected_for_query = 0
        
        # Track last checkpoint for 2000-record intervals
        last_checkpoint_count = (len(self.collected_dois) // 2000) * 2000
        
        # Get first batch
        data = self.search_scopus(query, start, count)
        if not data:
            self.logger.warning(f"No data returned for query")
            return
        
        total_results = self.get_total_results(data, "scopus")
        self.logger.info(f"Total results for this query: {total_results}")
        
        if max_results:
            total_results = min(total_results, max_results)
        
        # Process first batch
        dois = self.extract_dois_from_scopus(data)
        new_dois = [d for d in dois if d not in self.collected_dois]
        self.collected_dois.update(dois)
        collected_for_query += len(dois)
        
        self.logger.info(f"Batch: {len(dois)} DOIs ({len(new_dois)} new)")
        
        # Check if we crossed a checkpoint milestone
        current_milestone = (len(self.collected_dois) // 2000) * 2000
        if current_milestone > last_checkpoint_count and current_milestone > 0:
            self.save_checkpoint(f"milestone_{current_milestone}")
            last_checkpoint_count = current_milestone
        
        # Continue with remaining batches
        start += count
        while start < total_results and start < 5000:  # Scopus hard limit
            time.sleep(delay)
            
            data = self.search_scopus(query, start, count)
            if not data:
                self.logger.warning(f"Failed at offset {start}")
                start += count
                continue
            
            dois = self.extract_dois_from_scopus(data)
            new_dois = [d for d in dois if d not in self.collected_dois]
            self.collected_dois.update(dois)
            collected_for_query += len(dois)
            
            self.logger.info(f"Progress: {start + count}/{total_results} | "
                           f"Batch: {len(dois)} DOIs ({len(new_dois)} new) | "
                           f"Total unique: {len(self.collected_dois)}")
            
            # Check if we crossed a checkpoint milestone
            current_milestone = (len(self.collected_dois) // 2000) * 2000
            if current_milestone > last_checkpoint_count and current_milestone > 0:
                self.save_checkpoint(f"milestone_{current_milestone}")
                last_checkpoint_count = current_milestone
            
            start += count


def main():
    """Main execution for enhanced collection"""
    print("=" * 60)
    print("Enhanced DOI Collector - Year-Based Splitting")
    print("Bypasses 5000 result limit by splitting queries")
    print("=" * 60)
    print()
    
    import config
    import os
    
    # Configure proxy bypass
    bypass_proxy = False
    if hasattr(config, 'BYPASS_PROXY') and config.BYPASS_PROXY:
        bypass_proxy = True
        os.environ['NO_PROXY'] = '*'
        print("⚠ Proxy bypass enabled")
    
    # Initialize enhanced collector
    collector = EnhancedDOICollector(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN,
        proxies=None,
        bypass_proxy=bypass_proxy
    )
    
    # Load existing DOIs from checkpoint
    checkpoint_dir = Path("collected_dois")
    if checkpoint_dir.exists():
        checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))
        if checkpoints:
            latest = checkpoints[-1]
            print(f"📂 Loading existing DOIs from: {latest.name}")
            with open(latest, 'r') as f:
                existing_dois = json.load(f)
                collector.collected_dois.update(existing_dois)
            print(f"✓ Loaded {len(collector.collected_dois)} existing DOIs")
            print()
    
    # Collect with year splitting (2000-2026)
    print("Starting year-based collection...")
    print("This will collect up to 5000 results per year")
    print("Estimated: 25+ years × 5000 = 100,000+ potential DOIs")
    print()
    
    # Ask user for year range
    start_year = 2000
    end_year = 2026
    
    if hasattr(config, 'DATE_RANGE_START') and config.DATE_RANGE_START:
        start_year = int(config.DATE_RANGE_START)
    if hasattr(config, 'DATE_RANGE_END') and config.DATE_RANGE_END:
        end_year = int(config.DATE_RANGE_END)
    
    print(f"Year range: {start_year} - {end_year}")
    
    # Get target from config
    target_dois = config.MAX_RESULTS if hasattr(config, 'MAX_RESULTS') else None
    if target_dois:
        print(f"Target DOIs: {target_dois}")
    print()
    
    # Collect
    delay = config.API_DELAY if hasattr(config, 'API_DELAY') else 1.0
    dois = collector.collect_with_year_splitting(
        start_year=start_year,
        end_year=end_year,
        results_per_year=5000,
        delay=delay,
        target_total=target_dois
    )
    
    # Check if we need more from ScienceDirect
    if target_dois and len(dois) >= target_dois:
        print(f"\n✓ Target of {target_dois} DOIs reached!")
    else:
        # Add ScienceDirect collection
        print("\n" + "=" * 60)
        print("Adding results from ScienceDirect API")
        print("=" * 60)
        
        remaining = (target_dois - len(dois)) if target_dois else 5000
        base_query = collector.build_query(collector.KEYWORDS)
        collector.collect_from_sciencedirect(base_query, max_results=remaining, delay=delay)
    
    # Save final results
    collector.save_results("dois_thermoelectric_enhanced")
    
    # Generate report
    report = collector.generate_report()
    print("\n" + report)
    
    print(f"\n✓ Enhanced collection complete!")
    print(f"Total unique DOIs collected: {len(dois)}")


if __name__ == "__main__":
    main()
