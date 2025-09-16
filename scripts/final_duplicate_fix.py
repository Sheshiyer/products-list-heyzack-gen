#!/usr/bin/env python3
"""
Final Duplicate Fix
Fixes remaining duplicate HeyZack reference IDs
"""

import pandas as pd
import hashlib
from collections import Counter

def fix_remaining_duplicates(input_file, output_file):
    """Fix remaining duplicate HeyZack reference IDs"""
    print(f"Fixing remaining duplicates in {input_file}...\n")
    
    df = pd.read_csv(input_file)
    ref_col = 'Metafield: business.heyzack_ref'
    
    if ref_col not in df.columns:
        print("HeyZack reference column not found!")
        return
    
    # Find duplicates
    ref_counts = Counter(df[ref_col].dropna())
    duplicates = {ref: count for ref, count in ref_counts.items() if count > 1}
    
    print(f"Found {len(duplicates)} duplicate reference groups:")
    for ref, count in duplicates.items():
        print(f"  {ref}: {count} occurrences")
    
    fixes_count = 0
    
    for ref in duplicates:
        # Find all rows with this reference
        duplicate_rows = df[df[ref_col] == ref].index.tolist()
        print(f"\nFixing {ref} (found in rows: {duplicate_rows})")
        
        # Keep first occurrence, modify others
        for i, row_idx in enumerate(duplicate_rows[1:], 1):
            # Get product details for unique generation
            model_number = str(df.loc[row_idx, 'Variant SKU']) if 'Variant SKU' in df.columns else 'UNKNOWN'
            product_name = str(df.loc[row_idx, 'Title']) if 'Title' in df.columns else 'UNKNOWN'
            
            # Create unique data string
            unique_data = f"{model_number}-{product_name}-{row_idx}-{i}"
            
            # Extract category from original reference
            ref_parts = ref.split('-')
            if len(ref_parts) >= 2:
                category = ref_parts[1]
            else:
                category = 'GEN'
            
            # Generate new unique suffix
            model_hash = hashlib.md5(unique_data.encode()).hexdigest()[:4].upper()
            new_ref = f"HZ-{category}-XX{model_hash}"
            
            # Ensure this new reference doesn't already exist
            attempt = 0
            while new_ref in df[ref_col].values and attempt < 10:
                attempt += 1
                unique_data_retry = f"{unique_data}-retry{attempt}"
                model_hash = hashlib.md5(unique_data_retry.encode()).hexdigest()[:4].upper()
                new_ref = f"HZ-{category}-XX{model_hash}"
            
            df.loc[row_idx, ref_col] = new_ref
            fixes_count += 1
            print(f"  Row {row_idx}: {ref} -> {new_ref}")
    
    # Save fixed CSV
    df.to_csv(output_file, index=False)
    
    print(f"\nFixed CSV saved to: {output_file}")
    print(f"Total fixes applied: {fixes_count}")
    
    # Verify no duplicates remain
    final_ref_counts = Counter(df[ref_col].dropna())
    final_duplicates = {ref: count for ref, count in final_ref_counts.items() if count > 1}
    
    if final_duplicates:
        print(f"\n⚠️  WARNING: {len(final_duplicates)} duplicate groups still remain:")
        for ref, count in final_duplicates.items():
            print(f"  {ref}: {count} occurrences")
    else:
        print("\n✅ SUCCESS: No duplicate HeyZack references remain!")

def main():
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python3 final_duplicate_fix.py <input_csv> <output_csv>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    fix_remaining_duplicates(input_file, output_file)

if __name__ == "__main__":
    main()