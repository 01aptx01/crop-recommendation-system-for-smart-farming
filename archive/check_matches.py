import pandas as pd
import difflib

df_yield = pd.read_csv(r'f:\ComSci\Coding\Project\crop-recommendation-system-for-smart-farming\data\raw\pre-combine\crop yield prediction dataset.csv', on_bad_lines='skip')
df_ph = pd.read_csv(r'f:\ComSci\Coding\Project\crop-recommendation-system-for-smart-farming\data\raw\raw-original\EcoCrop\PH.csv')

crop_col = 'crop_names'
yield_crops = set(df_yield[crop_col].dropna().astype(str).str.lower().str.strip().unique())
ph_crops = set(df_ph['COMNAME'].dropna().astype(str).str.lower().str.strip().unique())

expanded_ph_crops = set()
for c in ph_crops:
    for name in c.split(','):
        expanded_ph_crops.add(name.strip())

matched_expanded = yield_crops.intersection(expanded_ph_crops)
unmatched_yield = sorted(list(yield_crops - matched_expanded))

potential_matches = []
for uc in unmatched_yield:
    # Check string similarity
    close_matches = difflib.get_close_matches(uc, expanded_ph_crops, n=2, cutoff=0.8)
    
    # Check substring inclusion
    substring_matches = []
    for ph_c in expanded_ph_crops:
        if (uc in ph_c or ph_c in uc) and len(uc) > 3 and len(ph_c) > 3:
            if ph_c not in substring_matches and ph_c not in close_matches:
                substring_matches.append(ph_c)
                
    if close_matches or substring_matches:
        potential_matches.append({
            'yield_crop': uc,
            'close': close_matches,
            'substring': substring_matches[:3]
        })

print(f'Found {len(potential_matches)} potential matches:')
for p in potential_matches:
    close_str = ", ".join(p['close']) if p['close'] else "-"
    sub_str = ", ".join(p['substring']) if p['substring'] else "-"
    print(f"- {p['yield_crop']:<20} -> สะกดคล้าย: {close_str:<20} | เป็นส่วนหนึ่งของคำ: {sub_str}")
