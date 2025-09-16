#!/usr/bin/env python3
"""
SKU Issues Fixer for Zoho Inventory CSV
Fixes missing SKUs and resolves duplicate SKU conflicts
"""

import pandas as pd
import re
from datetime import datetime
import hashlib

def generate_sku_from_title(title, existing_skus=None):
    """Generate a unique SKU from product title"""
    if pd.isna(title) or title == '':
        return f"HZ-UNKNOWN-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Clean title and create base SKU
    clean_title = re.sub(r'[^a-zA-Z0-9\s]', '', str(title))
    words = clean_title.upper().split()
    
    # Create SKU from first letters of words (max 8 chars)
    if len(words) >= 2:
        sku_base = ''.join([word[:2] for word in words[:4]])[:8]
    else:
        sku_base = words[0][:8] if words else 'PRODUCT'
    
    # Add HeyZack prefix
    base_sku = f"HZ-{sku_base}"
    
    # Ensure uniqueness
    if existing_skus is None:
        return base_sku
    
    counter = 1
    final_sku = base_sku
    while final_sku in existing_skus:
        final_sku = f"{base_sku}-{counter:02d}"
        counter += 1
    
    return final_sku

def fix_sku_issues(csv_file, output_file):
    """Fix missing and duplicate SKU issues"""
    
    print("=== SKU ISSUES FIXER ===")
    print(f"Input: {csv_file}")
    print(f"Output: {output_file}")
    print("=" * 50)
    
    # Load CSV
    try:
        df = pd.read_csv(csv_file)
        print(f"✅ Loaded {len(df)} products")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    original_df = df.copy()
    
    # === ANALYZE CURRENT SKU SITUATION ===
    print("\n1. ANALYZING CURRENT SKU SITUATION")
    print("-" * 40)
    
    if 'SKU' not in df.columns:
        print("❌ No SKU column found")
        return
    
    # Count issues
    empty_skus = (df['SKU'].isna()) | (df['SKU'] == '')
    empty_count = empty_skus.sum()
    
    non_empty_skus = df[~empty_skus]['SKU']
    duplicate_skus = non_empty_skus[non_empty_skus.duplicated(keep=False)]
    duplicate_count = len(duplicate_skus.unique())
    
    print(f"📊 Total products: {len(df)}")
    print(f"❌ Missing SKUs: {empty_count}")
    print(f"❌ Duplicate SKUs: {duplicate_count} unique values with duplicates")
    print(f"✅ Valid unique SKUs: {len(non_empty_skus.unique()) - duplicate_count}")
    
    if empty_count == 0 and duplicate_count == 0:
        print("✅ No SKU issues found!")
        return
    
    # === FIX MISSING SKUs ===
    print("\n2. FIXING MISSING SKUs")
    print("-" * 40)
    
    if empty_count > 0:
        print(f"Generating SKUs for {empty_count} products...")
        
        # Get existing SKUs to avoid conflicts
        existing_skus = set(df[~empty_skus]['SKU'].tolist())
        
        # Generate new SKUs
        new_skus = []
        for idx, row in df[empty_skus].iterrows():
            new_sku = generate_sku_from_title(row['Item Name'], existing_skus)
            new_skus.append(new_sku)
            existing_skus.add(new_sku)
            print(f"   • {row['Item Name'][:30]}... → {new_sku}")
        
        # Update DataFrame
        df.loc[empty_skus, 'SKU'] = new_skus
        print(f"✅ Generated {len(new_skus)} new SKUs")
    
    # === FIX DUPLICATE SKUs ===
    print("\n3. FIXING DUPLICATE SKUs")
    print("-" * 40)
    
    # Re-check for duplicates after fixing missing SKUs
    sku_counts = df['SKU'].value_counts()
    duplicated_skus = sku_counts[sku_counts > 1]
    
    if len(duplicated_skus) > 0:
        print(f"Resolving {len(duplicated_skus)} duplicate SKU groups...")
        
        for sku, count in duplicated_skus.items():
            print(f"\n   Duplicate SKU: {sku} ({count} products)")
            
            # Get all rows with this SKU
            duplicate_rows = df[df['SKU'] == sku]
            
            # Keep the first occurrence, modify others
            for i, (idx, row) in enumerate(duplicate_rows.iterrows()):
                if i == 0:
                    print(f"     • Keeping: {row['Item Name'][:40]}... → {sku}")
                else:
                    # Generate new unique SKU
                    base_sku = sku.replace('-01', '').replace('-02', '').replace('-03', '')
                    counter = i + 1
                    new_sku = f"{base_sku}-{counter:02d}"
                    
                    # Ensure uniqueness
                    while new_sku in df['SKU'].values:
                        counter += 1
                        new_sku = f"{base_sku}-{counter:02d}"
                    
                    df.at[idx, 'SKU'] = new_sku
                    print(f"     • Changed: {row['Item Name'][:40]}... → {new_sku}")
        
        print(f"✅ Resolved all duplicate SKUs")
    else:
        print("✅ No duplicate SKUs found")
    
    # === VALIDATION ===
    print("\n4. VALIDATION")
    print("-" * 40)
    
    # Final checks
    final_empty = (df['SKU'].isna()) | (df['SKU'] == '')
    final_empty_count = final_empty.sum()
    
    final_duplicates = df['SKU'].duplicated().sum()
    unique_skus = df['SKU'].nunique()
    
    print(f"📊 Final SKU statistics:")
    print(f"   • Total products: {len(df)}")
    print(f"   • Unique SKUs: {unique_skus}")
    print(f"   • Missing SKUs: {final_empty_count}")
    print(f"   • Duplicate SKUs: {final_duplicates}")
    
    if final_empty_count == 0 and final_duplicates == 0:
        print("✅ All SKU issues resolved!")
        status = "EXCELLENT"
    else:
        print("❌ Some issues remain")
        status = "NEEDS REVIEW"
    
    # === SAVE RESULTS ===
    print("\n5. SAVING RESULTS")
    print("-" * 40)
    
    try:
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"✅ Saved to: {output_file}")
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return
    
    # === SUMMARY REPORT ===
    print("\n" + "=" * 50)
    print("SKU FIXING SUMMARY")
    print("=" * 50)
    
    changes_made = {
        'missing_skus_fixed': empty_count,
        'duplicate_skus_resolved': len(duplicated_skus) if len(duplicated_skus) > 0 else 0,
        'total_changes': 0
    }
    
    changes_made['total_changes'] = changes_made['missing_skus_fixed'] + changes_made['duplicate_skus_resolved']
    
    print(f"📊 Changes made:")
    print(f"   • Missing SKUs fixed: {changes_made['missing_skus_fixed']}")
    print(f"   • Duplicate SKUs resolved: {changes_made['duplicate_skus_resolved']}")
    print(f"   • Total changes: {changes_made['total_changes']}")
    
    print(f"\n🎯 Status: {status}")
    print(f"📁 Output file: {output_file}")
    
    if status == "EXCELLENT":
        print("\n✅ Ready for Zoho Inventory import!")
        print("📋 Next steps:")
        print("   1. Run validation script again to confirm")
        print("   2. Test import with a few products")
        print("   3. Import full dataset")
    
    print("=" * 50)
    
    return df

def main():
    input_file = 'heyzack_products_zoho_inventory.csv'
    output_file = 'heyzack_products_zoho_inventory_FIXED.csv'
    
    # Check if input file exists
    try:
        with open(input_file, 'r') as f:
            pass
    except FileNotFoundError:
        print(f"❌ Error: Input file '{input_file}' not found")
        print("Please run the transformer script first")
        return
    
    # Fix SKU issues
    result_df = fix_sku_issues(input_file, output_file)
    
    if result_df is not None:
        print(f"\n🔄 To validate the fixes, run:")
        print(f"   python3 validate_zoho_csv.py")
        print(f"   (Update the script to use '{output_file}' as input)")

if __name__ == "__main__":
    main()