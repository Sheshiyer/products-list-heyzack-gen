import pandas as pd
import re
from bs4 import BeautifulSoup

def clean_html_text(html_content):
    """Clean HTML content and extract plain text"""
    if pd.isna(html_content) or html_content == '':
        return ''
    
    # Parse HTML
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Extract text
    text = soup.get_text()
    
    # Clean up whitespace and formatting
    text = re.sub(r'\s+', ' ', text)  # Replace multiple whitespace with single space
    text = text.strip()
    
    return text

def extract_features_from_description(description):
    """Extract key features from the cleaned description"""
    if not description:
        return ''
    
    # Look for bullet points or key features sections
    features = []
    
    # Split by sentences and look for feature-like content
    sentences = description.split('.')
    for sentence in sentences:
        sentence = sentence.strip()
        if any(keyword in sentence.lower() for keyword in ['live view', 'connectivity', 'detection', 'audio', 'vision', 'resolution', 'wi-fi', 'night', 'alarm']):
            if len(sentence) > 10 and len(sentence) < 100:  # Reasonable feature length
                features.append(sentence)
    
    return '. '.join(features[:5])  # Limit to 5 features

def normalize_title(title):
    """Normalize title for better matching"""
    # Handle NaN or None values
    if pd.isna(title) or title is None:
        return ''
    
    # Convert to string and normalize
    title = str(title).lower().strip()
    title = re.sub(r'[^a-z0-9\s]', '', title)  # Remove special characters
    title = re.sub(r'\s+', ' ', title)  # Normalize spaces
    return title

def find_best_match(brochure_title, enhanced_titles):
    """Find the best matching title from enhanced data"""
    norm_brochure = normalize_title(brochure_title)
    
    # Try exact match first
    for idx, enhanced_title in enumerate(enhanced_titles):
        if normalize_title(enhanced_title) == norm_brochure:
            return idx
    
    # Try partial matches
    brochure_words = set(norm_brochure.split())
    best_match_idx = -1
    best_score = 0
    
    for idx, enhanced_title in enumerate(enhanced_titles):
        enhanced_words = set(normalize_title(enhanced_title).split())
        # Calculate word overlap score
        overlap = len(brochure_words.intersection(enhanced_words))
        total_words = len(brochure_words.union(enhanced_words))
        score = overlap / total_words if total_words > 0 else 0
        
        if score > best_score and score > 0.3:  # Minimum 30% similarity
            best_score = score
            best_match_idx = idx
    
    return best_match_idx if best_match_idx != -1 else None

def main():
    # Load the CSV files
    print("Loading CSV files...")
    enhanced_df = pd.read_csv('product-details-enhanced.csv')
    brochures_df = pd.read_csv('product_brochures.csv')
    
    print(f"Enhanced data: {len(enhanced_df)} products")
    print(f"Brochures data: {len(brochures_df)} products")
    
    # Process enhanced data to clean HTML descriptions
    print("Processing HTML descriptions...")
    enhanced_descriptions = []
    enhanced_features = []
    
    for idx, row in enhanced_df.iterrows():
        clean_desc = clean_html_text(row.get('Body_HTML', ''))
        enhanced_descriptions.append(clean_desc)
        enhanced_features.append(extract_features_from_description(clean_desc))
    
    # Update brochures with matched descriptions
    print("Matching products and updating descriptions...")
    updated_descriptions = []
    updated_features = []
    matches_found = 0
    
    for idx, row in brochures_df.iterrows():
        brochure_title = row['Product Title']
        
        # Find best match in enhanced data
        match_idx = find_best_match(brochure_title, enhanced_df['Title'].tolist())
        
        if match_idx is not None:
            updated_descriptions.append(enhanced_descriptions[match_idx])
            updated_features.append(enhanced_features[match_idx])
            matches_found += 1
            print(f"Matched: '{brochure_title}' -> '{enhanced_df.iloc[match_idx]['Title']}'")
        else:
            # Keep existing values if no match found
            updated_descriptions.append(row.get('Product Description', ''))
            updated_features.append(row.get('Descriptive Features', ''))
            print(f"No match found for: '{brochure_title}'")
    
    # Update the brochures dataframe
    brochures_df['Product Description'] = updated_descriptions
    brochures_df['Descriptive Features'] = updated_features
    
    # Save the updated file
    brochures_df.to_csv('product_brochures.csv', index=False)
    
    print(f"\nProcessing complete!")
    print(f"Total products processed: {len(brochures_df)}")
    print(f"Successful matches: {matches_found}")
    print(f"Match rate: {matches_found/len(brochures_df)*100:.1f}%")
    
    # Show sample of updated data
    print("\nSample of updated data:")
    for i in range(min(3, len(brochures_df))):
        row = brochures_df.iloc[i]
        print(f"\nProduct: {row['Product Title']}")
        
        desc = row['Product Description']
        if pd.isna(desc) or desc == '':
            print("Description: (empty)")
        else:
            print(f"Description: {str(desc)[:100]}...")
        
        features = row['Descriptive Features']
        if pd.isna(features) or features == '':
            print("Features: (empty)")
        else:
            print(f"Features: {str(features)[:100]}...")

if __name__ == "__main__":
    main()