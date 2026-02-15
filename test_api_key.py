"""
Simple API key tester for Elsevier Scopus API
"""

import requests
import config

def test_api_key():
    """Test if the API key works"""
    print("=" * 60)
    print("Elsevier API Key Test")
    print("=" * 60)
    
    api_key = config.ELSEVIER_API_KEY
    print(f"\nAPI Key: {api_key[:8]}...{api_key[-4:]} (length: {len(api_key)})")
    
    # Test with a simple Scopus query
    url = "https://api.elsevier.com/content/search/scopus"
    headers = {
        "X-ELS-APIKey": api_key,
        "Accept": "application/json"
    }
    params = {
        "query": "TITLE(thermoelectric)",
        "count": 5
    }
    
    print(f"\nTesting Scopus API...")
    print(f"URL: {url}")
    print(f"Query: {params['query']}")
    
    try:
        # Create session and disable proxy
        session = requests.Session()
        session.trust_env = False  # Ignore system proxy
        
        response = session.get(url, headers=headers, params=params, timeout=30)
        
        print(f"\nResponse Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            total_results = data.get('search-results', {}).get('opensearch:totalResults', 0)
            entries = data.get('search-results', {}).get('entry', [])
            
            print(f"✓ API Key is VALID!")
            print(f"\nTotal results available: {total_results}")
            print(f"Returned entries: {len(entries)}")
            
            if entries:
                print(f"\nFirst result:")
                first = entries[0]
                print(f"  Title: {first.get('dc:title', 'N/A')}")
                print(f"  DOI: {first.get('prism:doi', 'N/A')}")
                print(f"  Year: {first.get('prism:coverDate', 'N/A')[:4]}")
            
            return True
            
        elif response.status_code == 401:
            print(f"✗ API Key is INVALID or NOT ACTIVATED")
            print(f"\nError: {response.text}")
            print(f"\nPlease:")
            print(f"  1. Check your API key at https://dev.elsevier.com/")
            print(f"  2. Make sure the key is activated")
            print(f"  3. Wait a few hours if you just created it")
            return False
            
        elif response.status_code == 429:
            print(f"✗ Rate limit exceeded")
            print(f"You've used up your API quota")
            return False
            
        else:
            print(f"✗ Unexpected status code")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"\n✗ Request timed out")
        print(f"Network issue - try again")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print(f"\n✗ Connection error: {e}")
        return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False

if __name__ == "__main__":
    test_api_key()
