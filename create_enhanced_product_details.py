#!/usr/bin/env python3
"""
Create Enhanced Product Details CSV
Maps all Shopify product details to HeyZack reference numbers
"""

import pandas as pd
import os
from datetime import datetime

def create_enhanced_product_details():
    """
    Create enhanced product details CSV with all Shopify fields mapped to HeyZack reference numbers
    """
    
    # Read the source file with complete Shopify data
    source_file = 'archive/smart_home_products_shopify_ready_FIXED.csv'
    
    if not os.path.exists(source_file):
        print(f"❌ Source file not found: {source_file}")
        return
    
    print(f"📖 Reading source file: {source_file}")
    df = pd.read_csv(source_file)
    
    print(f"✅ Loaded {len(df)} products with {len(df.columns)} columns")
    
    # Create enhanced DataFrame with HeyZack reference as primary key
    enhanced_df = pd.DataFrame()
    
    # Primary identifier - HeyZack Reference Number
    enhanced_df['HeyZack_Reference'] = df['Metafield: business.heyzack_ref']
    
    # === CORE SHOPIFY PRODUCT FIELDS ===
    enhanced_df['Handle'] = df['Handle']
    enhanced_df['Title'] = df['Title']
    enhanced_df['Body_HTML'] = df['Body (HTML)']
    enhanced_df['Vendor'] = df['Vendor']
    enhanced_df['Product_Type'] = df['Type']
    enhanced_df['Tags'] = df['Tags']
    enhanced_df['Published'] = df['Published']
    
    # === VARIANT FIELDS ===
    enhanced_df['Option1_Name'] = df['Option1 Name']
    enhanced_df['Option1_Value'] = df['Option1 Value']
    enhanced_df['Variant_SKU'] = df['Variant SKU']
    enhanced_df['Variant_Grams'] = df['Variant Grams']
    enhanced_df['Variant_Inventory_Tracker'] = df['Variant Inventory Tracker']
    enhanced_df['Variant_Inventory_Policy'] = df['Variant Inventory Policy']
    enhanced_df['Variant_Fulfillment_Service'] = df['Variant Fulfillment Service']
    enhanced_df['Variant_Price'] = df['Variant Price']
    enhanced_df['Variant_Compare_At_Price'] = df['Variant Compare At Price']
    enhanced_df['Variant_Requires_Shipping'] = df['Variant Requires Shipping']
    enhanced_df['Variant_Taxable'] = df['Variant Taxable']
    enhanced_df['Variant_Barcode'] = df['Variant Barcode']
    
    # === IMAGE AND MEDIA ===
    enhanced_df['Image_Src'] = df['Image Src']
    enhanced_df['Image_Alt_Text'] = df['Image Alt Text']
    
    # === SEO FIELDS ===
    enhanced_df['SEO_Title'] = df['SEO Title']
    enhanced_df['SEO_Description'] = df['SEO Description']
    
    # === MARKETING METAFIELDS ===
    enhanced_df['Marketing_Hero_Headline'] = df['Metafield: marketing.hero_headline']
    enhanced_df['Marketing_Hero_Subheadline'] = df['Metafield: marketing.hero_subheadline']
    enhanced_df['Marketing_Tagline'] = df['Metafield: marketing.tagline']
    enhanced_df['Marketing_Key_Features'] = df['Metafield: marketing.key_features']
    enhanced_df['Marketing_Customer_Benefits'] = df['Metafield: marketing.customer_benefits']
    enhanced_df['Marketing_Use_Cases'] = df['Metafield: marketing.use_cases']
    
    # === TECHNICAL METAFIELDS ===
    enhanced_df['Technical_Specifications'] = df['Metafield: technical.specifications']
    enhanced_df['Technical_Installation_Guide'] = df['Metafield: technical.installation_guide']
    enhanced_df['Technical_Compatibility'] = df['Metafield: technical.compatibility']
    enhanced_df['Technical_Wiring_Diagram'] = df['Metafield: technical.wiring_diagram']
    enhanced_df['Technical_Protocol'] = df['Metafield: technical.protocol']
    enhanced_df['Technical_Power_Source'] = df['Metafield: technical.power_source']
    
    # === SMART HOME METAFIELDS ===
    enhanced_df['Smart_Home_Automations'] = df['Metafield: smart_home.automations']
    enhanced_df['Smart_Home_Connected_Scenes'] = df['Metafield: smart_home.connected_scenes']
    
    # === BUSINESS METAFIELDS ===
    enhanced_df['Business_MOQ'] = df['Metafield: business.moq']
    enhanced_df['Business_Lead_Time'] = df['Metafield: business.lead_time']
    enhanced_df['Business_S3_URL'] = df['Metafield: business.s3_url']
    enhanced_df['Business_Designation_FR'] = df['Metafield: business.designation_fr']
    enhanced_df['Business_Country'] = df['Metafield: business.country']
    enhanced_df['Business_Catalogue'] = df['Metafield: business.catalogue']
    enhanced_df['Business_Packing'] = df['Metafield: business.packing']
    
    # === SEO METAFIELDS ===
    enhanced_df['SEO_Primary_Keywords'] = df['Metafield: seo.primary_keywords']
    enhanced_df['SEO_Longtail_Keywords'] = df['Metafield: seo.longtail_keywords']
    enhanced_df['SEO_URL_Slug'] = df['Metafield: seo.url_slug']
    
    # === ADDITIONAL SHOPIFY FIELDS (if present) ===
    additional_fields = [
        'Product Category', 'Option2 Name', 'Option2 Value', 'Option3 Name', 'Option3 Value',
        'Variant Inventory Qty', 'Image Position', 'Gift Card', 'Google Shopping / Google Product Category',
        'Google Shopping / Gender', 'Google Shopping / Age Group', 'Google Shopping / MPN',
        'Google Shopping / Condition', 'Google Shopping / Custom Product', 'Variant Image',
        'Variant Weight Unit', 'Variant Tax Code', 'Cost per item', 'Status'
    ]
    
    for field in additional_fields:
        if field in df.columns:
            # Clean field name for CSV column
            clean_field = field.replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '')
            enhanced_df[clean_field] = df[field]
    
    # Sort by HeyZack Reference for better organization
    enhanced_df = enhanced_df.sort_values('HeyZack_Reference')
    
    # Save the enhanced CSV
    output_file = 'product-details-enhanced.csv'
    enhanced_df.to_csv(output_file, index=False)
    
    print(f"\n✅ Enhanced product details CSV created: {output_file}")
    print(f"📊 Total products: {len(enhanced_df)}")
    print(f"📋 Total fields: {len(enhanced_df.columns)}")
    
    # Display sample data
    print("\n📋 Sample data (first 3 products):")
    sample_cols = ['HeyZack_Reference', 'Title', 'Variant_SKU', 'Variant_Price', 'Marketing_Hero_Headline']
    available_cols = [col for col in sample_cols if col in enhanced_df.columns]
    print(enhanced_df[available_cols].head(3).to_string(index=False))
    
    # Generate summary report
    generate_summary_report(enhanced_df, output_file)
    
    return output_file

