#!/usr/bin/env python3

import pandas as pd
import re
from bs4 import BeautifulSoup

def clean_html_text(html_content):
    """
    Clean HTML content and extract readable text description
    """
    if pd.isna(html_content) or html_content == '':
        return ''
    
    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Extract text content
    text = soup.get_text()
    
    # Clean up whitespace and formatting
    text = re.sub(r'\s+', ' ', text)  # Replace multiple whitespace with single space
    text = text.strip()  # Remove leading/trailing whitespace
    
    # Remove excessive line breaks and clean up
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\r+', ' ', text)
    
    return text

def create_descriptive_features(features_text, description_text):
    """
    Create a more descriptive, worded version of features using both features and description
    """
    if pd.isna(features_text) and pd.isna(description_text):
        return ''
    
    # Combine features and description for context
    combined_text = ''
    if not pd.isna(features_text):
        combined_text += str(features_text)
    if not pd.isna(description_text):
        combined_text += ' ' + str(description_text)
    
    # Extract key descriptive phrases
    descriptive_features = []
    
    # Look for feature patterns in the combined text
    feature_patterns = [
        r'([A-Z][^.|]*(?:resolution|video|audio|detection|vision|connectivity|features?)[^.|]*)',
        r'([A-Z][^.|]*(?:monitor|camera|security|smart|home)[^.|]*)',
        r'([A-Z][^.|]*(?:professional|advanced|crystal-clear|seamless)[^.|]*)',
    ]
    
    for pattern in feature_patterns:
        matches = re.findall(pattern, combined_text, re.IGNORECASE)
        for match in matches[:3]:  # Limit to 3 per pattern
            if len(match.strip()) > 10:  # Only meaningful phrases
                descriptive_features.append(match.strip())
    
    # If no patterns found, extract sentences that contain key words
    if not descriptive_features:
        sentences = re.split(r'[.!?]+', combined_text)
        for sentence in sentences[:5]:
            if any(keyword in sentence.lower() for keyword in ['feature', 'advanced', 'professional', 'smart', 'security']):
                if 10 < len(sentence.strip()) < 150:
                    descriptive_features.append(sentence.strip())
    
    # Join and clean up
    result = '. '.join(descriptive_features[:3])  # Limit to 3 features
    if result and not result.endswith('.'):
        result += '.'
    
    return result if result else 'Advanced smart home device with professional-grade features for enhanced security and convenience.'

def main():
    # Load the enhanced product details CSV
    print("Loading product-details-enhanced.csv...")
    enhanced_df = pd.read_csv('/Users/sheshnarayaniyer/2025/HeyZack/Product-details/product-details-enhanced.csv')
    
    # Load the product brochures CSV
    print("Loading product_brochures.csv...")
    brochures_df = pd.read_csv('/Users/sheshnarayaniyer/2025/HeyZack/Product-details/product_brochures.csv')
    
    # Create a mapping from Model Number to clean description
    print("Processing HTML descriptions...")
    model_to_description = {}
    model_to_features = {}
    
    for _, row in enhanced_df.iterrows():
        model_number = row.get('Variant_SKU', '')
        html_content = row.get('Body_HTML', '')
        features_content = row.get('Marketing_Key_Features', '')
        
        if model_number:
            # Clean HTML description
            clean_desc = clean_html_text(html_content)
            model_to_description[model_number] = clean_desc
            
            # Create descriptive features
            descriptive_features = create_descriptive_features(features_content, clean_desc)
            model_to_features[model_number] = descriptive_features
    
    # Add new columns to brochures DataFrame
    print("Adding new columns to product_brochures.csv...")
    brochures_df['Product Description'] = brochures_df['Model Number'].map(model_to_description).fillna('')
    brochures_df['Descriptive Features'] = brochures_df['Model Number'].map(model_to_features).fillna('')
    
    # Save the updated brochures CSV
    output_file = '/Users/sheshnarayaniyer/2025/HeyZack/Product-details/product_brochures.csv'
    brochures_df.to_csv(output_file, index=False)
    
    print(f"\nUpdated product_brochures.csv with new columns:")
    print(f"- Product Description: Clean text from Body_HTML")
    print(f"- Descriptive Features: Worded version of features")
    print(f"\nTotal products processed: {len(brochures_df)}")
    print(f"Output saved to: {output_file}")
    
    # Show sample of new columns
    print("\nSample of new columns:")
    for i in range(min(3, len(brochures_df))):
        row = brochures_df.iloc[i]
        print(f"\nProduct: {row['Product Title']}")
        print(f"Description: {row['Product Description'][:100]}...")
        print(f"Descriptive Features: {row['Descriptive Features'][:100]}...")

if __name__ == "__main__":
    main()