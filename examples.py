"""
Example script demonstrating how to use the DOI collector and utilities
"""

from doi_collector import ElsevierDOICollector
from utils import DOIManager, DOIValidator, DOIResolver, validate_doi_file
import config


def example_basic_collection():
    """Example 1: Basic DOI collection"""
    print("=" * 60)
    print("Example 1: Basic DOI Collection")
    print("=" * 60)
    
    # Initialize collector
    collector = ElsevierDOICollector(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN
    )
    
    # Collect first 100 DOIs for testing
    print("\nCollecting first 100 DOIs (test run)...")
    dois = collector.collect_all_dois(max_results=100, delay=1.0)
    
    print(f"\nCollected {len(dois)} unique DOIs")
    print("\nFirst 5 DOIs:")
    for doi in list(dois)[:5]:
        print(f"  - {doi}")
    
    # Save results
    collector.save_results("example_test_collection")
    print("\nResults saved to collected_dois/example_test_collection.*")


def example_doi_validation():
    """Example 2: Validating DOIs"""
    print("\n" + "=" * 60)
    print("Example 2: DOI Validation")
    print("=" * 60)
    
    test_dois = [
        "10.1016/j.actamat.2020.116465",
        "10.1021/acs.chemmater.9b04393",
        "invalid-doi",
        "doi:10.1038/s41563-019-0546-7",
        "https://doi.org/10.1126/science.aak9997"
    ]
    
    print("\nValidating test DOIs:")
    for doi in test_dois:
        is_valid = DOIValidator.is_valid(doi)
        normalized = DOIValidator.normalize(doi)
        print(f"\n  Original: {doi}")
        print(f"  Valid: {is_valid}")
        if is_valid:
            print(f"  Normalized: {normalized}")


def example_doi_manager():
    """Example 3: Using DOI Manager"""
    print("\n" + "=" * 60)
    print("Example 3: DOI Manager")
    print("=" * 60)
    
    # Create manager
    manager = DOIManager()
    
    # Add DOIs
    dois = [
        "10.1016/j.actamat.2020.116465",
        "10.1021/acs.chemmater.9b04393",
        "10.1038/s41563-019-0546-7",
        "10.1016/j.actamat.2020.116465",  # Duplicate
    ]
    
    print("\nAdding DOIs to manager:")
    for doi in dois:
        added = manager.add(doi)
        print(f"  {doi}: {'Added' if added else 'Skipped (duplicate or invalid)'}")
    
    print(f"\nTotal unique DOIs: {manager.count()}")
    
    # Save to file
    manager.save_to_file("example_dois.json", format="json")
    print("\nSaved to example_dois.json")


def example_metadata_retrieval():
    """Example 4: Retrieving DOI metadata"""
    print("\n" + "=" * 60)
    print("Example 4: Metadata Retrieval")
    print("=" * 60)
    
    # Example DOI
    doi = "10.1126/science.aak9997"
    
    print(f"\nRetrieving metadata for: {doi}")
    metadata = DOIResolver.get_metadata(doi)
    
    if 'error' not in metadata:
        print("\nMetadata retrieved successfully:")
        print(f"  Title: {metadata.get('title', 'N/A')}")
        print(f"  Authors: {len(metadata.get('author', []))} authors")
        print(f"  Published: {metadata.get('published', 'N/A')}")
        print(f"  Journal: {metadata.get('container-title', 'N/A')}")
    else:
        print(f"  Error: {metadata['error']}")
    
    # Check accessibility
    print(f"\nChecking DOI accessibility...")
    accessible = DOIResolver.check_accessible(doi)
    print(f"  Accessible: {accessible}")


def example_custom_keywords():
    """Example 5: Using custom keywords"""
    print("\n" + "=" * 60)
    print("Example 5: Custom Keywords")
    print("=" * 60)
    
    # Create collector with custom keywords
    collector = ElsevierDOICollector(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN
    )
    
    # Override keywords
    collector.KEYWORDS = [
        "Skutterudite thermoelectric",
        "Half-Heusler thermoelectric",
        "Bismuth telluride"
    ]
    
    print("\nUsing custom keywords:")
    for keyword in collector.KEYWORDS:
        print(f"  - {keyword}")
    
    print("\nNote: To run collection with these keywords,")
    print("uncomment the following line:")
    print("# dois = collector.collect_all_dois(max_results=50, delay=1.0)")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("DOI Collector - Example Scripts")
    print("=" * 60)
    print()
    
    # Check if API key is configured
    if config.ELSEVIER_API_KEY == "YOUR_API_KEY_HERE":
        print("⚠️  WARNING: API key not configured!")
        print("Please edit config.py and add your Elsevier API key.")
        print("\nRunning examples that don't require API access...\n")
        
        # Run examples that don't need API
        example_doi_validation()
        example_doi_manager()
        
        print("\n" + "=" * 60)
        print("To run API examples, configure your API key in config.py")
        print("=" * 60)
    else:
        # Run all examples
        print("Running all examples...\n")
        
        # Comment out API examples for now to avoid actual API calls
        # Uncomment these to run with real API:
        # example_basic_collection()
        # example_metadata_retrieval()
        
        example_doi_validation()
        example_doi_manager()
        example_custom_keywords()
        
        print("\n" + "=" * 60)
        print("Examples completed!")
        print("=" * 60)


if __name__ == "__main__":
    main()
