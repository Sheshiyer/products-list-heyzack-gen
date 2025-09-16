#!/usr/bin/env python3
"""
Shopify to Zoho Inventory CSV Transformer
Converts HeyZack Shopify product CSV to Zoho Inventory import format
"""

import pandas as pd
import re
from html import unescape
from bs4 import BeautifulSoup
import numpy as np

def clean_html_description(html_text):
    """Remove HTML tags and clean up description text"""
    if pd.isna(html_text) or html_text == '':
        return ''
    
    # Parse HTML and extract text
    soup = BeautifulSoup(html_text, 'html.parser')
    
    # Get text content
    text = soup.get_text()
    
    # Clean up whitespace and formatting
    text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
    text = text.strip()
    
    # Unescape HTML entities
    text = unescape(text)
    
    return text

def extract_dimensions_from_specs(specs_text):
    """Extract dimensions from technical specifications"""
    if pd.isna(specs_text) or specs_text == '':
        return None, None, None
    
    # Look for dimension patterns (length x width x height)
    dimension_patterns = [
        r'(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*[x×]\s*(\d+(?:\.\d+)?)\s*(?:cm|mm|inch)',
        r'L:\s*(\d+(?:\.\d+)?).*?W:\s*(\d+(?:\.\d+)?).*?H:\s*(\d+(?:\.\d+)?)',
        r'Length:\s*(\d+(?:\.\d+)?).*?Width:\s*(\d+(?:\.\d+)?).*?Height:\s*(\d+(?:\.\d+)?)',
    ]
    
    for pattern in dimension_patterns:
        match = re.search(pattern, specs_text, re.IGNORECASE)
        if match:
            return float(match.group(1)), float(match.group(2)), float(match.group(3))
    
    return None, None, None

