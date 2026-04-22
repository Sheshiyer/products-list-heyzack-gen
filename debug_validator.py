#!/usr/bin/env python3
"""
Debug Validator - Trace validator logic to identify validation failure cause
"""

import pandas as pd

def debug_validator_logic(csv_file: str):
    """Debug the validator logic step by step"""
    print("🔍 Debug Validator Logic")
    print("=" * 50)
    
    # Load data
    df = pd.read_csv(csv_file)
    print(f"✅ Loaded CSV: {len(df)} rows, {len(df.columns)} columns")
    
    # Find metafield columns
    metafield_columns = [col for col in df.columns if col.startswith('Metafield:')]
    print(f"✅ Found {len(metafield_columns)} metafield columns")
    
    # Focus on two-way audio column
    two_way_audio_col = None
    for col in metafield_columns:
        if 'user_experience.two_way_audio' in col:
            two_way_audio_col = col
            break
    
    if not two_way_audio_col:
        print("❌ Two-way audio column not found!")
        return
    
    print(f"🎯 Target column: {two_way_audio_col}")
    
    # Extract metafield key
    metafield_key = two_way_audio_col.replace('Metafield: ', '').split(' [')[0]
    print(f"🔑 Extracted key: {metafield_key}")
    
    # Define expected patterns (same as validator)
    content_patterns = {
        'user_experience.two_way_audio': ['two-way audio', 'communication', 'talk', 'audio', 'conversation']
    }
    
    expected_patterns = content_patterns.get(metafield_key, [])
    print(f"📋 Expected patterns: {expected_patterns}")
    
    # Check content for each row
    print("\n🔍 Checking content for each row:")
    alignment_issues = 0
    
    for idx, content in enumerate(df[two_way_audio_col]):
        if pd.isna(content) or content == '':
            print(f"   Row {idx + 2}: MISSING CONTENT")
            continue
        
        content_str = str(content).lower()
        print(f"   Row {idx + 2}: {content_str[:80]}...")
        
        # Check pattern matches (same logic as validator)
        pattern_matches = sum(1 for pattern in expected_patterns if pattern.lower() in content_str)
        print(f"      Pattern matches: {pattern_matches}")
        
        if pattern_matches == 0:
            alignment_issues += 1
            print(f"      ❌ ALIGNMENT ISSUE: No patterns matched")
            
            # Debug: Show which patterns were checked
            for pattern in expected_patterns:
                found = pattern.lower() in content_str
                print(f"         '{pattern}' in content: {found}")
        else:
            print(f"      ✅ VALID: {pattern_matches} patterns matched")
        
        # Only check first 3 rows for debugging
        if idx >= 2:
            break
    
    print(f"\n📊 Debug Summary:")
    print(f"   Total alignment issues found: {alignment_issues}")
    print(f"   Expected patterns: {expected_patterns}")
    print(f"   Metafield key: {metafield_key}")

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python debug_validator.py <csv_file>")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    debug_validator_logic(csv_file)

if __name__ == "__main__":
    main()