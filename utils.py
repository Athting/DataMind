"""
Utility functions for DOI collection and processing
"""

import re
import json
import csv
from typing import List, Set, Dict
from pathlib import Path
import requests
from datetime import datetime


class DOIValidator:
    """Validate and normalize DOI strings."""
    
    # DOI regex pattern (basic)
    DOI_PATTERN = re.compile(
        r'10\.\d{4,9}/[-._;()/:A-Z0-9]+',
        re.IGNORECASE
    )
    
    @classmethod
    def is_valid(cls, doi: str) -> bool:
        """
        Check if a DOI string is valid.
        
        Args:
            doi: DOI string to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not doi:
            return False
        
        doi = doi.strip()
        return bool(cls.DOI_PATTERN.match(doi))
    
    @classmethod
    def normalize(cls, doi: str) -> str:
        """
        Normalize a DOI string.
        
        Args:
            doi: DOI string to normalize
            
        Returns:
            Normalized DOI
        """
        doi = doi.strip()
        
        # Remove common prefixes
        prefixes = [
            'doi:',
            'DOI:',
            'https://doi.org/',
            'http://doi.org/',
            'https://dx.doi.org/',
            'http://dx.doi.org/'
        ]
        
        for prefix in prefixes:
            if doi.startswith(prefix):
                doi = doi[len(prefix):]
        
        return doi.strip()
    
    @classmethod
    def extract_from_text(cls, text: str) -> List[str]:
        """
        Extract all DOIs from a text string.
        
        Args:
            text: Text to search for DOIs
            
        Returns:
            List of found DOIs
        """
        matches = cls.DOI_PATTERN.findall(text)
        return [cls.normalize(doi) for doi in matches]


class DOIManager:
    """Manage collections of DOIs."""
    
    def __init__(self):
        """Initialize DOI manager."""
        self.dois: Set[str] = set()
    
    def add(self, doi: str) -> bool:
        """
        Add a DOI to the collection.
        
        Args:
            doi: DOI to add
            
        Returns:
            True if added, False if already exists or invalid
        """
        doi = DOIValidator.normalize(doi)
        
        if not DOIValidator.is_valid(doi):
            return False
        
        if doi in self.dois:
            return False
        
        self.dois.add(doi)
        return True
    
    def add_bulk(self, dois: List[str]) -> int:
        """
        Add multiple DOIs.
        
        Args:
            dois: List of DOIs to add
            
        Returns:
            Number of DOIs successfully added
        """
        count = 0
        for doi in dois:
            if self.add(doi):
                count += 1
        return count
    
    def remove(self, doi: str) -> bool:
        """
        Remove a DOI from the collection.
        
        Args:
            doi: DOI to remove
            
        Returns:
            True if removed, False if not found
        """
        doi = DOIValidator.normalize(doi)
        
        if doi in self.dois:
            self.dois.remove(doi)
            return True
        
        return False
    
    def contains(self, doi: str) -> bool:
        """
        Check if a DOI exists in the collection.
        
        Args:
            doi: DOI to check
            
        Returns:
            True if exists, False otherwise
        """
        doi = DOIValidator.normalize(doi)
        return doi in self.dois
    
    def get_all(self) -> List[str]:
        """
        Get all DOIs as a sorted list.
        
        Returns:
            Sorted list of DOIs
        """
        return sorted(list(self.dois))
    
    def count(self) -> int:
        """
        Get the number of DOIs in the collection.
        
        Returns:
            Number of DOIs
        """
        return len(self.dois)
    
    def load_from_file(self, filepath: str) -> int:
        """
        Load DOIs from a file.
        
        Supports JSON, CSV, and TXT formats.
        
        Args:
            filepath: Path to file
            
        Returns:
            Number of DOIs loaded
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        initial_count = self.count()
        
        # JSON format
        if filepath.suffix == '.json':
            with open(filepath, 'r') as f:
                data = json.load(f)
                
                # Handle different JSON structures
                if isinstance(data, list):
                    self.add_bulk(data)
                elif isinstance(data, dict):
                    if 'dois' in data:
                        self.add_bulk(data['dois'])
                    else:
                        # Try to extract DOIs from values
                        for value in data.values():
                            if isinstance(value, list):
                                self.add_bulk(value)
        
        # CSV format
        elif filepath.suffix == '.csv':
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader, None)  # Skip header
                for row in reader:
                    if row:
                        self.add(row[0])
        
        # TXT format
        elif filepath.suffix == '.txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and DOIValidator.is_valid(line):
                        self.add(line)
        
        return self.count() - initial_count
    
    def save_to_file(self, filepath: str, format: str = 'auto'):
        """
        Save DOIs to a file.
        
        Args:
            filepath: Output file path
            format: Output format ('json', 'csv', 'txt', or 'auto')
        """
        filepath = Path(filepath)
        
        # Auto-detect format from extension
        if format == 'auto':
            format = filepath.suffix[1:]  # Remove the dot
        
        # Create directory if needed
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        dois = self.get_all()
        
        if format == 'json':
            with open(filepath, 'w') as f:
                json.dump({
                    'total': len(dois),
                    'export_date': datetime.now().isoformat(),
                    'dois': dois
                }, f, indent=2)
        
        elif format == 'csv':
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['DOI', 'URL'])
                for doi in dois:
                    writer.writerow([doi, f'https://doi.org/{doi}'])
        
        elif format == 'txt':
            with open(filepath, 'w', encoding='utf-8') as f:
                for doi in dois:
                    f.write(f'{doi}\n')
        
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def merge(self, other: 'DOIManager') -> int:
        """
        Merge another DOI collection into this one.
        
        Args:
            other: Another DOIManager instance
            
        Returns:
            Number of new DOIs added
        """
        initial_count = self.count()
        self.dois.update(other.dois)
        return self.count() - initial_count
    
    def difference(self, other: 'DOIManager') -> Set[str]:
        """
        Get DOIs that are in this collection but not in another.
        
        Args:
            other: Another DOIManager instance
            
        Returns:
            Set of DOIs unique to this collection
        """
        return self.dois - other.dois
    
    def intersection(self, other: 'DOIManager') -> Set[str]:
        """
        Get DOIs that are in both collections.
        
        Args:
            other: Another DOIManager instance
            
        Returns:
            Set of common DOIs
        """
        return self.dois & other.dois