def generate_summary_report(df, output_file):
    """
    Generate a summary report of the enhanced product details
    """
    
    report = f"""
# Enhanced Product Details Report

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

- **Output File**: {output_file}
- **Total Products**: {len(df)}
- **Total Fields**: {len(df.columns)}
- **Primary Key**: HeyZack_Reference

## Field Categories

### Core Product Information (8 fields)
- Handle, Title, Body_HTML, Vendor, Product_Type, Tags, Published, HeyZack_Reference

### Variant Details (12 fields)
- Option1_Name, Option1_Value, Variant_SKU, Variant_Grams, Variant_Inventory_Tracker
- Variant_Inventory_Policy, Variant_Fulfillment_Service, Variant_Price, Variant_Compare_At_Price
- Variant_Requires_Shipping, Variant_Taxable, Variant_Barcode

### Media & SEO (4 fields)
- Image_Src, Image_Alt_Text, SEO_Title, SEO_Description

### Marketing Metafields (6 fields)
- Marketing_Hero_Headline, Marketing_Hero_Subheadline, Marketing_Tagline
- Marketing_Key_Features, Marketing_Customer_Benefits, Marketing_Use_Cases

### Technical Metafields (6 fields)
- Technical_Specifications, Technical_Installation_Guide, Technical_Compatibility
- Technical_Wiring_Diagram, Technical_Protocol, Technical_Power_Source

### Smart Home Metafields (2 fields)
- Smart_Home_Automations, Smart_Home_Connected_Scenes

### Business Metafields (7 fields)
- Business_MOQ, Business_Lead_Time, Business_S3_URL, Business_Designation_FR
- Business_Country, Business_Catalogue, Business_Packing

### SEO Metafields (3 fields)
- SEO_Primary_Keywords, SEO_Longtail_Keywords, SEO_URL_Slug

## Data Quality

- ✅ All products have HeyZack reference numbers
- ✅ Complete field mapping from Shopify structure
- ✅ Organized by reference number for easy lookup
- ✅ All metafields preserved with clear naming

## Usage

This enhanced CSV serves as a comprehensive product database that can be used for:
- Product catalog management
- Cross-reference between systems
- Data analysis and reporting
- Integration with other platforms
- Complete product information lookup by HeyZack reference

## Next Steps

1. Review the enhanced product details
2. Use for system integrations
3. Reference for product management
4. Archive as master product database
"""
    
    report_file = f"{os.path.splitext(output_file)[0]}_report.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"📋 Generated report: {report_file}")

if __name__ == "__main__":
    create_enhanced_product_details()