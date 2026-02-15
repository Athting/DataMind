"""
Setup verification script
Run this to check if everything is configured correctly
"""

import sys


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (Need 3.7+)")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("\nChecking dependencies...")
    
    required = [
        'requests',
        'beautifulsoup4',
        'lxml',
        'pandas',
        'numpy'
    ]
    
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (missing)")
            missing.append(package)
    
    if missing:
        print(f"\nInstall missing packages with:")
        print(f"  pip install -r requirements.txt")
        return False
    
    return True


def check_config():
    """Check if config is properly set up"""
    print("\nChecking configuration...")
    
    try:
        import config
        
        if not hasattr(config, 'ELSEVIER_API_KEY'):
            print("  ✗ ELSEVIER_API_KEY not found in config.py")
            return False
        
        if config.ELSEVIER_API_KEY == "YOUR_API_KEY_HERE":
            print("  ⚠ API key not configured")
            print("    Edit config.py and add your Elsevier API key")
            print("    Get one at: https://dev.elsevier.com/")
            return False
        
        print(f"  ✓ API key configured (length: {len(config.ELSEVIER_API_KEY)})")
        
        if hasattr(config, 'INSTITUTIONAL_TOKEN') and config.INSTITUTIONAL_TOKEN:
            print(f"  ✓ Institutional token configured")
        else:
            print(f"  ℹ No institutional token (optional)")
        
        return True
        
    except ImportError:
        print("  ✗ config.py not found")
        print("    Copy config_template.py to config.py and edit it")
        return False
    except Exception as e:
        print(f"  ✗ Error loading config: {e}")
        return False


def check_file_structure():
    """Check if all required files exist"""
    print("\nChecking file structure...")
    
    from pathlib import Path
    
    required_files = [
        'doi_collector.py',
        'utils.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_exist = True
    
    for filename in required_files:
        filepath = Path(filename)
        if filepath.exists():
            print(f"  ✓ {filename}")
        else:
            print(f"  ✗ {filename} (missing)")
            all_exist = False
    
    return all_exist


def test_api_connection():
    """Test API connection"""
    print("\nTesting API connection...")
    
    try:
        import config
        
        if config.ELSEVIER_API_KEY == "YOUR_API_KEY_HERE":
            print("  ⊘ Skipped (API key not configured)")
            return True
        
        import requests
        
        # Test Scopus API with a simple query
        url = "https://api.elsevier.com/content/search/scopus"
        headers = {
            "X-ELS-APIKey": config.ELSEVIER_API_KEY,
            "Accept": "application/json"
        }
        params = {
            "query": "TITLE(thermoelectric)",
            "count": 1
        }
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            total = data.get('search-results', {}).get('opensearch:totalResults', 0)
            print(f"  ✓ API connection successful")
            print(f"    Sample query returned {total} total results")
            return True
        elif response.status_code == 401:
            print(f"  ✗ Authentication failed (check API key)")
            return False
        else:
            print(f"  ✗ API error: {response.status_code}")
            return False
        
    except Exception as e:
        print(f"  ✗ Connection error: {e}")
        return False


def main():
    """Run all checks"""
    print("=" * 60)
    print("DOI Collector - Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Configuration", check_config),
        ("File Structure", check_file_structure),
        ("API Connection", test_api_connection)
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n  ✗ Unexpected error: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:10} - {name}")
    
    all_passed = all(result for _, result in results)
    
    print("=" * 60)
    if all_passed:
        print("✓ All checks passed! Ready to collect DOIs.")
        print("\nRun: python doi_collector.py")
    else:
        print("⚠ Some checks failed. Please fix the issues above.")
    print("=" * 60)


if __name__ == "__main__":
    main()
