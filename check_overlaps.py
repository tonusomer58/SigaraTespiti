import pptx

prs = pptx.Presentation("GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx")
overlaps_found = 0

for s_idx, slide in enumerate(prs.slides, 1):
    cards = []
    for shape in slide.shapes:
        if shape.has_text_frame and shape.text_frame.text.strip():
            cards.append({
                "left": shape.left.inches,
                "top": shape.top.inches,
                "width": shape.width.inches,
                "height": shape.height.inches,
                "first_words": shape.text_frame.text[:30].replace("\n", " ")
            })
    for i in range(len(cards)):
        for j in range(i + 1, len(cards)):
            c1, c2 = cards[i], cards[j]
            h_overlap = max(0, min(c1['left'] + c1['width'], c2['left'] + c2['width']) - max(c1['left'], c2['left']))
            v_overlap = max(0, min(c1['top'] + c1['height'], c2['top'] + c2['height']) - max(c1['top'], c2['top']))
            if h_overlap > 0.5 and v_overlap > 0.1:
                print(f"Slide {s_idx:2d} OVERLAP: '{c1['first_words']}' with '{c2['first_words']}'")
                overlaps_found += 1

if overlaps_found == 0:
    print(f"PERFECT: ZERO SHAPE OVERLAPS DETECTED ACROSS ALL {len(prs.slides)} SLIDES!")
else:
    print(f"Total overlaps: {overlaps_found}")
