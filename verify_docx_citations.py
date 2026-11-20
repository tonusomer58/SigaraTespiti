import docx

doc_paths = [
    "Yazilim_Analizi_Proje_Odevi_Omer_Tonus.docx",
    "Yazilim_Analizi_Proje_Odevi_Melih_Basaran.docx",
    "Yazilim_Analizi_Proje_Odevi_Emirhan_Koc.docx",
    "Yazilim_Analizi_Proje_Odevi_Burak_Akdemir.docx"
]

for p in doc_paths:
    d = docx.Document(p)
    # Collect all text
    p_text = " ".join([para.text for para in d.paragraphs])
    table_text = " ".join([cell.text for t in d.tables for r in t.rows for cell in r.cells])
    full_text = p_text + " " + table_text

    found_refs = [i for i in range(1, 23) if f"[{i}]" in full_text]
    
    # Check if (GÖKBÖRÜ) is inside the tasks table
    has_gokboru_in_tasks = False
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                if "Kimler Tarafından Gerçekleştirileceği" in c.text and "(GÖKBÖRÜ)" in c.text:
                    has_gokboru_in_tasks = True

    print(f"File: {p}")
    print(f"  - In-text Citations Found: {len(found_refs)}/22 (References: {found_refs[0]}..{found_refs[-1]})")
    print(f"  - '(GÖKBÖRÜ)' in Task Assignment Column: {has_gokboru_in_tasks}")
    print(f"  - Total paragraphs: {len(d.paragraphs)}, Total tables: {len(d.tables)}")
    print()

