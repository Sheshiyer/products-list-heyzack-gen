#!/usr/bin/env python3
"""
Transform Shopify CSV data to match Zoho Inventory column structure
This script properly maps existing Shopify data to the new Zoho headers
"""

import pandas as pd
import re
from bs4 import BeautifulSoup

def clean_html_description(html_text):
    """Clean HTML content and extract plain text"""
    if pd.isna(html_text) or html_text == '':
        return ''
    
    try:
        soup = BeautifulSoup(html_text, 'html.parser')
        # Extract text and clean up whitespace
        text = soup.get_text(separator=' ', strip=True)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    except:
        return str(html_text)

def extract_weight_from_specs(specs_text):
    """Extract weight information from specifications"""
    if pd.isna(specs_text) or specs_text == '':
        return ''
    
    # Look for weight patterns
    weight_patterns = [
        r'(\d+(?:\.\d+)?)\s*(?:kg|kilogram)',
        r'(\d+(?:\.\d+)?)\s*(?:g|gram)',
        r'(\d+(?:\.\d+)?)\s*(?:lb|pound)',
        r'weight[:\s]*(\d+(?:\.\d+)?)'
    ]
    
    for pattern in weight_patterns:
        match = re.search(pattern, str(specs_text), re.IGNORECASE)
        if match:
            return match.group(1)
    
    return ''

def extract_dimensions_from_specs(specs_text):
    """Extract dimensions from specifications"""
    if pd.isna(specs_text) or specs_text == '':
        return '', '', ''
    
    # Look for dimension patterns
    dim_patterns = [
        r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)\s*(?:cm|mm|inch)',
        r'length[:\s]*(\d+(?:\.\d+)?).*width[:\s]*(\d+(?:\.\d+)?).*height[:\s]*(\d+(?:\.\d+)?)'
    ]
    
    for pattern in dim_patterns:
        match = re.search(pattern, str(specs_text), re.IGNORECASE)
        if match:
            return match.group(1), match.group(2), match.group(3)
    
    return '', '', ''

def safe_get(row, key, default=''):
    """Safely get value from row, handling NaN and None values"""
    value = row.get(key, default)
    if pd.isna(value) or value is None:
        return default
    return str(value)

def transform_shopify_to_zoho():
    """Transform the Shopify CSV to proper Zoho Inventory format"""
    
    print("Reading the current CSV file...")
    
    # Read the file - it currently has Zoho headers but Shopify data
    df = pd.read_csv('/Users/sheshnarayaniyer/2025/HeyZack/Product-details/smart_home_products_shopify_ready_final.csv')
    
    print(f"Found {len(df)} rows of data")
    print(f"Current columns: {list(df.columns)}")
    
    # The current file has Zoho headers but the data is still in Shopify format
    # We need to read the original Shopify file to get the proper data mapping
    
    # Use the correct source file from archive
    try:
        original_df = pd.read_csv('/Users/sheshnarayaniyer/2025/HeyZack/Product-details/archive/smart_home_products_shopify_ready_FIXED.csv')
        print(f"Found original Shopify file with {len(original_df)} rows")
        df = original_df  # Use the original data
    except FileNotFoundError:
        print("Original Shopify file not found, working with current data structure")
        # The current data seems to be corrupted, let's try to fix what we can
    
    # Now create the Zoho Inventory structure
    zoho_data = []
    
    for index, row in df.iterrows():
        # Handle the data mapping based on available columns
        if 'Title' in df.columns:
            # Original Shopify structure
            item_name = safe_get(row, 'Title')
            sales_desc = clean_html_description(safe_get(row, 'Body (HTML)'))
            selling_price = safe_get(row, 'Variant Price')
            sku = safe_get(row, 'Variant SKU')
            brand = safe_get(row, 'Vendor', 'HeyZack')
            product_type = safe_get(row, 'Type')
            status_val = safe_get(row, 'Status', 'active')
            barcode = safe_get(row, 'Variant Barcode')
            cost = safe_get(row, 'Cost per item')
            inventory_qty = safe_get(row, 'Variant Inventory Qty', '0')
        else:
            # Current corrupted structure - try to extract what we can
            item_name = safe_get(row, 'Item Name')
            sales_desc = safe_get(row, 'Sales Description')
            selling_price = safe_get(row, 'Selling Price')
            sku = safe_get(row, 'SKU')
            brand = safe_get(row, 'Brand', 'HeyZack')
            product_type = safe_get(row, 'Product Type')
            status_val = safe_get(row, 'Status', 'active')
            barcode = safe_get(row, 'UPC')
            cost = safe_get(row, 'Purchase Price')
            inventory_qty = safe_get(row, 'Opening Stock', '0')
        
        # Clean and process status
        status_clean = status_val.lower() if isinstance(status_val, str) else 'active'
        
        zoho_row = {
            # Item Details
            'Item Name': item_name,
            'Sales Description': sales_desc,
            'Selling Price': selling_price,
            'Is Returnable Item': 'Yes',  # Default business rule
            'Status': 'Active' if status_clean == 'active' else 'Inactive',
            
            # Brand & Identification
            'Brand': brand,
            'Manufacturer': brand,
            'Product Type': product_type,
            'Item Type': 'Inventory',  # Default for physical products
            'Sales Account': 'Sales',  # Default account
            'Unit': 'pcs',  # Default unit
            'SKU': sku,
            'UPC': barcode,
            'EAN': '',  # Not available in Shopify data
            'ISBN': '',  # Not applicable for these products
            'Part Number': '',  # Not available
            
            # Purchase Details
            'Purchase Description': sales_desc,
            'Purchase Price': cost,
            'Purchase Account': 'Cost of Goods Sold',  # Default account
            'Inventory Account': 'Inventory Asset',  # Default account
            'Inventory Valuation Method': 'FIFO',  # Default method
            'Reorder Level': '10',  # Default reorder level
            'Preferred Vendor': brand,
            'Opening Stock': inventory_qty,
            'Opening Stock Value': '',  # Calculate if needed
            'Is Receivable Service': 'No',  # Physical products
            'Is Combo Product': 'No',  # Default
            
            # Dimensions
            'Package Weight': '',
            'Package Length': '',
            'Package Width': '',
            'Package Height': '',
            'Weight Unit': 'kg',  # Default unit
            'Dimension Unit': 'cm',  # Default unit
            
            # Tax Details
            'Tax Name': 'Standard Tax',  # Default
            'Tax Type': 'Tax',  # Default
            'Tax Percentage': '10',  # Default percentage
            'Purchase Tax Name': 'Standard Tax',  # Default
            'Purchase Tax Type': 'Tax',  # Default
            'Purchase Tax Percentage': '10',  # Default percentage
            
            # Others
            'Enable Bin Tracking': 'No'  # Default
        }
        
        zoho_data.append(zoho_row)
    
    # Create new DataFrame with Zoho structure
    zoho_df = pd.DataFrame(zoho_data)
    
    # Save the transformed data
    output_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/smart_home_products_shopify_ready_final.csv'
    zoho_df.to_csv(output_file, index=False)
    
    print(f"\nTransformation completed successfully!")
    print(f"Transformed {len(zoho_df)} products")
    print(f"Output saved to: {output_file}")
    
    # Display sample of transformed data
    print("\nSample of transformed data:")
    print(zoho_df[['Item Name', 'SKU', 'Selling Price', 'Brand', 'Status']].head())
    
    return zoho_df

if __name__ == "__main__":
    transform_shopify_to_zoho()