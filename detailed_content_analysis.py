#!/usr/bin/env python3
import pandas as pd
import re
from collections import Counter

def analyze_content_robustness():
    try:
        df = pd.read_csv('smart_home_products_shopify_ready_final.csv')
        
        print("=== CONTENT ROBUSTNESS ANALYSIS ===")
        print(f"Total products: {len(df)}\n")
        
        # 1. TAG ANALYSIS
        print("1. TAG QUALITY ANALYSIS")
        print("-" * 40)
        
        tag_issues = []
        unique_tags = set()
        
        for idx, tags in enumerate(df['Tags']):
            if pd.isna(tags) or tags.strip() == '':
                tag_issues.append(f"Row {idx+1}: Empty tags")
            else:
                tag_list = [tag.strip() for tag in str(tags).split(',')]
                unique_tags.update(tag_list)
                
                # Check for issues
                if len(tag_list) < 2:
                    tag_issues.append(f"Row {idx+1}: Too few tags ({len(tag_list)})")
                if len(tag_list) > 10:
                    tag_issues.append(f"Row {idx+1}: Too many tags ({len(tag_list)})")
                
                # Check for generic/weak tags
                weak_tags = [tag for tag in tag_list if len(tag.strip()) < 3]
                if weak_tags:
                    tag_issues.append(f"Row {idx+1}: Weak tags: {weak_tags}")
        
        print(f"Unique tags found: {len(unique_tags)}")
        print(f"Tag issues found: {len(tag_issues)}")
        if tag_issues[:5]:  # Show first 5 issues
            for issue in tag_issues[:5]:
                print(f"  - {issue}")
        
        # Most common tags
        all_tags = []
        for tags in df['Tags'].dropna():
            all_tags.extend([tag.strip() for tag in str(tags).split(',')])
        
        tag_counts = Counter(all_tags)
        print(f"\nTop 10 most common tags:")
        for tag, count in tag_counts.most_common(10):
            print(f"  {tag:30} ({count} products)")
        
        # 2. SEO TITLE ANALYSIS
        print("\n2. SEO TITLE ANALYSIS")
        print("-" * 40)
        
        seo_title_issues = []
        for idx, title in enumerate(df['SEO Title']):
            if pd.isna(title) or title.strip() == '':
                seo_title_issues.append(f"Row {idx+1}: Empty SEO title")
            else:
                title_str = str(title)
                if len(title_str) < 30:
                    seo_title_issues.append(f"Row {idx+1}: SEO title too short ({len(title_str)} chars)")
                if len(title_str) > 60:
                    seo_title_issues.append(f"Row {idx+1}: SEO title too long ({len(title_str)} chars)")
                if '|' not in title_str:
                    seo_title_issues.append(f"Row {idx+1}: Missing brand separator")
                if not re.search(r'[A-Z]', title_str):
                    seo_title_issues.append(f"Row {idx+1}: No capitalization")
        
        print(f"SEO title issues: {len(seo_title_issues)}")
        if seo_title_issues[:5]:
            for issue in seo_title_issues[:5]:
                print(f"  - {issue}")
        
        # 3. SEO DESCRIPTION ANALYSIS
        print("\n3. SEO DESCRIPTION ANALYSIS")
        print("-" * 40)
        
        seo_desc_issues = []
        for idx, desc in enumerate(df['SEO Description']):
            if pd.isna(desc) or desc.strip() == '':
                seo_desc_issues.append(f"Row {idx+1}: Empty SEO description")
            else:
                desc_str = str(desc)
                if len(desc_str) < 120:
                    seo_desc_issues.append(f"Row {idx+1}: SEO desc too short ({len(desc_str)} chars)")
                if len(desc_str) > 160:
                    seo_desc_issues.append(f"Row {idx+1}: SEO desc too long ({len(desc_str)} chars)")
                if desc_str.count('.') < 1:
                    seo_desc_issues.append(f"Row {idx+1}: No sentence structure")
                
                # Check for template patterns
                if desc_str.startswith('Discover the') and 'advanced' in desc_str:
                    seo_desc_issues.append(f"Row {idx+1}: Generic template detected")
        
        print(f"SEO description issues: {len(seo_desc_issues)}")
        if seo_desc_issues[:5]:
            for issue in seo_desc_issues[:5]:
                print(f"  - {issue}")
        
        # 4. METAFIELD CONTENT QUALITY
        print("\n4. METAFIELD CONTENT QUALITY")
        print("-" * 40)
        
        key_metafields = {
            'Metafield: marketing.key_features': 'Key Features',
            'Metafield: seo.primary_keywords': 'Primary Keywords',
            'Metafield: seo.longtail_keywords': 'Long-tail Keywords',
            'Metafield: marketing.hero_headline': 'Hero Headlines'
        }
        
        for col, name in key_metafields.items():
            if col in df.columns:
                empty_count = df[col].isna().sum()
                avg_length = df[col].dropna().astype(str).str.len().mean()
                print(f"{name:20} | Empty: {empty_count:2d} | Avg Length: {avg_length:.0f} chars")
        
        # 5. CONTENT UNIQUENESS CHECK
        print("\n5. CONTENT UNIQUENESS ANALYSIS")
        print("-" * 40)
        
        # Check for duplicate SEO titles
        seo_title_dupes = df['SEO Title'].value_counts()
        dupes = seo_title_dupes[seo_title_dupes > 1]
        print(f"Duplicate SEO titles: {len(dupes)}")
        
        # Check for duplicate descriptions
        seo_desc_dupes = df['SEO Description'].value_counts()
        desc_dupes = seo_desc_dupes[seo_desc_dupes > 1]
        print(f"Duplicate SEO descriptions: {len(desc_dupes)}")
        
        if len(dupes) > 0:
            print("\nDuplicate SEO titles found:")
            for title, count in dupes.head(3).items():
                print(f"  '{title}' appears {count} times")
        
        # 6. RECOMMENDATIONS
        print("\n6. ROBUSTNESS RECOMMENDATIONS")
        print("=" * 50)
        
        total_issues = len(tag_issues) + len(seo_title_issues) + len(seo_desc_issues)
        
        if total_issues == 0:
            print("✅ EXCELLENT: No major content issues detected!")
        elif total_issues < 10:
            print("⚠️  GOOD: Minor issues found, easy fixes needed")
        elif total_issues < 25:
            print("🔧 MODERATE: Several issues need attention")
        else:
            print("🚨 NEEDS WORK: Many issues require systematic fixes")
        
        print(f"\nIssue Summary:")
        print(f"  Tag issues: {len(tag_issues)}")
        print(f"  SEO title issues: {len(seo_title_issues)}")
        print(f"  SEO description issues: {len(seo_desc_issues)}")
        print(f"  Duplicate content: {len(dupes) + len(desc_dupes)}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    analyze_content_robustness()