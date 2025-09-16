#!/usr/bin/env python3
"""
Product Brochures CSV Generator
Extracts and transforms data from Shopify CSV to create product brochures format
"""

import pandas as pd
import re

def extract_features_from_text(text):
    """Extract key features from marketing text, limiting to 5 main features"""
    if pd.isna(text) or not text:
        return ""
    
    # Look for bullet points or pipe-separated features
    features = []
    
    # Try to find emoji-prefixed features first
    emoji_pattern = r'[🎥🌙🎤🔔👤💧⚡🔋📱🏠🔒🌐][^🎥🌙🎤🔔👤💧⚡🔋📱🏠🔒🌐]*'
    emoji_matches = re.findall(emoji_pattern, text)
    
    if emoji_matches:
        for match in emoji_matches[:5]:  # Limit to 5 features
            clean_feature = match.strip().replace('|', '').strip()
            if clean_feature:
                features.append(clean_feature)
    
    # If no emoji features found, try pipe-separated features
    if not features and '|' in text:
        pipe_features = text.split('|')
        for feature in pipe_features[:5]:
            clean_feature = feature.strip()
            if clean_feature and not clean_feature.startswith('✓'):
                features.append(clean_feature)
    
    # If still no features, try bullet points with checkmarks
    if not features and '✓' in text:
        checkmark_pattern = r'✓[^✓]*'
        checkmark_matches = re.findall(checkmark_pattern, text)
        for match in checkmark_matches[:5]:
            clean_feature = match.replace('✓', '').strip()
            if clean_feature:
                features.append(clean_feature)
    
    return ' | '.join(features) if features else text[:200] + '...' if len(text) > 200 else text

def clean_specifications(specs_text):
    """Clean and format technical specifications"""
    if pd.isna(specs_text) or not specs_text:
        return ""
    
    # Remove excessive formatting and clean up
    cleaned = re.sub(r'\s+', ' ', specs_text)
    cleaned = cleaned.replace('Features:', '').replace('Specifications:', '')
    
    # Limit length for readability
    if len(cleaned) > 300:
        cleaned = cleaned[:300] + '...'
    
    return cleaned.strip()

def main():
    # Read the source CSV file
    source_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/archive/progress_batch_55_shopify_validated_20250903_112637.csv'
    
    print("Reading source CSV file...")
    df = pd.read_csv(source_file)
    
    print(f"Processing {len(df)} products...")
    
    # Create the product brochures data
    brochures_data = []
    
    for index, row in df.iterrows():
        # Extract main features from marketing key_features field
        features_text = row.get('Metafield: marketing.key_features', '')
        main_features = extract_features_from_text(features_text)
        
        # Clean technical specifications
        tech_specs = clean_specifications(row.get('Metafield: technical.specifications', ''))
        
        brochure_row = {
            'Product Title': row.get('Title', ''),
            'Model Number': row.get('Variant SKU', ''),
            'Category': row.get('Product Type', ''),
            'Technical Specifications': tech_specs,
            '5 Main Features and Benefits': main_features,
            'Image Src 1': '',  # Leave empty as requested
            'Image Src 2': ''   # Leave empty as requested
        }
        
        brochures_data.append(brochure_row)
    
    # Create DataFrame and save to CSV
    brochures_df = pd.DataFrame(brochures_data)
    
    output_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/product_brochures.csv'
    brochures_df.to_csv(output_file, index=False)
    
    print(f"\nProduct brochures CSV created successfully!")
    print(f"Output file: {output_file}")
    print(f"Total products processed: {len(brochures_df)}")
    
    # Display sample of the output
    print("\nSample output (first 3 rows):")
    for i, row in brochures_df.head(3).iterrows():
        print(f"\nProduct {i+1}:")
        print(f"  Title: {row['Product Title']}")
        print(f"  Model: {row['Model Number']}")
        print(f"  Category: {row['Category']}")
        print(f"  Features: {row['5 Main Features and Benefits'][:100]}...")
    
    return output_file

if __name__ == "__main__":
    main()