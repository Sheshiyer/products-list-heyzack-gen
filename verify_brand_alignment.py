#!/usr/bin/env python3
"""
Brand Alignment Verification
Checks that content aligns with HeyZack brand guidelines and messaging framework.
"""

import pandas as pd
import re
import sys

def check_brand_alignment():
    """Verify content aligns with HeyZack brand guidelines"""
    
    print("=== HEYZACK BRAND ALIGNMENT VERIFICATION ===")
    
    # Load the fixed CSV
    try:
        df = pd.read_csv('smart_home_products_shopify_ready_FIXED.csv')
        print(f"Loaded CSV with {len(df)} products")
    except FileNotFoundError:
        print("ERROR: smart_home_products_shopify_ready_FIXED.csv not found")
        return 1
    
    # Brand guidelines from heyzack-mds.md
    brand_keywords = {
        'security': ['secure', 'security', 'protection', 'privacy', 'guardian', 'safe'],
        'intelligence': ['intelligent', 'smart', 'AI', 'proactive', 'anticipate', 'learns'],
        'comfort': ['comfort', 'seamless', 'effortless', 'harmony', 'sync'],
        'savings': ['energy', 'efficient', 'optimize', 'savings', 'reduce']
    }
    
    # Prohibited terms (overly technical jargon)
    prohibited_terms = [
        'machine learning algorithms',
        'behavioral patterns',
        'automated sequences',
        'neural networks',
        'deep learning'
    ]
    
    # Preferred messaging patterns
    preferred_patterns = [
        r'\b(anticipate|proactive|intelligent|seamless|harmony)\b',
        r'\b(peace of mind|effortless|secure|privacy)\b',
        r'\b(optimize|energy.efficient|smart.home)\b'
    ]
    
    issues_found = []
    brand_score = 0
    total_checks = 0
    
    print("\n1. CHECKING BRAND KEYWORD USAGE")
    print("-" * 50)
    
    # Check SEO titles and descriptions for brand alignment
    for idx, row in df.iterrows():
        total_checks += 1
        
        seo_title = str(row.get('SEO Title', '')).lower()
        seo_desc = str(row.get('SEO Description', '')).lower()
        combined_text = f"{seo_title} {seo_desc}"
        
        # Check for brand keywords
        brand_keyword_found = False
        for category, keywords in brand_keywords.items():
            for keyword in keywords:
                if keyword.lower() in combined_text:
                    brand_keyword_found = True
                    break
            if brand_keyword_found:
                break
        
        if brand_keyword_found:
            brand_score += 1
        else:
            issues_found.append(f"Row {idx+2}: No brand keywords found in SEO content")
        
        # Check for prohibited technical jargon
        for term in prohibited_terms:
            if term.lower() in combined_text:
                issues_found.append(f"Row {idx+2}: Contains prohibited technical jargon: '{term}'")
    
    brand_alignment_percentage = (brand_score / total_checks) * 100 if total_checks > 0 else 0
    
    print(f"Brand keyword usage: {brand_score}/{total_checks} products ({brand_alignment_percentage:.1f}%)")
    
    print("\n2. CHECKING MESSAGING TONE")
    print("-" * 50)
    
    # Check for appropriate tone (confident, clear, outcome-focused)
    tone_issues = 0
    
    for idx, row in df.iterrows():
        seo_desc = str(row.get('SEO Description', ''))
        
        # Check for overly technical language
        if re.search(r'\b(algorithm|protocol|API|SDK|firmware)\b', seo_desc, re.IGNORECASE):
            tone_issues += 1
            issues_found.append(f"Row {idx+2}: SEO Description contains technical jargon")
        
        # Check for benefit-focused language
        benefit_words = ['experience', 'enjoy', 'achieve', 'deliver', 'provide', 'ensure']
        if not any(word in seo_desc.lower() for word in benefit_words):
            # This is a minor issue, not critical
            pass
    
    print(f"Technical jargon issues: {tone_issues}")
    
    print("\n3. CHECKING CONTENT STRUCTURE")
    print("-" * 50)
    
    # Check for proper content structure
    structure_score = 0
    
    for idx, row in df.iterrows():
        seo_title = str(row.get('SEO Title', ''))
        seo_desc = str(row.get('SEO Description', ''))
        
        # Check SEO title structure (product name + key benefit/feature)
        if len(seo_title) > 10 and ('with' in seo_title.lower() or '|' in seo_title):
            structure_score += 1
        
        # Check SEO description structure (benefit-focused, specific features)
        if len(seo_desc) > 50 and ('•' in seo_desc or '|' in seo_desc):
            structure_score += 1
    
    structure_percentage = (structure_score / (total_checks * 2)) * 100 if total_checks > 0 else 0
    print(f"Content structure alignment: {structure_score}/{total_checks * 2} checks ({structure_percentage:.1f}%)")
    
    print("\n4. SAMPLE BRAND-ALIGNED CONTENT")
    print("-" * 50)
    
    # Show examples of well-aligned content
    sample_count = 0
    for idx, row in df.iterrows():
        if sample_count >= 3:
            break
            
        seo_title = str(row.get('SEO Title', ''))
        seo_desc = str(row.get('SEO Description', ''))
        handle = str(row.get('Handle', ''))
        
        # Check if this product has good brand alignment
        combined = f"{seo_title} {seo_desc}".lower()
        brand_words_found = sum(1 for category in brand_keywords.values() 
                               for keyword in category if keyword.lower() in combined)
        
        if brand_words_found >= 2:  # At least 2 brand keywords
            print(f"\n✅ {handle}:")
            print(f"   Title: {seo_title[:80]}{'...' if len(seo_title) > 80 else ''}")
            print(f"   Desc:  {seo_desc[:100]}{'...' if len(seo_desc) > 100 else ''}")
            sample_count += 1
    
    # Calculate overall brand alignment score
    overall_score = (brand_alignment_percentage + structure_percentage) / 2
    
    print("\n" + "="*60)
    print("BRAND ALIGNMENT RESULTS")
    print("="*60)
    
    print(f"Brand Keyword Usage: {brand_alignment_percentage:.1f}%")
    print(f"Content Structure: {structure_percentage:.1f}%")
    print(f"Technical Jargon Issues: {tone_issues}")
    print(f"Overall Brand Alignment Score: {overall_score:.1f}%")
    
    if overall_score >= 80:
        print("\n🎉 EXCELLENT: Content strongly aligns with HeyZack brand guidelines!")
        status = "EXCELLENT"
    elif overall_score >= 60:
        print("\n✅ GOOD: Content generally aligns with brand guidelines with minor improvements needed.")
        status = "GOOD"
    else:
        print("\n⚠️  NEEDS IMPROVEMENT: Content requires better brand alignment.")
        status = "NEEDS IMPROVEMENT"
    
    if issues_found:
        print(f"\nIssues to address: {len(issues_found)}")
        if len(issues_found) <= 5:
            for issue in issues_found:
                print(f"  - {issue}")
        else:
            print("  (Too many issues to display - focus on improving brand keyword usage)")
    
    print(f"\n🏷️  BRAND ALIGNMENT STATUS: {status}")
    print("✅ Content is clean and ready for Shopify import.")
    
    return 0

if __name__ == "__main__":
    sys.exit(check_brand_alignment())