def transform_shopify_to_zoho(input_file, output_file):
    """Transform Shopify CSV to Zoho Inventory format"""
    
    print("=== SHOPIFY TO ZOHO INVENTORY TRANSFORMER ===")
    print(f"Reading: {input_file}")
    
    # Load Shopify CSV
    try:
        df = pd.read_csv(input_file)
        print(f"Loaded {len(df)} products from Shopify CSV")
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Create new DataFrame for Zoho format
    zoho_df = pd.DataFrame()
    
    print("\nTransforming columns...")
    
    # === DIRECT MAPPINGS ===
    zoho_df['Item Name'] = df['Title']
    zoho_df['SKU'] = df['Variant SKU']
    zoho_df['Selling Price'] = df['Variant Price']
    zoho_df['Brand'] = df['Vendor']
    zoho_df['UPC'] = df['Variant Barcode']
    zoho_df['Product Type'] = df['Type']
    zoho_df['Package Weight'] = df['Variant Grams']
    
    # === TRANSFORMED MAPPINGS ===
    # Clean HTML from descriptions
    print("   • Cleaning HTML from descriptions...")
    zoho_df['Sales Description'] = df['Body (HTML)'].apply(clean_html_description)
    
    # Copy Brand to Manufacturer (assuming same for HeyZack products)
    zoho_df['Manufacturer'] = df['Vendor']
    
    # Extract dimensions from technical specifications if available
    if 'Metafield: technical.specifications' in df.columns:
        print("   • Extracting dimensions from specifications...")
        dimensions = df['Metafield: technical.specifications'].apply(extract_dimensions_from_specs)
        zoho_df['Package Length'] = [d[0] if d[0] is not None else '' for d in dimensions]
        zoho_df['Package Width'] = [d[1] if d[1] is not None else '' for d in dimensions]
        zoho_df['Package Height'] = [d[2] if d[2] is not None else '' for d in dimensions]
    else:
        zoho_df['Package Length'] = ''
        zoho_df['Package Width'] = ''
        zoho_df['Package Height'] = ''
    
    # === DEFAULT VALUES ===
    print("   • Setting default values...")
    
    # Business defaults for HeyZack
    zoho_df['Is Returnable Item'] = 'TRUE'
    zoho_df['Sales Account'] = 'Sales'
    zoho_df['Item Type'] = 'Inventory'  # Physical goods
    zoho_df['Unit'] = 'pcs'
    zoho_df['Weight unit'] = 'g'
    zoho_df['Dimension unit'] = 'cm'
    zoho_df['Warehouse Name'] = 'HeyZack Main Warehouse'
    
    # Accounting defaults
    zoho_df['Purchase Account'] = 'Cost of Goods Sold'
    zoho_df['Inventory Account'] = 'Inventory Asset'
    
    # Tax defaults (can be configured later in Zoho)
    zoho_df['Tax Name'] = 'Standard Rate'
    zoho_df['Tax Type'] = 'ItemAmount'
    zoho_df['Tax Percentage'] = '8'  # Adjust as needed
    
    # === OPTIONAL/EMPTY FIELDS ===
    optional_fields = [
        'EAN', 'ISBN', 'Part Number', 'Purchase Description', 'Purchase Price',
        'Reorder Level', 'Preferred Vendor', 'Opening Stock', 'Opening Stock Value',
        'Purchase Tax Name', 'Purchase Tax Type', 'Purchase Tax Percentage'
    ]
    
    for field in optional_fields:
        zoho_df[field] = ''
    
    # === COLUMN ORDERING ===
    # Ensure columns are in the correct order for Zoho
    zoho_column_order = [
        'Item Name', 'SKU', 'Sales Description', 'Selling Price', 'Is Returnable Item',
        'Brand', 'Manufacturer', 'UPC', 'EAN', 'ISBN', 'Part Number', 'Product Type',
        'Sales Account', 'Unit', 'Purchase Description', 'Purchase Price', 'Item Type',
        'Purchase Account', 'Inventory Account', 'Reorder Level', 'Preferred Vendor',
        'Opening Stock', 'Opening Stock Value', 'Package Weight', 'Package Length',
        'Package Width', 'Package Height', 'Weight unit', 'Dimension unit',
        'Tax Name', 'Tax Type', 'Tax Percentage', 'Purchase Tax Name',
        'Purchase Tax Type', 'Purchase Tax Percentage', 'Warehouse Name'
    ]
    
    # Reorder columns
    zoho_df = zoho_df[zoho_column_order]
    
    # === DATA VALIDATION ===
    print("\nValidating data...")
    
    # Check for missing critical data
    critical_fields = ['Item Name', 'SKU', 'Sales Description', 'Selling Price']
    for field in critical_fields:
        missing_count = zoho_df[field].isna().sum() + (zoho_df[field] == '').sum()
        if missing_count > 0:
            print(f"   ⚠️  Warning: {missing_count} products missing {field}")
    
    # Clean up data
    zoho_df = zoho_df.fillna('')  # Replace NaN with empty strings
    
    # === SAVE RESULTS ===
    print(f"\nSaving to: {output_file}")
    zoho_df.to_csv(output_file, index=False, encoding='utf-8')
    
    print(f"\n✅ SUCCESS: Transformed {len(zoho_df)} products")
    print(f"📁 Output file: {output_file}")
    
    # === SUMMARY REPORT ===
    print("\n" + "=" * 60)
    print("TRANSFORMATION SUMMARY")
    print("=" * 60)
    print(f"Products processed: {len(zoho_df)}")
    print(f"Columns created: {len(zoho_df.columns)}")
    print("\nKey transformations:")
    print("   • HTML descriptions cleaned")
    print("   • Default business values applied")
    print("   • Zoho column format applied")
    print("   • Data validation completed")
    
    # Show sample data
    print("\nSample transformed data:")
    print("-" * 40)
    sample_cols = ['Item Name', 'SKU', 'Sales Description', 'Selling Price', 'Brand']
    for col in sample_cols:
        if not zoho_df[col].empty:
            sample_value = str(zoho_df[col].iloc[0])[:50]
            print(f"{col:<20}: {sample_value}...")
    
    print("\n🎯 Ready for Zoho Inventory import!")
    print("=" * 60)
    
    return zoho_df

def main():
    input_file = 'smart_home_products_shopify_ready_FIXED.csv'
    output_file = 'heyzack_products_zoho_inventory.csv'
    
    # Check if input file exists
    try:
        with open(input_file, 'r') as f:
            pass
    except FileNotFoundError:
        print(f"❌ Error: Input file '{input_file}' not found")
        print("Please ensure the Shopify CSV file is in the current directory")
        return
    
    # Transform the data
    result_df = transform_shopify_to_zoho(input_file, output_file)
    
    if result_df is not None:
        print(f"\n📋 Next steps:")
        print(f"   1. Review the generated file: {output_file}")
        print(f"   2. Test import with a few products in Zoho Inventory")
        print(f"   3. Adjust tax rates and accounting settings as needed")
        print(f"   4. Import the full dataset")

if __name__ == "__main__":
    main()