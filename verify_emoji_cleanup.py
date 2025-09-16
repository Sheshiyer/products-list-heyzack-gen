#!/usr/bin/env python3
"""
Verify Emoji and Encoded Character Cleanup
Checks that all emojis and problematic encoded characters have been removed from the CSV file.
"""

import pandas as pd
import re
import sys

def check_emoji_cleanup():
    """Verify that emojis and encoded characters have been cleaned"""
    
    print("=== EMOJI AND ENCODED CHARACTER CLEANUP VERIFICATION ===")
    
    # Load the fixed CSV
    try:
        df = pd.read_csv('smart_home_products_shopify_ready_FIXED.csv')
        print(f"Loaded CSV with {len(df)} products")
    except FileNotFoundError:
        print("ERROR: smart_home_products_shopify_ready_FIXED.csv not found")
        return 1
    
    # Define emoji patterns to check for
    emoji_patterns = [
        r'[\U0001F600-\U0001F64F]',  # emoticons
        r'[\U0001F300-\U0001F5FF]',  # symbols & pictographs
        r'[\U0001F680-\U0001F6FF]',  # transport & map symbols
        r'[\U0001F1E0-\U0001F1FF]',  # flags
        r'[\U00002702-\U000027B0]',
        r'[\U000024C2-\U0001F251]'
    ]
    
    # Specific characters to check for
    problematic_chars = ['🔹', '🏆', '✅', '📱', '🔒', '💡', '🛡️', '🏠', '◆', '▪', '▫']
    
    issues_found = []
    
    # Check all text columns
    text_columns = ['Title', 'Body (HTML)', 'SEO Title', 'SEO Description', 'Tags']
    metafield_columns = [col for col in df.columns if col.startswith('Metafield:')]
    all_columns = text_columns + metafield_columns
    
    print(f"\nChecking {len(all_columns)} columns for emojis and encoded characters...")
    
    for col in all_columns:
        if col not in df.columns:
            continue
            
        print(f"\nChecking column: {col}")
        column_issues = 0
        
        for idx, value in df[col].items():
            if pd.isna(value):
                continue
                
            value_str = str(value)
            
            # Check for emoji patterns
            for pattern in emoji_patterns:
                if re.search(pattern, value_str):
                    issues_found.append(f"Row {idx+2}, {col}: Contains emoji pattern {pattern}")
                    column_issues += 1
            
            # Check for specific problematic characters
            for char in problematic_chars:
                if char in value_str:
                    issues_found.append(f"Row {idx+2}, {col}: Contains '{char}'")
                    column_issues += 1
            
            # Check for non-ASCII characters (except common ones like bullets)
            non_ascii = re.findall(r'[^\x00-\x7F]', value_str)
            if non_ascii:
                # Filter out acceptable characters like bullets
                problematic_non_ascii = [c for c in non_ascii if c not in ['•', '°', '™', '®', '©']]
                if problematic_non_ascii:
                    issues_found.append(f"Row {idx+2}, {col}: Contains non-ASCII: {set(problematic_non_ascii)}")
                    column_issues += 1
        
        if column_issues == 0:
            print(f"  ✅ Clean - No issues found")
        else:
            print(f"  ❌ Issues found: {column_issues}")
    
    # Report results
    print("\n" + "="*60)
    print("CLEANUP VERIFICATION RESULTS")
    print("="*60)
    
    if not issues_found:
        print("🎉 SUCCESS: All emojis and problematic encoded characters have been removed!")
        print("\n✅ The CSV file is clean and ready for Shopify import.")
        return 0
    else:
        print(f"❌ ISSUES FOUND: {len(issues_found)} problems detected")
        print("\nDetailed issues:")
        for issue in issues_found[:10]:  # Show first 10 issues
            print(f"  - {issue}")
        
        if len(issues_found) > 10:
            print(f"  ... and {len(issues_found) - 10} more issues")
        
        return 1

if __name__ == "__main__":
    sys.exit(check_emoji_cleanup())