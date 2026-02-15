"""
Test Article Retrieval
Tests downloading a few articles to verify Stage 2 setup
"""

from article_retriever import ElsevierArticleRetriever
import config
import os
from pathlib import Path
import json


def test_article_retrieval():
    """Test article retrieval with a few sample DOIs"""
    print("=" * 70)
    print("Testing Article Retrieval (Stage 2)")
    print("=" * 70)
    print()
    
    # Configure proxy bypass
    bypass_proxy = False
    if hasattr(config, 'BYPASS_PROXY') and config.BYPASS_PROXY:
        bypass_proxy = True
        os.environ['NO_PROXY'] = '*'
        print("[INFO] Proxy bypass enabled")
    
    # Initialize retriever
    print("[INFO] Initializing article retriever...")
    retriever = ElsevierArticleRetriever(
        api_key=config.ELSEVIER_API_KEY,
        inst_token=config.INSTITUTIONAL_TOKEN,
        proxies=None,
        bypass_proxy=bypass_proxy
    )
    
    # Sample DOIs for testing (use first few from your collection)
    test_dois = []
    
    # Try to load DOIs from checkpoint
    dois_file = Path("collected_dois/checkpoint_continuous.json")
    if not dois_file.exists():
        # Try latest checkpoint
        dois_dir = Path("collected_dois")
        checkpoints = sorted(dois_dir.glob("*.json"))
        if checkpoints:
            dois_file = checkpoints[-1]
    
    if dois_file.exists():
        print(f"[INFO] Loading DOIs from: {dois_file.name}")
        with open(dois_file, 'r') as f:
            all_dois = json.load(f)
            if isinstance(all_dois, dict):
                all_dois = all_dois.get("dois", [])
            # Take first 5 for testing
            test_dois = all_dois[:5]
    else:
        # Fallback to hardcoded test DOIs
        print("[WARNING] No DOI file found, using sample DOIs")
        test_dois = [
            "10.1016/j.energy.2020.118049",
            "10.1063/1.5144998",
            "10.1021/acs.nanolett.0c00943"
        ]
    
    print(f"[INFO] Testing with {len(test_dois)} DOIs")
    print()
    
    # Test retrieval
    print("Starting test download...")
    print("-" * 70)
    
    retriever.download_articles(
        dois=test_dois,
        delay=2.0,
        checkpoint_interval=2,
        max_articles=5
    )
    
    print()
    print("=" * 70)
    print("Test Complete!")
    print("=" * 70)
    
    # Check results
    xml_dir = Path("downloaded_articles/xml")
    if xml_dir.exists():
        xml_files = list(xml_dir.glob("*.xml"))
        print(f"\n[SUCCESS] Downloaded {len(xml_files)} XML files")
        print(f"Location: {xml_dir.absolute()}")
        
        if xml_files:
            print(f"\nSample file: {xml_files[0].name}")
            print(f"Size: {xml_files[0].stat().st_size / 1024:.2f} KB")
    else:
        print("\n[INFO] No XML files downloaded yet")
    
    # Check for errors
    if retriever.failed_dois:
        print(f"\n[INFO] Failed DOIs: {len(retriever.failed_dois)}")
        for failed in retriever.failed_dois[:3]:
            print(f"  - {failed['doi']}: {failed['reason']}")
    
    print("\n[NEXT] If successful, run: python article_retriever.py")
    print("       to download all articles")


if __name__ == "__main__":
    test_article_retrieval()
