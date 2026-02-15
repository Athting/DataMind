"""
Save collected DOIs to final output files
Consolidates all checkpoints and saves in multiple formats
"""

import json
import csv
from pathlib import Path
from datetime import datetime


def load_all_dois_from_checkpoints():
    """Load and merge all DOIs from checkpoint files"""
    collected_dois = set()
    
    checkpoint_dir = Path("collected_dois")
    if not checkpoint_dir.exists():
        print("No checkpoint directory found!")
        return collected_dois
    
    # Find all checkpoint files
    checkpoints = sorted(checkpoint_dir.glob("checkpoint_*.json"))
    
    if not checkpoints:
        print("No checkpoint files found!")
        return collected_dois
    
    print(f"Found {len(checkpoints)} checkpoint files")
    
    # Load DOIs from all checkpoints (in case of multiple runs)
    for checkpoint in checkpoints:
        print(f"Loading: {checkpoint.name}")
        with open(checkpoint, 'r') as f:
            dois = json.load(f)
            before = len(collected_dois)
            collected_dois.update(dois)
            after = len(collected_dois)
            print(f"  Added {after - before} new DOIs (Total: {after})")
    
    return collected_dois


def save_final_results(dois, filename_base="dois_thermoelectric_final"):
    """Save DOIs in multiple formats"""
    
    output_dir = Path("collected_dois")
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_base}_{timestamp}"
    
    # Sort DOIs
    sorted_dois = sorted(list(dois))
    
    print(f"\nSaving {len(sorted_dois)} unique DOIs...")
    
    # Save as JSON
    json_file = output_dir / f"{filename}.json"
    with open(json_file, 'w') as f:
        json.dump({
            "total_dois": len(sorted_dois),
            "collection_date": datetime.now().isoformat(),
            "keywords": [
                "Thermoelectric",
                "Seebeck Coefficient",
                "Figure of Merit",
                "ZT value",
                "Thermoelectric power",
                "Thermal conductivity thermoelectric"
            ],
            "dois": sorted_dois
        }, f, indent=2)
    print(f"✓ Saved JSON: {json_file}")
    
    # Save as CSV
    csv_file = output_dir / f"{filename}.csv"
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["DOI", "URL"])
        for doi in sorted_dois:
            writer.writerow([doi, f"https://doi.org/{doi}"])
    print(f"✓ Saved CSV: {csv_file}")
    
    # Save as plain text
    txt_file = output_dir / f"{filename}.txt"
    with open(txt_file, 'w') as f:
        f.write(f"Thermoelectric Materials DOI Collection\n")
        f.write(f"Collection Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total DOIs: {len(sorted_dois)}\n")
        f.write(f"Keywords: Thermoelectric, Seebeck Coefficient, Figure of Merit, ZT value, Thermoelectric power, Thermal conductivity thermoelectric\n")
        f.write(f"\n{'=' * 60}\n\n")
        for doi in sorted_dois:
            f.write(f"{doi}\n")
    print(f"✓ Saved TXT: {txt_file}")
    
    return json_file, csv_file, txt_file


def main():
    print("=" * 60)
    print("Final DOI Collection Save")
    print("=" * 60)
    print()
    
    # Load all DOIs from checkpoints
    print("Loading DOIs from checkpoints...")
    dois = load_all_dois_from_checkpoints()
    
    if not dois:
        print("\nNo DOIs found in checkpoints!")
        return
    
    print(f"\n{'=' * 60}")
    print(f"Total unique DOIs collected: {len(dois)}")
    print(f"{'=' * 60}")
    
    # Save to final output files
    json_file, csv_file, txt_file = save_final_results(dois)
    
    # Generate summary
    print(f"\n{'=' * 60}")
    print("COLLECTION SUMMARY")
    print(f"{'=' * 60}")
    print(f"Total Unique DOIs: {len(dois)}")
    print(f"Collection Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nOutput Files:")
    print(f"  JSON: {json_file.name}")
    print(f"  CSV:  {csv_file.name}")
    print(f"  TXT:  {txt_file.name}")
    print(f"{'=' * 60}")
    
    print(f"\n✓ Collection complete! All DOIs saved.")
    print(f"\nYou can use these files for:")
    print(f"  - JSON: Programmatic access")
    print(f"  - CSV: Import into Excel/spreadsheets")
    print(f"  - TXT: Simple list, one DOI per line")


if __name__ == "__main__":
    main()
