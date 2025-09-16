#!/usr/bin/env python3
"""
CSV Issue Fixer
Fixes validation issues found in the Shopify CSV
"""

import pandas as pd
import re
import hashlib
from datetime import datetime
from collections import Counter

class CSVIssueFixer:
    def __init__(self):
        self.fixes_applied = []
        
    def fix_csv_issues(self, input_file, output_file):
        """Fix all identified issues in the CSV"""
        print(f"Fixing issues in {input_file}...\n")
        
        df = pd.read_csv(input_file)
        
        # Fix duplicate handles
        df = self._fix_duplicate_handles(df)
        
        # Fix duplicate HeyZack reference IDs
        df = self._fix_duplicate_heyzack_refs(df)
        
        # Fix vendor names in descriptions
        df = self._fix_vendor_names_in_descriptions(df)
        
        # Fix invalid HeyZack reference formats
        df = self._fix_invalid_reference_formats(df)
        
        # Save fixed CSV
        df.to_csv(output_file, index=False)
        
        print(f"\nFixed CSV saved to: {output_file}")
        self._print_summary()
        
        return df
    
    def _fix_duplicate_handles(self, df):
        """Fix duplicate handles by adding unique suffixes"""
        handle_counts = Counter(df['Handle'])
        duplicates = {handle: count for handle, count in handle_counts.items() if count > 1}
        
        if not duplicates:
            return df
        
        print(f"Fixing {len(duplicates)} duplicate handle groups...")
        
        for handle in duplicates:
            # Find all rows with this handle
            duplicate_rows = df[df['Handle'] == handle].index.tolist()
            
            # Keep first occurrence, modify others
            for i, row_idx in enumerate(duplicate_rows[1:], 1):
                # Create unique suffix based on product details
                product_name = df.loc[row_idx, 'Title']
                model_number = df.loc[row_idx, 'Variant SKU']
                
                # Generate unique suffix
                unique_suffix = hashlib.md5(f"{product_name}-{model_number}-{row_idx}".encode()).hexdigest()[:4]
                new_handle = f"{handle}-{unique_suffix}"
                
                df.loc[row_idx, 'Handle'] = new_handle
                
                # Also update SEO URL slug
                if 'Metafield: seo.url_slug' in df.columns:
                    df.loc[row_idx, 'Metafield: seo.url_slug'] = f"{new_handle}-heyzack"
        
        self.fixes_applied.append(f"Fixed {sum(duplicates.values()) - len(duplicates)} duplicate handles")
        return df
    
    def _fix_duplicate_heyzack_refs(self, df):
        """Fix duplicate HeyZack reference IDs"""
        ref_col = 'Metafield: business.heyzack_ref'
        if ref_col not in df.columns:
            return df
        
        # Find duplicates
        ref_counts = Counter(df[ref_col].dropna())
        duplicates = {ref: count for ref, count in ref_counts.items() if count > 1}
        
        if not duplicates:
            return df
        
        print(f"Fixing {len(duplicates)} duplicate HeyZack reference groups...")
        
        for ref in duplicates:
            # Find all rows with this reference
            duplicate_rows = df[df[ref_col] == ref].index.tolist()
            
            # Keep first occurrence, modify others
            for i, row_idx in enumerate(duplicate_rows[1:], 1):
                # Generate new unique reference
                model_number = df.loc[row_idx, 'Variant SKU']
                product_name = df.loc[row_idx, 'Title']
                category = df.loc[row_idx, 'Type']
                
                # Create category code
                category_codes = {
                    'Video Door Bell': 'VDB',
                    'Camera': 'CAM',
                    'Baby Monitor': 'BMN',
                    'Pets accessories': 'PET'
                }
                
                cat_code = category_codes.get(category, 'GEN')
                
                # Generate unique suffix
                unique_data = f"{model_number}-{product_name}-{row_idx}"
                model_hash = hashlib.md5(unique_data.encode()).hexdigest()[:4].upper()
                
                new_ref = f"HZ-{cat_code}-XX{model_hash}"
                df.loc[row_idx, ref_col] = new_ref
        
        self.fixes_applied.append(f"Fixed {sum(duplicates.values()) - len(duplicates)} duplicate HeyZack references")
        return df
    
    def _fix_vendor_names_in_descriptions(self, df):
        """Remove vendor names from product descriptions"""
        if 'Body (HTML)' not in df.columns:
            return df
        
        vendor_patterns = ['OMNIA', 'TUYA', 'omnia', 'tuya', 'Omnia', 'Tuya']
        fixes_count = 0
        
        for idx, description in df['Body (HTML)'].items():
            if pd.isna(description):
                continue
                
            original_desc = str(description)
            cleaned_desc = original_desc
            
            # Remove vendor names
            for pattern in vendor_patterns:
                if pattern in cleaned_desc:
                    # Remove the vendor name and clean up spacing
                    cleaned_desc = re.sub(rf'\b{pattern}\b', '', cleaned_desc, flags=re.IGNORECASE)
                    cleaned_desc = re.sub(r'\s+', ' ', cleaned_desc)  # Clean multiple spaces
                    cleaned_desc = cleaned_desc.strip()
                    fixes_count += 1
            
            if cleaned_desc != original_desc:
                df.loc[idx, 'Body (HTML)'] = cleaned_desc
        
        if fixes_count > 0:
            self.fixes_applied.append(f"Removed vendor names from {fixes_count} product descriptions")
        
        return df
    
    def _fix_invalid_reference_formats(self, df):
        """Fix invalid HeyZack reference formats"""
        ref_col = 'Metafield: business.heyzack_ref'
        if ref_col not in df.columns:
            return df
        
        fixes_count = 0
        valid_pattern = r'^HZ-[A-Z]{3}-[A-Z0-9]{6}$'
        
        for idx, ref in df[ref_col].items():
            if pd.isna(ref) or ref == '':
                continue
                
            ref_str = str(ref)
            
            # Check if format is invalid
            if not re.match(valid_pattern, ref_str):
                # Extract components and reformat
                if ref_str.startswith('HZ-'):
                    parts = ref_str.split('-')
                    if len(parts) >= 3:
                        prefix = parts[0]  # HZ
                        category = parts[1]  # Category code
                        suffix = ''.join(parts[2:])  # Everything else
                        
                        # Ensure category is 3 characters
                        if len(category) < 3:
                            category = category.ljust(3, 'X')
                        elif len(category) > 3:
                            category = category[:3]
                        
                        # Ensure suffix is 6 characters
                        if len(suffix) < 6:
                            # Pad with hash of original reference
                            hash_suffix = hashlib.md5(ref_str.encode()).hexdigest()[:6-len(suffix)].upper()
                            suffix = suffix + hash_suffix
                        elif len(suffix) > 6:
                            suffix = suffix[:6]
                        
                        # Ensure suffix contains only alphanumeric characters
                        suffix = re.sub(r'[^A-Z0-9]', 'X', suffix.upper())
                        
                        new_ref = f"{prefix}-{category}-{suffix}"
                        df.loc[idx, ref_col] = new_ref
                        fixes_count += 1
                else:
                    # Generate completely new reference
                    model_number = df.loc[idx, 'Variant SKU'] if 'Variant SKU' in df.columns else 'UNKNOWN'
                    category = df.loc[idx, 'Type'] if 'Type' in df.columns else 'General'
                    
                    category_codes = {
                        'Video Door Bell': 'VDB',
                        'Camera': 'CAM',
                        'Baby Monitor': 'BMN',
                        'Pets accessories': 'PET'
                    }
                    
                    cat_code = category_codes.get(category, 'GEN')
                    model_hash = hashlib.md5(f"{model_number}-{idx}".encode()).hexdigest()[:4].upper()
                    
                    new_ref = f"HZ-{cat_code}-XX{model_hash}"
                    df.loc[idx, ref_col] = new_ref
                    fixes_count += 1
        
        if fixes_count > 0:
            self.fixes_applied.append(f"Fixed {fixes_count} invalid HeyZack reference formats")
        
        return df
    
    def _print_summary(self):
        """Print summary of fixes applied"""
        print("\n" + "="*50)
        print("FIXES APPLIED SUMMARY")
        print("="*50)
        
        if self.fixes_applied:
            for fix in self.fixes_applied:
                print(f"✓ {fix}")
        else:
            print("No fixes were needed.")
        
        print(f"\nTotal fixes applied: {len(self.fixes_applied)}")

def main():
    import sys
    
    if len(sys.argv) != 3:
        print("Usage: python3 csv_issue_fixer.py <input_csv> <output_csv>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    fixer = CSVIssueFixer()
    fixer.fix_csv_issues(input_file, output_file)

if __name__ == "__main__":
    main()