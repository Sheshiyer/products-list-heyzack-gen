#!/usr/bin/env python3
"""
Zoho Inventory CSV Validation Script
Validates the transformed CSV for Zoho Inventory import readiness
"""

import pandas as pd
import numpy as np
from datetime import datetime

def validate_zoho_csv(csv_file):
    """Comprehensive validation of Zoho Inventory CSV"""
    
    print("=== ZOHO INVENTORY CSV VALIDATION ===")
    print(f"File: {csv_file}")
    print(f"Validation Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        df = pd.read_csv(csv_file)
        print(f"✅ File loaded successfully: {len(df)} rows, {len(df.columns)} columns")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return False
    
    # Expected Zoho columns
    expected_columns = [
        'Item Name', 'SKU', 'Sales Description', 'Selling Price', 'Is Returnable Item',
        'Brand', 'Manufacturer', 'UPC', 'EAN', 'ISBN', 'Part Number', 'Product Type',
        'Sales Account', 'Unit', 'Purchase Description', 'Purchase Price', 'Item Type',
        'Purchase Account', 'Inventory Account', 'Reorder Level', 'Preferred Vendor',
        'Opening Stock', 'Opening Stock Value', 'Package Weight', 'Package Length',
        'Package Width', 'Package Height', 'Weight unit', 'Dimension unit',
        'Tax Name', 'Tax Type', 'Tax Percentage', 'Purchase Tax Name',
        'Purchase Tax Type', 'Purchase Tax Percentage', 'Warehouse Name'
    ]
    
    validation_results = {
        'total_products': len(df),
        'column_count': len(df.columns),
        'missing_columns': [],
        'extra_columns': [],
        'data_issues': [],
        'warnings': [],
        'critical_errors': []
    }
    
    # === COLUMN VALIDATION ===
    print("\n1. COLUMN STRUCTURE VALIDATION")
    print("-" * 40)
    
    actual_columns = list(df.columns)
    missing_cols = [col for col in expected_columns if col not in actual_columns]
    extra_cols = [col for col in actual_columns if col not in expected_columns]
    
    if missing_cols:
        validation_results['missing_columns'] = missing_cols
        print(f"❌ Missing columns ({len(missing_cols)}): {', '.join(missing_cols)}")
    else:
        print("✅ All required columns present")
    
    if extra_cols:
        validation_results['extra_columns'] = extra_cols
        print(f"⚠️  Extra columns ({len(extra_cols)}): {', '.join(extra_cols)}")
    
    print(f"📊 Column count: {len(actual_columns)}/36 expected")
    
    # === CRITICAL FIELD VALIDATION ===
    print("\n2. CRITICAL FIELD VALIDATION")
    print("-" * 40)
    
    critical_fields = {
        'Item Name': 'Product name is required',
        'SKU': 'SKU is required for inventory tracking',
        'Sales Description': 'Description helps with sales',
        'Selling Price': 'Price is required for sales'
    }
    
    for field, description in critical_fields.items():
        if field in df.columns:
            empty_count = df[field].isna().sum() + (df[field] == '').sum()
            if empty_count > 0:
                issue = f"{field}: {empty_count} empty values - {description}"
                if field in ['Item Name', 'SKU']:
                    validation_results['critical_errors'].append(issue)
                    print(f"❌ CRITICAL: {issue}")
                else:
                    validation_results['warnings'].append(issue)
                    print(f"⚠️  WARNING: {issue}")
            else:
                print(f"✅ {field}: All values present")
    
    # === DATA TYPE VALIDATION ===
    print("\n3. DATA TYPE VALIDATION")
    print("-" * 40)
    
    # Check numeric fields
    numeric_fields = ['Selling Price', 'Purchase Price', 'Package Weight', 
                     'Package Length', 'Package Width', 'Package Height',
                     'Tax Percentage', 'Purchase Tax Percentage']
    
    for field in numeric_fields:
        if field in df.columns:
            non_empty = df[field][df[field] != '']
            if len(non_empty) > 0:
                try:
                    pd.to_numeric(non_empty, errors='raise')
                    print(f"✅ {field}: Valid numeric data")
                except:
                    invalid_count = len(non_empty) - len(pd.to_numeric(non_empty, errors='coerce').dropna())
                    if invalid_count > 0:
                        issue = f"{field}: {invalid_count} invalid numeric values"
                        validation_results['data_issues'].append(issue)
                        print(f"❌ {issue}")
    
    # === BUSINESS LOGIC VALIDATION ===
    print("\n4. BUSINESS LOGIC VALIDATION")
    print("-" * 40)
    
    # Check for duplicate SKUs
    if 'SKU' in df.columns:
        non_empty_skus = df[df['SKU'] != '']['SKU']
        duplicate_skus = non_empty_skus[non_empty_skus.duplicated()]
        if len(duplicate_skus) > 0:
            issue = f"Duplicate SKUs found: {len(duplicate_skus)} duplicates"
            validation_results['critical_errors'].append(issue)
            print(f"❌ CRITICAL: {issue}")
        else:
            print("✅ No duplicate SKUs found")
    
    # Check price ranges
    if 'Selling Price' in df.columns:
        prices = pd.to_numeric(df['Selling Price'], errors='coerce').dropna()
        if len(prices) > 0:
            min_price, max_price = prices.min(), prices.max()
            print(f"💰 Price range: ${min_price:.2f} - ${max_price:.2f}")
            
            if min_price <= 0:
                issue = f"Invalid prices: {(prices <= 0).sum()} products with price ≤ 0"
                validation_results['data_issues'].append(issue)
                print(f"❌ {issue}")
    
    # === CONTENT QUALITY VALIDATION ===
    print("\n5. CONTENT QUALITY VALIDATION")
    print("-" * 40)
    
    # Check description lengths
    if 'Sales Description' in df.columns:
        descriptions = df['Sales Description'][df['Sales Description'] != '']
        if len(descriptions) > 0:
            avg_length = descriptions.str.len().mean()
            short_descriptions = (descriptions.str.len() < 50).sum()
            print(f"📝 Average description length: {avg_length:.0f} characters")
            
            if short_descriptions > 0:
                issue = f"Short descriptions: {short_descriptions} products with <50 characters"
                validation_results['warnings'].append(issue)
                print(f"⚠️  {issue}")
    
    # Check brand consistency
    if 'Brand' in df.columns:
        brands = df['Brand'][df['Brand'] != ''].unique()
        print(f"🏷️  Brands found: {', '.join(brands)}")
    
    # === ZOHO-SPECIFIC VALIDATION ===
    print("\n6. ZOHO-SPECIFIC VALIDATION")
    print("-" * 40)
    
    # Check required Zoho defaults
    zoho_defaults = {
        'Item Type': 'Should be set (Inventory/Service/Non-inventory)',
        'Unit': 'Should specify unit of measure',
        'Is Returnable Item': 'Should be TRUE/FALSE'
    }
    
    for field, description in zoho_defaults.items():
        if field in df.columns:
            empty_count = (df[field] == '').sum()
            if empty_count > 0:
                issue = f"{field}: {empty_count} empty values - {description}"
                validation_results['warnings'].append(issue)
                print(f"⚠️  {issue}")
            else:
                print(f"✅ {field}: Values set")
    
    # === SUMMARY REPORT ===
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    total_issues = (len(validation_results['critical_errors']) + 
                   len(validation_results['data_issues']) + 
                   len(validation_results['warnings']))
    
    print(f"📊 Total Products: {validation_results['total_products']}")
    print(f"📋 Total Columns: {validation_results['column_count']}")
    print(f"❌ Critical Errors: {len(validation_results['critical_errors'])}")
    print(f"⚠️  Data Issues: {len(validation_results['data_issues'])}")
    print(f"⚠️  Warnings: {len(validation_results['warnings'])}")
    
    # Overall status
    if len(validation_results['critical_errors']) == 0:
        if total_issues == 0:
            status = "EXCELLENT - Ready for import"
            score = 100
        elif total_issues <= 5:
            status = "GOOD - Minor issues to review"
            score = 85
        else:
            status = "FAIR - Several issues to address"
            score = 70
    else:
        status = "NEEDS WORK - Critical errors must be fixed"
        score = 40
    
    print(f"\n🎯 OVERALL STATUS: {status}")
    print(f"📈 Quality Score: {score}/100")
    
    # Recommendations
    print("\n📋 RECOMMENDATIONS:")
    if len(validation_results['critical_errors']) > 0:
        print("   1. Fix critical errors before importing")
        for error in validation_results['critical_errors'][:3]:
            print(f"      • {error}")
    
    if len(validation_results['warnings']) > 0:
        print("   2. Review warnings for data completeness")
    
    if score >= 85:
        print("   3. ✅ Ready for Zoho Inventory import!")
        print("   4. Test with a small batch first")
    
    print("=" * 60)
    
    return validation_results

def main():
    csv_file = 'heyzack_products_zoho_inventory_FIXED.csv'
    
    try:
        results = validate_zoho_csv(csv_file)
        
        # Save validation report
        report_file = 'zoho_validation_report.txt'
        with open(report_file, 'w') as f:
            f.write(f"Zoho Inventory CSV Validation Report\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"File: {csv_file}\n\n")
            
            f.write(f"Products: {results['total_products']}\n")
            f.write(f"Columns: {results['column_count']}\n")
            f.write(f"Critical Errors: {len(results['critical_errors'])}\n")
            f.write(f"Data Issues: {len(results['data_issues'])}\n")
            f.write(f"Warnings: {len(results['warnings'])}\n\n")
            
            if results['critical_errors']:
                f.write("Critical Errors:\n")
                for error in results['critical_errors']:
                    f.write(f"  - {error}\n")
                f.write("\n")
            
            if results['data_issues']:
                f.write("Data Issues:\n")
                for issue in results['data_issues']:
                    f.write(f"  - {issue}\n")
                f.write("\n")
            
            if results['warnings']:
                f.write("Warnings:\n")
                for warning in results['warnings']:
                    f.write(f"  - {warning}\n")
        
        print(f"\n📄 Detailed report saved to: {report_file}")
        
    except FileNotFoundError:
        print(f"❌ Error: File '{csv_file}' not found")
        print("Please run the transformer script first")

if __name__ == "__main__":
    main()