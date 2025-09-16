#!/usr/bin/env python3
import pandas as pd
import sys

def analyze_seo_fields():
    try:
        # Read the CSV file
        df = pd.read_csv('smart_home_products_shopify_ready_final.csv')
        
        print(f"Total products: {len(df)}")
        print("\n=== COLUMN ANALYSIS ===")
        
        # Check key SEO and content fields
        key_fields = {
            'Tags': 'Tags',
            'SEO Title': 'SEO Title', 
            'SEO Description': 'SEO Description',
            'Marketing Headlines': 'Metafield: marketing.hero_headline',
            'Key Features': 'Metafield: marketing.key_features',
            'SEO Keywords': 'Metafield: seo.primary_keywords',
            'Long-tail Keywords': 'Metafield: seo.longtail_keywords'
        }
        
        for field_name, column_name in key_fields.items():
            if column_name in df.columns:
                non_empty = df[column_name].notna().sum()
                empty = len(df) - non_empty
                print(f"{field_name:20} | Populated: {non_empty:3d} | Empty: {empty:3d} | Rate: {non_empty/len(df)*100:.1f}%")
            else:
                print(f"{field_name:20} | Column not found")
        
        print("\n=== SAMPLE DATA ===")
        
        # Show first few rows of key fields
        sample_fields = ['Handle', 'Title', 'Tags', 'SEO Title', 'SEO Description']
        available_fields = [f for f in sample_fields if f in df.columns]
        
        if available_fields:
            sample_df = df[available_fields].head(3)
            for idx, row in sample_df.iterrows():
                print(f"\n--- Product {idx+1}: {row.get('Handle', 'N/A')} ---")
                for field in available_fields[1:]:  # Skip Handle
                    value = row.get(field, 'N/A')
                    if pd.isna(value) or value == '':
                        print(f"{field:15}: [EMPTY]")
                    else:
                        # Truncate long values
                        display_value = str(value)[:100] + '...' if len(str(value)) > 100 else str(value)
                        print(f"{field:15}: {display_value}")
        
        print("\n=== METAFIELD ANALYSIS ===")
        
        # Check metafields specifically
        metafield_cols = [col for col in df.columns if col.startswith('Metafield:')]
        print(f"Total metafield columns: {len(metafield_cols)}")
        
        for col in metafield_cols[:10]:  # Show first 10
            non_empty = df[col].notna().sum()
            print(f"{col:40} | Populated: {non_empty:3d} | Rate: {non_empty/len(df)*100:.1f}%")
            
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(analyze_seo_fields())