#!/usr/bin/env python3
import pandas as pd
import re
from collections import defaultdict
import sys

def fix_content_robustness():
    """
    Fix critical content robustness issues identified in the analysis:
    1. Generic SEO description templates
    2. SEO title length violations
    3. Tag quality issues
    4. Duplicate content
    """
    
    try:
        # Read the CSV
        df = pd.read_csv('smart_home_products_shopify_ready_final.csv')
        print(f"Processing {len(df)} products...\n")
        
        fixes_applied = {
            'seo_descriptions': 0,
            'seo_titles': 0,
            'tags_cleaned': 0,
            'duplicates_fixed': 0
        }
        
        # 1. FIX GENERIC SEO DESCRIPTIONS
        print("1. FIXING GENERIC SEO DESCRIPTIONS")
        print("-" * 50)
        
        for idx, row in df.iterrows():
            seo_desc = str(row['SEO Description'])
            
            # Check for generic template
            if seo_desc.startswith('Discover the') and 'advanced' in seo_desc:
                product_title = str(row['Title'])
                
                # Extract key features from metafields
                key_features = str(row.get('Metafield: marketing.key_features', ''))
                benefits = str(row.get('Metafield: marketing.customer_benefits', ''))
                
                # Create more specific description
                new_desc = create_specific_seo_description(product_title, key_features, benefits)
                
                if len(new_desc) <= 160:  # SEO best practice
                    df.at[idx, 'SEO Description'] = new_desc
                    fixes_applied['seo_descriptions'] += 1
                    print(f"  Fixed: {row['Handle']}")
        
        # 2. FIX SEO TITLE LENGTH ISSUES
        print(f"\n2. FIXING SEO TITLE LENGTH ISSUES")
        print("-" * 50)
        
        for idx, row in df.iterrows():
            seo_title = str(row['SEO Title'])
            
            if len(seo_title) > 60:
                # Shorten while keeping brand
                product_title = str(row['Title'])
                brand_part = '| HeyZack'
                
                # Calculate available space for product title
                available_space = 60 - len(brand_part) - 3  # 3 for ' - '
                
                if len(product_title) > available_space:
                    # Truncate product title intelligently
                    shortened_title = truncate_title_smartly(product_title, available_space)
                    new_seo_title = f"{shortened_title} {brand_part}"
                else:
                    new_seo_title = f"{product_title} {brand_part}"
                
                df.at[idx, 'SEO Title'] = new_seo_title
                fixes_applied['seo_titles'] += 1
                print(f"  Fixed: {row['Handle']} ({len(seo_title)} -> {len(new_seo_title)} chars)")
        
        # 3. CLEAN UP TAGS
        print(f"\n3. CLEANING UP TAGS")
        print("-" * 50)
        
        for idx, row in df.iterrows():
            tags = str(row['Tags'])
            
            if pd.isna(row['Tags']) or tags.strip() == '' or tags == 'nan':
                # Generate tags from product data
                new_tags = generate_tags_from_product_data(row)
                df.at[idx, 'Tags'] = new_tags
                fixes_applied['tags_cleaned'] += 1
                print(f"  Generated tags: {row['Handle']}")
            else:
                # Clean existing tags
                cleaned_tags = clean_existing_tags(tags)
                if cleaned_tags != tags:
                    df.at[idx, 'Tags'] = cleaned_tags
                    fixes_applied['tags_cleaned'] += 1
                    print(f"  Cleaned tags: {row['Handle']}")
        
        # 4. FIX DUPLICATE CONTENT
        print(f"\n4. FIXING DUPLICATE CONTENT")
        print("-" * 50)
        
        # Group by duplicate SEO titles
        seo_title_groups = df.groupby('SEO Title')
        for title, group in seo_title_groups:
            if len(group) > 1:
                print(f"  Fixing {len(group)} products with duplicate SEO title: '{title[:50]}...'")
                
                for i, (idx, row) in enumerate(group.iterrows()):
                    if i > 0:  # Keep first one, modify others
                        product_title = str(row['Title'])
                        handle = str(row['Handle'])
                        
                        # Make unique by adding distinguishing feature
                        unique_feature = extract_unique_feature(row)
                        new_title = f"{product_title} {unique_feature} | HeyZack"
                        
                        df.at[idx, 'SEO Title'] = new_title
                        fixes_applied['duplicates_fixed'] += 1
        
        # Group by duplicate SEO descriptions
        seo_desc_groups = df.groupby('SEO Description')
        for desc, group in seo_desc_groups:
            if len(group) > 1:
                print(f"  Fixing {len(group)} products with duplicate SEO description")
                
                for i, (idx, row) in enumerate(group.iterrows()):
                    if i > 0:  # Keep first one, modify others
                        product_title = str(row['Title'])
                        key_features = str(row.get('Metafield: marketing.key_features', ''))
                        
                        new_desc = create_unique_seo_description(product_title, key_features, i)
                        df.at[idx, 'SEO Description'] = new_desc
                        fixes_applied['duplicates_fixed'] += 1
        
        # Clean emojis and encoded characters from all text fields
        print(f"\n5. CLEANING EMOJIS AND ENCODED CHARACTERS")
        print("-" * 50)
        
        text_columns = ['Title', 'Body (HTML)', 'SEO Title', 'SEO Description', 'Tags']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].apply(clean_emoji_and_encoded_chars)
                print(f"  Cleaned: {col}")
        
        # Clean metafield columns
        metafield_columns = [col for col in df.columns if col.startswith('Metafield:')]
        for col in metafield_columns:
            df[col] = df[col].apply(clean_emoji_and_encoded_chars)
            print(f"  Cleaned: {col}")
        
        # Save the fixed file
        output_file = 'smart_home_products_shopify_ready_FIXED.csv'
        df.to_csv(output_file, index=False)
        
        # Summary
        print(f"\n" + "=" * 60)
        print("CONTENT ROBUSTNESS FIXES COMPLETED")
        print("=" * 60)
        print(f"SEO descriptions fixed: {fixes_applied['seo_descriptions']}")
        print(f"SEO titles fixed: {fixes_applied['seo_titles']}")
        print(f"Tags cleaned: {fixes_applied['tags_cleaned']}")
        print(f"Duplicates resolved: {fixes_applied['duplicates_fixed']}")
        print(f"Emojis and encoded characters cleaned from all text fields")
        print(f"\nFixed file saved as: {output_file}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1

def create_specific_seo_description(title, key_features, benefits):
    """Create a specific, non-generic SEO description"""
    
    # Extract first key feature
    if key_features and key_features != 'nan':
        # Parse HTML or plain text features
        features_text = re.sub(r'<[^>]+>', '', key_features)
        features_list = [f.strip() for f in features_text.split('\n') if f.strip() and not f.strip().startswith('-')]
        if features_list:
            main_feature = features_list[0][:50]  # First feature, truncated
        else:
            main_feature = "advanced smart features"
    else:
        main_feature = "smart technology"
    
    # Create description
    desc = f"{title} with {main_feature}. Professional installation support & warranty included."
    
    # Ensure it's within SEO limits
    if len(desc) > 160:
        desc = f"{title} - {main_feature[:30]}. Free shipping & expert support."
    
    return desc

def truncate_title_smartly(title, max_length):
    """Intelligently truncate title while preserving key information"""
    
    if len(title) <= max_length:
        return title
    
    # Try to keep important words
    important_words = ['Smart', 'WiFi', 'Bluetooth', 'Camera', 'Switch', 'Sensor', 'Hub']
    
    words = title.split()
    result = []
    current_length = 0
    
    # First pass: add important words
    for word in words:
        if any(imp in word for imp in important_words):
            if current_length + len(word) + 1 <= max_length:
                result.append(word)
                current_length += len(word) + 1
    
    # Second pass: fill remaining space
    for word in words:
        if word not in result:
            if current_length + len(word) + 1 <= max_length:
                result.append(word)
                current_length += len(word) + 1
            else:
                break
    
    return ' '.join(result)

def clean_existing_tags(tags_str):
    """Clean and standardize existing tags"""
    
    tag_list = [tag.strip() for tag in tags_str.split(',')]
    cleaned_tags = []
    
    for tag in tag_list:
        # Skip empty or very short tags
        if len(tag.strip()) < 3:
            continue
            
        # Clean up the tag
        clean_tag = tag.strip()
        
        # Skip duplicates
        if clean_tag not in cleaned_tags:
            cleaned_tags.append(clean_tag)
    
    # Ensure we have at least 2 tags
    if len(cleaned_tags) < 2:
        cleaned_tags.append('Smart Home')
        cleaned_tags.append('IoT Device')
    
    return ', '.join(cleaned_tags[:8])  # Limit to 8 tags

def generate_tags_from_product_data(row):
    """Generate tags from product data when tags are missing"""
    
    tags = ['Smart Home']  # Base tag
    
    title = str(row['Title']).lower()
    
    # Add category-based tags
    if 'camera' in title:
        tags.extend(['Security Camera', 'Surveillance'])
    elif 'switch' in title:
        tags.extend(['Smart Switch', 'Home Automation'])
    elif 'sensor' in title:
        tags.extend(['Smart Sensor', 'Monitoring'])
    elif 'doorbell' in title:
        tags.extend(['Video Doorbell', 'Security'])
    elif 'light' in title or 'bulb' in title:
        tags.extend(['Smart Lighting', 'LED'])
    
    # Add connectivity tags
    if 'wifi' in title or 'wi-fi' in title:
        tags.append('Wi-Fi')
    if 'zigbee' in title:
        tags.append('Zigbee')
    if 'bluetooth' in title:
        tags.append('Bluetooth')
    
    return ', '.join(tags[:6])

def extract_unique_feature(row):
    """Extract a unique feature to differentiate duplicate titles"""
    
    handle = str(row['Handle'])
    title = str(row['Title'])
    
    # Look for distinguishing features in handle or title
    if 'indoor' in handle.lower():
        return '- Indoor'
    elif 'outdoor' in handle.lower():
        return '- Outdoor'
    elif '2k' in handle.lower() or '2k' in title.lower():
        return '- 2K'
    elif '4k' in handle.lower() or '4k' in title.lower():
        return '- 4K'
    elif 'battery' in handle.lower():
        return '- Battery Powered'
    elif 'solar' in handle.lower():
        return '- Solar'
    else:
        # Use part of handle as differentiator
        return f"- {handle.split('-')[-1].title()}"

def create_unique_seo_description(title, key_features, variant_num):
    """Create unique SEO description for duplicate content"""
    
    base_desc = f"{title} featuring "
    
    if key_features and key_features != 'nan':
        features_text = re.sub(r'<[^>]+>', '', key_features)
        features_list = [f.strip() for f in features_text.split('\n') if f.strip()]
        
        if len(features_list) > variant_num:
            feature = features_list[variant_num][:40]
        else:
            feature = "advanced smart capabilities"
    else:
        feature = "cutting-edge technology"
    
    desc = f"{base_desc}{feature}. Expert support & fast shipping available."
    
    # Ensure SEO length compliance
    if len(desc) > 160:
        desc = f"{title} - {feature[:30]}. Professional support included."
    
    return desc

def clean_emoji_and_encoded_chars(text):
    """Remove emojis and problematic encoded characters"""
    if pd.isna(text):
        return text
    
    # Remove emojis using regex
    emoji_pattern = re.compile("["
                               u"\U0001F600-\U0001F64F"  # emoticons
                               u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                               u"\U0001F680-\U0001F6FF"  # transport & map symbols
                               u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                               u"\U00002702-\U000027B0"
                               u"\U000024C2-\U0001F251"
                               "]+", flags=re.UNICODE)
    
    text = emoji_pattern.sub('', text)
    
    # Remove diamond bullets and replace with standard bullets
    text = text.replace('🔹', '•')
    text = text.replace('◆', '•')
    text = text.replace('▪', '•')
    text = text.replace('▫', '•')
    
    # Remove other emojis and symbols
    text = text.replace('🏆', '')
    text = text.replace('✅', '')
    text = text.replace('📱', '')
    text = text.replace('🔒', '')
    text = text.replace('💡', '')
    text = text.replace('🛡️', '')
    text = text.replace('🏠', '')
    
    # Remove any remaining Unicode symbols that could cause issues
    text = re.sub(r'[^\x00-\x7F]+', '', text)  # Remove non-ASCII characters
    
    # Clean up extra spaces and pipes
    text = re.sub(r'\s*\|\s*', ' | ', text)  # Standardize pipe spacing
    text = ' '.join(text.split())  # Remove extra whitespace
    
    return text

if __name__ == "__main__":
    sys.exit(fix_content_robustness())