class DOIResolver:
    """Resolve DOIs to get metadata."""
    
    @staticmethod
    def get_url(doi: str) -> str:
        """
        Get the URL for a DOI.
        
        Args:
            doi: DOI string
            
        Returns:
            Full URL for the DOI
        """
        doi = DOIValidator.normalize(doi)
        return f"https://doi.org/{doi}"
    
    @staticmethod
    def get_metadata(doi: str, timeout: int = 10) -> Dict:
        """
        Get metadata for a DOI from doi.org content negotiation.
        
        Args:
            doi: DOI string
            timeout: Request timeout in seconds
            
        Returns:
            Dictionary containing metadata
        """
        doi = DOIValidator.normalize(doi)
        url = f"https://doi.org/{doi}"
        
        headers = {
            'Accept': 'application/vnd.citationstyles.csl+json'
        }
        
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {
                'doi': doi,
                'error': str(e)
            }
    
    @staticmethod
    def check_accessible(doi: str, timeout: int = 10) -> bool:
        """
        Check if a DOI is accessible.
        
        Args:
            doi: DOI string
            timeout: Request timeout in seconds
            
        Returns:
            True if accessible, False otherwise
        """
        doi = DOIValidator.normalize(doi)
        url = f"https://doi.org/{doi}"
        
        try:
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            return response.status_code == 200
        except:
            return False


def merge_doi_files(input_files: List[str], output_file: str) -> int:
    """
    Merge multiple DOI files into one, removing duplicates.
    
    Args:
        input_files: List of input file paths
        output_file: Output file path
        
    Returns:
        Total number of unique DOIs
    """
    manager = DOIManager()
    
    for filepath in input_files:
        count = manager.load_from_file(filepath)
        print(f"Loaded {count} DOIs from {filepath}")
    
    manager.save_to_file(output_file)
    total = manager.count()
    print(f"\nTotal unique DOIs: {total}")
    print(f"Saved to: {output_file}")
    
    return total


def filter_dois_by_pattern(input_file: str, output_file: str, pattern: str) -> int:
    """
    Filter DOIs by a regex pattern.
    
    Args:
        input_file: Input file path
        output_file: Output file path
        pattern: Regex pattern to match
        
    Returns:
        Number of matching DOIs
    """
    manager = DOIManager()
    manager.load_from_file(input_file)
    
    regex = re.compile(pattern)
    filtered_dois = [doi for doi in manager.get_all() if regex.search(doi)]
    
    filtered_manager = DOIManager()
    filtered_manager.add_bulk(filtered_dois)
    filtered_manager.save_to_file(output_file)
    
    count = filtered_manager.count()
    print(f"Filtered {count} DOIs matching pattern: {pattern}")
    print(f"Saved to: {output_file}")
    
    return count


def validate_doi_file(filepath: str) -> Dict[str, int]:
    """
    Validate all DOIs in a file.
    
    Args:
        filepath: File path to validate
        
    Returns:
        Dictionary with validation statistics
    """
    manager = DOIManager()
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    stats = {
        'total': len(lines),
        'valid': 0,
        'invalid': 0,
        'duplicates': 0
    }
    
    seen = set()
    
    for line in lines:
        doi = line.strip()
        
        if DOIValidator.is_valid(doi):
            stats['valid'] += 1
            
            normalized = DOIValidator.normalize(doi)
            if normalized in seen:
                stats['duplicates'] += 1
            else:
                seen.add(normalized)
        else:
            stats['invalid'] += 1
    
    print(f"Validation Results for {filepath}")
    print(f"  Total lines: {stats['total']}")
    print(f"  Valid DOIs: {stats['valid']}")
    print(f"  Invalid DOIs: {stats['invalid']}")
    print(f"  Duplicates: {stats['duplicates']}")
    print(f"  Unique DOIs: {len(seen)}")
    
    return stats
