"""
Resume DOI Collection from Last Checkpoint
Continues downloading DOIs from where the last checkpoint left off
Uses year-based collection with 2000-record checkpoint intervals
"""

import json
import time
from datetime import datetime
from pathlib import Path
from doi_collector_enhanced import EnhancedDOICollector
import config


def resume_from_checkpoint():
    """
    Resume DOI collection from the last checkpoint.
    Uses year-based splitting to continue collection.
    """
    print("=" * 70)
    print("Resuming DOI Collection from Last Checkpoint")
    print("Checkpoint Interval: Every 2000 records")
    print("=" * 70)
    print()
    
    # Configure proxy bypass if needed
    import os
    bypass_proxy = False
    if hasattr(config, 'BYPASS_PROXY') and config.BYPASS_PROXY:
        bypass_proxy = True
        os.environ['NO_PROXY'] = '*'
        print("⚠ Proxy bypass enabled")
    
    # Initialize collector
    collector = EnhancedDOICollector(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN,
        proxies=None,
        bypass_proxy=bypass_proxy
    )
    
    # Load existing DOIs from continuous checkpoint
    checkpoint_dir = Path("collected_dois")
    loaded_count = 0
    continuous_checkpoint = checkpoint_dir / "checkpoint_continuous.json"
    
    if continuous_checkpoint.exists():
        print(f"📂 Loading existing DOIs from: {continuous_checkpoint.name}")
        with open(continuous_checkpoint, 'r') as f:
            existing_dois = json.load(f)
            collector.collected_dois.update(existing_dois)
            loaded_count = len(collector.collected_dois)
        print(f"✓ Loaded {loaded_count} existing DOIs")
        print()
    elif checkpoint_dir.exists():
        # Fallback to latest checkpoint if continuous doesn't exist
        checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))
        if checkpoints:
            latest_checkpoint = checkpoints[-1]
            print(f"📂 Loading existing DOIs from: {latest_checkpoint.name}")
            with open(latest_checkpoint, 'r') as f:
                existing_dois = json.load(f)
                collector.collected_dois.update(existing_dois)
                loaded_count = len(collector.collected_dois)
            print(f"✓ Loaded {loaded_count} existing DOIs")
            print()
    
    # Get configuration parameters
    start_year = config.DATE_RANGE_START if hasattr(config, 'DATE_RANGE_START') else 2000
    end_year = config.DATE_RANGE_END if hasattr(config, 'DATE_RANGE_END') else 2026
    max_results = config.MAX_RESULTS if hasattr(config, 'MAX_RESULTS') else None
    delay = config.API_DELAY if hasattr(config, 'API_DELAY') else 1.0
    
    print(f"Configuration:")
    print(f"  Year range: {start_year} - {end_year}")
    print(f"  Current DOI count: {loaded_count}")
    if max_results:
        print(f"  Target: {max_results} total DOIs")
        print(f"  Remaining: {max_results - loaded_count}")
    print(f"  API delay: {delay}s")
    print()
    
    # Resume year-based collection
    print("Starting year-based collection...")
    print("This will continue from where the last run stopped")
    print("-" * 70)
    print()
    
    dois = collector.collect_with_year_splitting(
        start_year=start_year,
        end_year=end_year,
        results_per_year=5000,
        delay=delay,
        target_total=max_results
    )
    
    # Save final results
    print()
    print("=" * 70)
    print("Saving final results...")
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    collector.save_results(f"dois_thermoelectric_final_{timestamp}")
    
    # Generate report
    report = collector.generate_report()
    print("\n" + report)
    
    print(f"\n✓ Collection complete!")
    print(f"Total unique DOIs: {len(dois)}")
    print(f"New DOIs collected: {len(dois) - loaded_count}")


if __name__ == "__main__":
    resume_from_checkpoint()
