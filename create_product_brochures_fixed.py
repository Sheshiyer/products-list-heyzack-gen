#!/usr/bin/env python3
import pandas as pd
import re

def extract_features(text):
    """Extract up to 5 main features from marketing text"""
    if pd.isna(text) or not text:
        return ""
    
    features = []
    
    # Handle emoji-prefixed features (🎥 Feature | 🌙 Feature)
    emoji_pattern = r'[\U0001F300-\U0001F9FF][^|\n]*'
    emoji_matches = re.findall(emoji_pattern, text)
    for match in emoji_matches:
        clean_feature = match.strip()
        if clean_feature and len(clean_feature) > 3:
            features.append(clean_feature)
    
    # Handle pipe-separated features
    if '|' in text and not emoji_matches:
        pipe_features = [f.strip() for f in text.split('|')]
        features.extend([f for f in pipe_features if f and len(f) > 3])
    
    # Handle checkmark-prefixed features (✓ Feature)
    checkmark_pattern = r'✓[^✓\n]*'
    checkmark_matches = re.findall(checkmark_pattern, text)
    if checkmark_matches and not features:
        for match in checkmark_matches:
            clean_feature = match.strip()
            if clean_feature and len(clean_feature) > 3:
                features.append(clean_feature)
    
    # If no structured features found, try to extract sentences
    if not features:
        sentences = re.split(r'[.!?]', text)
        for sentence in sentences[:5]:
            clean_sentence = sentence.strip()
            if clean_sentence and len(clean_sentence) > 10:
                features.append(clean_sentence)
    
    # Return up to 5 features, joined with ' | '
    return ' | '.join(features[:5])

def clean_technical_specs(text):
    """Clean and format technical specifications"""
    if pd.isna(text) or not text:
        return ""
    
    # Remove excessive whitespace and normalize
    cleaned = re.sub(r'\s+', ' ', text.strip())
    
    # Limit length to prevent truncation issues
    if len(cleaned) > 500:
        cleaned = cleaned[:497] + "..."
    
    return cleaned

def main():
    # Read the source CSV
    source_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/archive/progress_batch_55_20250902_201441_unique_local_20250903_111537_shopify_ready_20250903_112448.csv'
    
    print(f"Reading source file: {source_file}")
    df = pd.read_csv(source_file)
    
    print(f"Source file contains {len(df)} rows")
    
    # Create the product brochures dataframe
    brochures_data = []
    
    for index, row in df.iterrows():
        # Extract and clean the data
        product_title = row.get('Title', '')
        model_number = row.get('Variant SKU', '')
        category = row.get('Product Type', '')
        
        # Get technical specifications
        tech_specs = clean_technical_specs(row.get('Metafield: technical.specifications', ''))
        
        # Extract features from marketing key features
        key_features = extract_features(row.get('Metafield: marketing.key_features', ''))
        
        brochures_data.append({
            'Product Title': product_title,
            'Model Number': model_number,
            'Category': category,
            'Technical Specifications': tech_specs,
            '5 Main Features and Benefits': key_features,
            'Image Src 1': '',  # Empty as requested
            'Image Src 2': ''   # Empty as requested
        })
    
    # Create DataFrame
    brochures_df = pd.DataFrame(brochures_data)
    
    # Save to CSV
    output_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/product_brochures.csv'
    brochures_df.to_csv(output_file, index=False)
    
    print(f"\nProduct brochures CSV created successfully!")
    print(f"Output file: {output_file}")
    print(f"Total products processed: {len(brochures_df)}")
    
    # Show sample of the output
    print("\nSample of the first 3 products:")
    for i in range(min(3, len(brochures_df))):
        print(f"\nProduct {i+1}:")
        print(f"  Title: {brochures_df.iloc[i]['Product Title']}")
        print(f"  Model: {brochures_df.iloc[i]['Model Number']}")
        print(f"  Category: {brochures_df.iloc[i]['Category']}")
        print(f"  Features: {brochures_df.iloc[i]['5 Main Features and Benefits'][:100]}...")
        print(f"  Tech Specs: {brochures_df.iloc[i]['Technical Specifications'][:100]}...")

if __name__ == "__main__":
    main()