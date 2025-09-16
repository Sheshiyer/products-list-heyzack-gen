#!/usr/bin/env python3
"""
Zoho Inventory Column Mapping Analysis
Compares current Shopify CSV format with Zoho Inventory requirements
"""

import pandas as pd
import csv

def analyze_zoho_requirements():
    print("=== ZOHO INVENTORY COLUMN MAPPING ANALYSIS ===")
    
    # Zoho Inventory required columns (from sample_items2.csv)
    zoho_columns = [
        "Item Name", "SKU", "Sales Description", "Selling Price", "Is Returnable Item",
        "Brand", "Manufacturer", "UPC", "EAN", "ISBN", "Part Number", "Product Type",
        "Sales Account", "Unit", "Purchase Description", "Purchase Price", "Item Type",
        "Purchase Account", "Inventory Account", "Reorder Level", "Preferred Vendor",
        "Opening Stock", "Opening Stock Value", "Package Weight", "Package Length",
        "Package Width", "Package Height", "Weight unit", "Dimension unit",
        "Tax Name", "Tax Type", "Tax Percentage", "Purchase Tax Name",
        "Purchase Tax Type", "Purchase Tax Percentage", "Warehouse Name"
    ]
    
    # Load current Shopify CSV to get column headers
    try:
        with open('smart_home_products_shopify_ready_FIXED.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            shopify_columns = next(reader)
    except Exception as e:
        print(f"Error reading Shopify CSV: {e}")
        return
    
    print(f"\n1. ZOHO INVENTORY COLUMNS ({len(zoho_columns)} total):")
    print("-" * 60)
    for i, col in enumerate(zoho_columns, 1):
        print(f"{i:2d}. {col}")
    
    print(f"\n2. CURRENT SHOPIFY COLUMNS ({len(shopify_columns)} total):")
    print("-" * 60)
    for i, col in enumerate(shopify_columns[:10], 1):  # Show first 10
        print(f"{i:2d}. {col}")
    print(f"    ... and {len(shopify_columns)-10} more columns")
    
    # Column mapping analysis
    print("\n3. COLUMN MAPPING ANALYSIS:")
    print("=" * 60)
    
    # Direct mappings (columns that can be mapped directly)
    direct_mappings = {
        "Item Name": "Title",
        "SKU": "Variant SKU", 
        "Sales Description": "Body (HTML)",
        "Selling Price": "Variant Price",
        "Brand": "Vendor",
        "UPC": "Variant Barcode",
        "Product Type": "Type",
        "Package Weight": "Variant Grams",
        "Unit": "Variant Weight Unit"
    }
    
    print("\n✅ DIRECT MAPPINGS AVAILABLE:")
    for zoho_col, shopify_col in direct_mappings.items():
        available = "✓" if shopify_col in shopify_columns else "✗"
        print(f"   {available} {zoho_col:<20} → {shopify_col}")
    
    # Missing required columns
    missing_required = [
        "Manufacturer", "EAN", "ISBN", "Part Number", "Sales Account", 
        "Purchase Description", "Purchase Price", "Item Type", "Purchase Account",
        "Inventory Account", "Reorder Level", "Preferred Vendor", "Opening Stock",
        "Opening Stock Value", "Package Length", "Package Width", "Package Height",
        "Dimension unit", "Tax Name", "Tax Type", "Tax Percentage",
        "Purchase Tax Name", "Purchase Tax Type", "Purchase Tax Percentage",
        "Warehouse Name", "Is Returnable Item"
    ]
    
    print(f"\n❌ MISSING REQUIRED COLUMNS ({len(missing_required)}):")
    for i, col in enumerate(missing_required, 1):
        print(f"   {i:2d}. {col}")
    
    # Potential data sources from metafields
    metafield_mappings = {
        "Manufacturer": "Vendor (can be used as manufacturer)",
        "Part Number": "Metafield: business.heyzack_ref",
        "Package Length": "Extract from specifications",
        "Package Width": "Extract from specifications", 
        "Package Height": "Extract from specifications",
        "Warehouse Name": "Default: 'HeyZack Main Warehouse'",
        "Sales Account": "Default: 'Sales'",
        "Item Type": "Default: 'Inventory' for physical goods",
        "Unit": "Default: 'pcs'",
        "Weight unit": "Default: 'g' (grams)",
        "Dimension unit": "Default: 'cm'"
    }
    
    print("\n🔄 POTENTIAL DATA SOURCES:")
    for zoho_col, source in metafield_mappings.items():
        print(f"   • {zoho_col:<20} ← {source}")
    
    # Generate transformation requirements
    print("\n4. TRANSFORMATION REQUIREMENTS:")
    print("=" * 60)
    
    transformations = [
        "1. COLUMN HEADER CHANGES:",
        "   • Title → Item Name",
        "   • Variant SKU → SKU", 
        "   • Body (HTML) → Sales Description (strip HTML tags)",
        "   • Variant Price → Selling Price",
        "   • Vendor → Brand",
        "   • Variant Barcode → UPC",
        "   • Type → Product Type",
        "   • Variant Grams → Package Weight",
        "",
        "2. NEW COLUMNS TO ADD:",
        "   • Manufacturer (copy from Brand/Vendor)",
        "   • Sales Account = 'Sales'",
        "   • Purchase Account = 'Cost of Goods Sold'", 
        "   • Inventory Account = 'Inventory Asset'",
        "   • Item Type = 'Inventory'",
        "   • Unit = 'pcs'",
        "   • Weight unit = 'g'",
        "   • Dimension unit = 'cm'",
        "   • Warehouse Name = 'HeyZack Main Warehouse'",
        "   • Is Returnable Item = 'TRUE'",
        "",
        "3. DATA TRANSFORMATIONS:",
        "   • Strip HTML tags from Sales Description",
        "   • Convert weight from grams to appropriate unit",
        "   • Extract dimensions from technical specifications",
        "   • Set default values for missing fields",
        "",
        "4. OPTIONAL FIELDS (can be left empty):",
        "   • EAN, ISBN, Part Number",
        "   • Purchase Description, Purchase Price", 
        "   • Reorder Level, Preferred Vendor",
        "   • Opening Stock, Opening Stock Value",
        "   • Package Length, Width, Height",
        "   • Tax fields (if not using taxes)"
    ]
    
    for item in transformations:
        print(item)
    
    print("\n5. RECOMMENDED ACTION PLAN:")
    print("=" * 60)
    action_plan = [
        "1. Create Zoho Inventory CSV transformer script",
        "2. Map existing Shopify columns to Zoho format", 
        "3. Add required default values for missing columns",
        "4. Transform data (strip HTML, convert units, etc.)",
        "5. Generate Zoho-compatible CSV file",
        "6. Validate against Zoho import requirements"
    ]
    
    for item in action_plan:
        print(f"   {item}")
    
    print("\n" + "=" * 60)
    print("📋 SUMMARY: Need to transform 65+ Shopify columns into 35 Zoho columns")
    print("🔧 COMPLEXITY: Medium - requires data transformation and default values")
    print("⏱️  ESTIMATED TIME: 2-3 hours for complete transformation")
    print("=" * 60)

if __name__ == "__main__":
    analyze_zoho_requirements()