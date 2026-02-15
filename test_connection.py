"""
Network connectivity diagnostic tool for Elsevier API
"""

import socket
import requests
import sys
from urllib.parse import urlparse

def test_dns(hostname):
    """Test DNS resolution"""
    print(f"\n1. Testing DNS resolution for {hostname}...")
    try:
        ip = socket.gethostbyname(hostname)
        print(f"   ✓ DNS resolved: {hostname} -> {ip}")
        return True, ip
    except socket.gaierror as e:
        print(f"   ✗ DNS failed: {e}")
        return False, None

def test_tcp_connection(hostname, port=443):
    """Test TCP connection"""
    print(f"\n2. Testing TCP connection to {hostname}:{port}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        result = sock.connect_ex((hostname, port))
        sock.close()
        
        if result == 0:
            print(f"   ✓ TCP connection successful on port {port}")
            return True
        else:
            print(f"   ✗ TCP connection failed (error code: {result})")
            return False
    except Exception as e:
        print(f"   ✗ TCP connection error: {e}")
        return False

def test_http_request(url):
    """Test HTTP request"""
    print(f"\n3. Testing HTTP request to {url}...")
    try:
        # Try without proxy
        session = requests.Session()
        session.trust_env = False  # Ignore system proxy
        
        response = session.get(url, timeout=10)
        print(f"   ✓ HTTP request successful")
        print(f"   Status code: {response.status_code}")
        return True
    except requests.exceptions.Timeout:
        print(f"   ✗ HTTP request timed out")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"   ✗ Connection error: {e}")
        return False
    except Exception as e:
        print(f"   ✗ Unexpected error: {e}")
        return False

def test_with_proxy():
    """Test if system proxy is interfering"""
    print(f"\n4. Checking proxy configuration...")
    try:
        import os
        http_proxy = os.environ.get('HTTP_PROXY') or os.environ.get('http_proxy')
        https_proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
        
        if http_proxy or https_proxy:
            print(f"   ⚠ Proxy detected:")
            if http_proxy:
                print(f"     HTTP_PROXY: {http_proxy}")
            if https_proxy:
                print(f"     HTTPS_PROXY: {https_proxy}")
            return True
        else:
            print(f"   ℹ No proxy environment variables set")
            return False
    except Exception as e:
        print(f"   ✗ Error checking proxy: {e}")
        return False

def test_alternative_endpoint():
    """Test alternative public endpoint"""
    print(f"\n5. Testing general internet connectivity...")
    test_urls = [
        "https://www.google.com",
        "https://www.cloudflare.com",
        "https://1.1.1.1"
    ]
    
    for url in test_urls:
        try:
            session = requests.Session()
            session.trust_env = False
            response = session.get(url, timeout=5)
            print(f"   ✓ Can reach {url} (Status: {response.status_code})")
            return True
        except:
            print(f"   ✗ Cannot reach {url}")
    
    print(f"   ✗ No internet connectivity detected")
    return False

def main():
    print("=" * 60)
    print("Elsevier API Network Diagnostic Tool")
    print("=" * 60)
    
    # Test Elsevier API endpoints
    endpoints = [
        "api.elsevier.com",
        "www.scopus.com",
        "www.sciencedirect.com"
    ]
    
    results = {}
    
    for endpoint in endpoints:
        print(f"\n{'=' * 60}")
        print(f"Testing: {endpoint}")
        print(f"{'=' * 60}")
        
        dns_ok, ip = test_dns(endpoint)
        tcp_ok = test_tcp_connection(endpoint, 443) if dns_ok else False
        http_ok = test_http_request(f"https://{endpoint}") if tcp_ok else False
        
        results[endpoint] = {
            'dns': dns_ok,
            'tcp': tcp_ok,
            'http': http_ok
        }
    
    # Additional tests
    print(f"\n{'=' * 60}")
    print("Additional Diagnostics")
    print(f"{'=' * 60}")
    
    proxy_detected = test_with_proxy()
    internet_ok = test_alternative_endpoint()
    
    # Summary
    print(f"\n{'=' * 60}")
    print("DIAGNOSTIC SUMMARY")
    print(f"{'=' * 60}")
    
    all_ok = all(r['http'] for r in results.values())
    
    if all_ok:
        print("\n✓ All tests passed! Elsevier API is reachable.")
        print("\nYour issue might be:")
        print("  - Invalid API key")
        print("  - API key not activated")
        print("  - Rate limiting")
    else:
        print("\n✗ Connection issues detected!")
        print("\nLikely causes:")
        
        if not internet_ok:
            print("  🔴 NO INTERNET CONNECTION")
            print("     - Check your internet connection")
            print("     - Verify you can browse websites")
        
        if proxy_detected:
            print("  🔴 PROXY INTERFERENCE")
            print("     - System proxy is blocking connections")
            print("     - Try disabling proxy or use VPN")
        
        api_blocked = results.get('api.elsevier.com', {})
        if api_blocked.get('dns') and not api_blocked.get('tcp'):
            print("  🔴 FIREWALL BLOCKING")
            print("     - Firewall is blocking api.elsevier.com")
            print("     - Contact IT department")
            print("     - Try using a VPN")
        
        print("\n📋 Recommended actions:")
        print("  1. Check if you're on a restricted network (school/work)")
        print("  2. Try using your home internet or mobile hotspot")
        print("  3. Use a VPN to bypass restrictions")
        print("  4. Contact your IT department about accessing api.elsevier.com")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
