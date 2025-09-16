#!/usr/bin/env python3
import pandas as pd
import re
from collections import Counter

def verify_content_fixes():
    """Verify that the content robustness fixes were successful"""
    
    try:
        # Read both files for comparison
        original_df = pd.read_csv('smart_home_products_shopify_ready_final.csv')
        fixed_df = pd.read_csv('smart_home_products_shopify_ready_FIXED.csv')
        
        print("=== CONTENT ROBUSTNESS VERIFICATION ===")
        print(f"Original products: {len(original_df)}")
        print(f"Fixed products: {len(fixed_df)}\n")
        
        # 1. SEO DESCRIPTION ANALYSIS
        print("1. SEO DESCRIPTION IMPROVEMENTS")
        print("-" * 50)
        
        # Count generic templates
        original_generic = 0
        fixed_generic = 0
        
        for desc in original_df['SEO Description']:
            if pd.notna(desc) and str(desc).startswith('Discover the') and 'advanced' in str(desc):
                original_generic += 1
        
        for desc in fixed_df['SEO Description']:
            if pd.notna(desc) and str(desc).startswith('Discover the') and 'advanced' in str(desc):
                fixed_generic += 1
        
        print(f"Generic templates - Original: {original_generic}, Fixed: {fixed_generic}")
        print(f"Improvement: {original_generic - fixed_generic} templates replaced")
        
        # Check length compliance
        original_long_desc = sum(1 for desc in original_df['SEO Description'] if pd.notna(desc) and len(str(desc)) > 160)
        fixed_long_desc = sum(1 for desc in fixed_df['SEO Description'] if pd.notna(desc) and len(str(desc)) > 160)
        
        print(f"Long descriptions (>160 chars) - Original: {original_long_desc}, Fixed: {fixed_long_desc}")
        
        # 2. SEO TITLE ANALYSIS
        print("\n2. SEO TITLE IMPROVEMENTS")
        print("-" * 50)
        
        original_long_titles = sum(1 for title in original_df['SEO Title'] if pd.notna(title) and len(str(title)) > 60)
        fixed_long_titles = sum(1 for title in fixed_df['SEO Title'] if pd.notna(title) and len(str(title)) > 60)
        
        print(f"Long titles (>60 chars) - Original: {original_long_titles}, Fixed: {fixed_long_titles}")
        print(f"Improvement: {original_long_titles - fixed_long_titles} titles optimized")
        
        # 3. DUPLICATE CONTENT ANALYSIS
        print("\n3. DUPLICATE CONTENT IMPROVEMENTS")
        print("-" * 50)
        
        # SEO Title duplicates
        original_title_dupes = original_df['SEO Title'].value_counts()
        original_dupes = len(original_title_dupes[original_title_dupes > 1])
        
        fixed_title_dupes = fixed_df['SEO Title'].value_counts()
        fixed_dupes = len(fixed_title_dupes[fixed_title_dupes > 1])
        
        print(f"Duplicate SEO titles - Original: {original_dupes}, Fixed: {fixed_dupes}")
        
        # SEO Description duplicates
        original_desc_dupes = original_df['SEO Description'].value_counts()
        original_desc_dupes_count = len(original_desc_dupes[original_desc_dupes > 1])
        
        fixed_desc_dupes = fixed_df['SEO Description'].value_counts()
        fixed_desc_dupes_count = len(fixed_desc_dupes[fixed_desc_dupes > 1])
        
        print(f"Duplicate SEO descriptions - Original: {original_desc_dupes_count}, Fixed: {fixed_desc_dupes_count}")
        
        # 4. TAG QUALITY ANALYSIS
        print("\n4. TAG QUALITY IMPROVEMENTS")
        print("-" * 50)
        
        # Count empty tags
        original_empty_tags = sum(1 for tags in original_df['Tags'] if pd.isna(tags) or str(tags).strip() == '' or str(tags) == 'nan')
        fixed_empty_tags = sum(1 for tags in fixed_df['Tags'] if pd.isna(tags) or str(tags).strip() == '' or str(tags) == 'nan')
        
        print(f"Empty tags - Original: {original_empty_tags}, Fixed: {fixed_empty_tags}")
        
        # Sample improved content
        print("\n5. SAMPLE IMPROVEMENTS")
        print("-" * 50)
        
        # Show a few examples of improvements
        for i in range(min(3, len(fixed_df))):
            handle = fixed_df.iloc[i]['Handle']
            original_desc = original_df.iloc[i]['SEO Description']
            fixed_desc = fixed_df.iloc[i]['SEO Description']
            
            if str(original_desc) != str(fixed_desc):
                print(f"\nProduct: {handle}")
                print(f"Original: {str(original_desc)[:80]}...")
                print(f"Fixed:    {str(fixed_desc)[:80]}...")
        
        # 6. OVERALL ASSESSMENT
        print("\n6. OVERALL ROBUSTNESS ASSESSMENT")
        print("=" * 60)
        
        total_improvements = (
            (original_generic - fixed_generic) +
            (original_long_titles - fixed_long_titles) +
            (original_dupes - fixed_dupes) +
            (original_empty_tags - fixed_empty_tags)
        )
        
        print(f"Total improvements made: {total_improvements}")
        
        if total_improvements > 100:
            print("✅ EXCELLENT: Major robustness improvements achieved!")
        elif total_improvements > 50:
            print("✅ GOOD: Significant improvements made")
        elif total_improvements > 20:
            print("⚠️  MODERATE: Some improvements made")
        else:
            print("🔧 MINIMAL: Limited improvements detected")
        
        # Quality score
        remaining_issues = fixed_long_titles + fixed_dupes + fixed_empty_tags + fixed_generic
        quality_score = max(0, 100 - (remaining_issues * 2))
        
        print(f"\nContent Quality Score: {quality_score}/100")
        
        if quality_score >= 90:
            print("🏆 READY FOR SHOPIFY IMPORT")
        elif quality_score >= 75:
            print("✅ GOOD QUALITY - Minor tweaks recommended")
        elif quality_score >= 60:
            print("⚠️  ACCEPTABLE - Some issues remain")
        else:
            print("🚨 NEEDS MORE WORK")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == "__main__":
    verify_content_fixes()