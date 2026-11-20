# -*- coding: utf-8 -*-
"""
Rapor Üretim Motoru: 4 Ekip Üyesi İçin Bireyselleştirilmiş ve Tam Kapsamlı Proje Dosyaları
GÖKBÖRÜ Takımı | Bilgisayar Mühendisliği Bölümü
"""

import os
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from copy import deepcopy

from content_data import PROJE_BASLIGI, PROJE_BASLIGI_EN, KURUM, UYELER, MEMBERS
from content_sections import (
    OZET_TR, KEYWORDS_TR, OZET_EN, KEYWORDS_EN,
    OZGUN_DEGER_METNI, AMAC_HEDEFLER_METNI, YONTEM_METNI,
    LITERATUR_METNI, YAYGIN_ETKI_METNI, DIGER_KONULAR_METNI
)
from content_tables_and_ek import (
    IS_ZAMAN_ROWS, IS_PAKETLERI, RISK_TABLOSU, SWOT_TABLOSU,
    ARASTIRMA_OLANAKLARI, ONGORULEN_CIKTILAR, PAYLASIM_YAYILIM,
    KALKINMA_PLANI_ETKILERI, KAYNAKLAR_APA, BUTCE_TABLOSU,
    EK3_EKIP_PROJELERI, EK6_SUNUM_PLANI
)

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def clean_cell(cell):
    for p in cell.paragraphs:
        p.text = ''
    while len(cell.paragraphs) > 1:
        p_elem = cell.paragraphs[-1]._p
        p_elem.getparent().remove(p_elem)

def add_para_to_cell(cell, text="", bold=False, italic=False, size_pt=9.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=1.5, space_after=1.5, line_spacing=1.15):
    if len(cell.paragraphs) == 1 and cell.paragraphs[0].text == '':
        p = cell.paragraphs[0]
    else:
        p = cell.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.name = 'Calibri'
        run.font.size = Pt(size_pt)
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def add_runs_to_cell(cell, runs_list, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=1.5, space_after=1.5, line_spacing=1.15):
    if len(cell.paragraphs) == 1 and cell.paragraphs[0].text == '':
        p = cell.paragraphs[0]
    else:
        p = cell.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    for (text, bold, italic, size_pt) in runs_list:
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.name = 'Calibri'
        run.font.size = Pt(size_pt)
        run.font.color.rgb = RGBColor(0, 0, 0)
    return p

def fill_multiline_text_to_cell(cell, text, default_size=9.5, default_bold=False):
    clean_cell(cell)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    lines = text.strip().split('\n')
    for line in lines:
        line_s = line.strip()
        if not line_s:
            add_para_to_cell(cell, "", size_pt=4, space_before=1, space_after=1)
            continue
        
        if line_s.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', 'Projenin Temel Amacı:', 'Ölçülebilir ve Somut Alt Hedefler:', 'Literatür Değerlendirmesi:')):
            add_para_to_cell(cell, line_s, bold=True, size_pt=10, space_before=4, space_after=2)
        elif line_s.startswith(('•', 'a)', 'b)', 'c)', 'd)')):
            parts = line_s.split(':', 1)
            if len(parts) == 2 and len(parts[0]) < 50:
                add_runs_to_cell(cell, [
                    (parts[0] + ": ", True, False, default_size),
                    (parts[1].strip(), False, False, default_size)
                ], space_before=1.5, space_after=1.5)
            else:
                add_para_to_cell(cell, line_s, bold=False, size_pt=default_size, space_before=1.5, space_after=1.5)
        else:
            add_para_to_cell(cell, line_s, bold=default_bold, size_pt=default_size, space_before=1.5, space_after=1.5)

def build_member_document(template_path, member_key, member_info):
    print(f"\n--- Generating Document for: {member_key} ({member_info['file_name']}) ---")
    doc = docx.Document(template_path)
    
    orig_tables = list(doc.tables)

    # 1. TABLE 0: Header & Personal Info
    tbl0 = orig_tables[0]
    clean_cell(tbl0.rows[0].cells[0])
    add_runs_to_cell(tbl0.rows[0].cells[0], [
        ("Proje Başlığı: ", True, False, 10),
        (PROJE_BASLIGI, False, False, 10)
    ])
    clean_cell(tbl0.rows[1].cells[0])
    add_runs_to_cell(tbl0.rows[1].cells[0], [
        ("Proje Yürütücüsü: ", True, False, 10),
        (member_info["yurutucu_text"], False, False, 10)
    ])
    clean_cell(tbl0.rows[2].cells[0])
    add_runs_to_cell(tbl0.rows[2].cells[0], [
        ("Projenin Yürütüleceği Kurum/Kuruluş: ", True, False, 10),
        (KURUM, False, False, 10)
    ])
    clean_cell(tbl0.rows[3].cells[0])
    add_runs_to_cell(tbl0.rows[3].cells[0], [
        ("Projenin Üyeleri: ", True, False, 10),
        (UYELER, False, False, 10)
    ])
    clean_cell(tbl0.rows[4].cells[0])
    add_para_to_cell(tbl0.rows[4].cells[0], "Kişisel Bilgileriniz ve Projedeki Göreviniz:", bold=True, size_pt=10, space_after=3)
    fill_multiline_text_to_cell(tbl0.rows[4].cells[0], member_info["kisisel_bilgi_ve_gorev"], default_size=9.5)

    # 2. TABLE 1: Türkçe Özet
    tbl1 = orig_tables[1]
    clean_cell(tbl1.rows[0].cells[0])
    add_runs_to_cell(tbl1.rows[0].cells[0], [
        ("Başlık: ", True, False, 10),
        (PROJE_BASLIGI, False, False, 10)
    ])
    clean_cell(tbl1.rows[1].cells[0])
    add_para_to_cell(tbl1.rows[1].cells[0], "Proje Özeti:", bold=True, size_pt=10, space_after=3)
    for p_text in OZET_TR.split('\n\n'):
        add_para_to_cell(tbl1.rows[1].cells[0], p_text.strip(), bold=False, size_pt=9.5, space_before=2, space_after=3)
    clean_cell(tbl1.rows[2].cells[0])
    add_runs_to_cell(tbl1.rows[2].cells[0], [
        ("Anahtar Kelimeler: ", True, False, 10),
        (KEYWORDS_TR, False, False, 9.5)
    ])

    # 3. TABLE 2: İngilizce Özet
    tbl2 = orig_tables[2]
    clean_cell(tbl2.rows[0].cells[0])
    add_runs_to_cell(tbl2.rows[0].cells[0], [
        ("Name: ", True, False, 10),
        (PROJE_BASLIGI_EN, False, False, 10)
    ])
    clean_cell(tbl2.rows[1].cells[0])
    add_para_to_cell(tbl2.rows[1].cells[0], "Abstract:", bold=True, size_pt=10, space_after=3)
    for p_text in OZET_EN.split('\n\n'):
        add_para_to_cell(tbl2.rows[1].cells[0], p_text.strip(), bold=False, size_pt=9.5, space_before=2, space_after=3)
    clean_cell(tbl2.rows[2].cells[0])
    add_runs_to_cell(tbl2.rows[2].cells[0], [
        ("Keywords: ", True, False, 10),
        (KEYWORDS_EN, False, False, 9.5)
    ])

    # 4. TABLE 3: Özgün Değer
    fill_multiline_text_to_cell(orig_tables[3].rows[0].cells[0], OZGUN_DEGER_METNI, default_size=9.5)

    # 5. TABLE 4: Amaç ve Hedefler
    fill_multiline_text_to_cell(orig_tables[4].rows[0].cells[0], AMAC_HEDEFLER_METNI, default_size=9.5)

    # 6. TABLE 5: Yöntem
    fill_multiline_text_to_cell(orig_tables[5].rows[0].cells[0], YONTEM_METNI, default_size=9.5)

    # 7. TABLE 6: Literatür Taraması (En az 22 kaynak atıflı)
    fill_multiline_text_to_cell(orig_tables[6].rows[0].cells[0], LITERATUR_METNI, default_size=9.5)

    # 8. TABLE 7: İş-Zaman Çizelgesi (Gantt Chart - 6 İş Paketi, 14 Ay)
    tbl7 = orig_tables[7]
    for r_idx, ip_data in enumerate(IS_ZAMAN_ROWS):
        row = tbl7.rows[r_idx + 2]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], ip_data["no"], bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        clean_cell(row.cells[1])
        add_para_to_cell(row.cells[1], ip_data["ad"], bold=False, size_pt=8.5)
        clean_cell(row.cells[2])
        add_para_to_cell(row.cells[2], ip_data["onem"], bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        clean_cell(row.cells[3])
        add_para_to_cell(row.cells[3], ip_data["kimler"], bold=False, size_pt=8.5)
        for m in range(1, 15):
            cell_m = row.cells[m + 3]
            clean_cell(cell_m)
            if m in ip_data["aylar"]:
                set_cell_background(cell_m, "D9E1F2")
                add_para_to_cell(cell_m, "X", bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
            else:
                add_para_to_cell(cell_m, "", size_pt=8)

    # 9. TABLE 8: İş Paketleri (Her iş paketi için ayrı çoğaltılmış tablo!)
    tbl8_template = orig_tables[8]
    all_ip_tables = [tbl8_template]
    current_tbl_elm = tbl8_template._tbl
    for i in range(1, len(IS_PAKETLERI)):
        new_tbl_elm = deepcopy(tbl8_template._tbl)
        current_tbl_elm.addnext(new_tbl_elm)
        new_table_obj = docx.table.Table(new_tbl_elm, doc)
        all_ip_tables.append(new_table_obj)
        current_tbl_elm = new_tbl_elm

    for idx, (ip_obj, ip_tbl) in enumerate(zip(IS_PAKETLERI, all_ip_tables)):
        set_table_borders(ip_tbl, color="B0C4DE", sz="6")
        
        # Row 0: Header banner
        clean_cell(ip_tbl.rows[0].cells[0])
        set_cell_background(ip_tbl.rows[0].cells[0], "1F4E79")
        p_hdr = add_para_to_cell(ip_tbl.rows[0].cells[0], f"İŞ PAKETİ TABLOSU — İP-{ip_obj['no']}: {ip_obj['ad'].upper()}", bold=True, size_pt=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        p_hdr.runs[0].font.color.rgb = RGBColor(255, 255, 255)

        # Row 1: İş No and Adı
        clean_cell(ip_tbl.rows[1].cells[0])
        set_cell_background(ip_tbl.rows[1].cells[0], "F2F2F2")
        add_runs_to_cell(ip_tbl.rows[1].cells[0], [
            ("İş No: ", True, False, 9.5),
            (f"İP-{ip_obj['no']}", True, False, 10)
        ])
        clean_cell(ip_tbl.rows[1].cells[1])
        set_cell_background(ip_tbl.rows[1].cells[1], "F2F2F2")
        add_runs_to_cell(ip_tbl.rows[1].cells[1], [
            ("İş Paketi Adı: ", True, False, 9.5),
            (ip_obj['ad'], True, False, 9.5)
        ])

        # Row 2: İş Hedefi
        clean_cell(ip_tbl.rows[2].cells[0])
        add_para_to_cell(ip_tbl.rows[2].cells[0], "İş Hedefi:", bold=True, size_pt=9.5, space_after=2)
        add_para_to_cell(ip_tbl.rows[2].cells[0], ip_obj['hedef'], bold=False, size_pt=9)

        # Row 3: Görevler and Kimler Tarafından
        clean_cell(ip_tbl.rows[3].cells[0])
        clean_cell(ip_tbl.rows[3].cells[2])
        add_para_to_cell(ip_tbl.rows[3].cells[0], "İş Kapsamında Yapılacak İşler / Görevler:", bold=True, size_pt=9.5, space_after=3)
        add_para_to_cell(ip_tbl.rows[3].cells[2], "Kimler Tarafından Gerçekleştirileceği (*):", bold=True, size_pt=9.5, space_after=3)

        for g_text, g_who in ip_obj["gorevler"]:
            add_para_to_cell(ip_tbl.rows[3].cells[0], g_text, bold=False, size_pt=8.5, space_before=1.5, space_after=2)
            add_para_to_cell(ip_tbl.rows[3].cells[2], f"• {g_who}", bold=True, size_pt=8.5, space_before=1.5, space_after=2)

        # Row 4: Başarı Ölçütü
        clean_cell(ip_tbl.rows[4].cells[0])
        add_para_to_cell(ip_tbl.rows[4].cells[0], "İş'in Başarı Ölçütü:", bold=True, size_pt=9.5, space_after=2)
        add_para_to_cell(ip_tbl.rows[4].cells[0], ip_obj['kriter'], bold=False, size_pt=9)

        # Row 5: Ara Çıktılar
        clean_cell(ip_tbl.rows[5].cells[0])
        add_para_to_cell(ip_tbl.rows[5].cells[0], "Ara Çıktılar:", bold=True, size_pt=9.5, space_after=2)
        for c_text in ip_obj["ciktilar"]:
            add_para_to_cell(ip_tbl.rows[5].cells[0], f"• {c_text}", bold=False, size_pt=8.5, space_before=1, space_after=1.5)

    # 10. TABLE 9: Risk Yönetimi (5 Risk)
    tbl9 = orig_tables[9]
    while len(tbl9.rows) < 6:
        tbl9.add_row()
    for idx, (r_is, r_desc, r_b) in enumerate(RISK_TABLOSU):
        row = tbl9.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], r_is, bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        clean_cell(row.cells[1])
        add_para_to_cell(row.cells[1], r_desc, bold=False, size_pt=8.5)
        clean_cell(row.cells[2])
        add_para_to_cell(row.cells[2], r_b, bold=False, size_pt=8.5)

    # 11. TABLE 10: SWOT Analizi (4 Boyut)
    tbl10 = orig_tables[10]
    while len(tbl10.rows) < 5:
        tbl10.add_row()
    for idx, (s_title, s_desc, s_strat) in enumerate(SWOT_TABLOSU):
        row = tbl10.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], s_title, bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        clean_cell(row.cells[1])
        fill_multiline_text_to_cell(row.cells[1], s_desc, default_size=8.5)
        clean_cell(row.cells[2])
        fill_multiline_text_to_cell(row.cells[2], s_strat, default_size=8.5)

    # 12. TABLE 11: Araştırma Olanakları (4 Donanım / Altyapı Kalemi)
    tbl11 = orig_tables[11]
    while len(tbl11.rows) < 5:
        tbl11.add_row()
    for idx, (equip_title, equip_desc) in enumerate(ARASTIRMA_OLANAKLARI):
        row = tbl11.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], equip_title, bold=True, size_pt=9)
        clean_cell(row.cells[1])
        add_para_to_cell(row.cells[1], equip_desc, bold=False, size_pt=8.5)

    # 13. TABLE 12: Yaygın Etki Genel Açıklama
    fill_multiline_text_to_cell(orig_tables[12].rows[0].cells[0], YAYGIN_ETKI_METNI, default_size=9.5)

    # 14. TABLE 13: Öngörülen Çıktılar (3 Kategori)
    tbl13 = orig_tables[13]
    for idx, (c_tur, c_desc, c_time) in enumerate(ONGORULEN_CIKTILAR):
        row = tbl13.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], c_tur, bold=True, size_pt=9)
        clean_cell(row.cells[1])
        fill_multiline_text_to_cell(row.cells[1], c_desc, default_size=8.5)
        clean_cell(row.cells[2])
        add_para_to_cell(row.cells[2], c_time, bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)

    # 15. TABLE 14: Çıktıların Paylaşımı ve Yayılımı (3 Etkinlik)
    tbl14 = orig_tables[14]
    while len(tbl14.rows) < 4:
        tbl14.add_row()
    for idx, (e_tur, e_who, e_time) in enumerate(PAYLASIM_YAYILIM):
        row = tbl14.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], e_tur, bold=True, size_pt=9)
        clean_cell(row.cells[1])
        add_para_to_cell(row.cells[1], e_who, bold=False, size_pt=8.5)
        clean_cell(row.cells[2])
        add_para_to_cell(row.cells[2], e_time, bold=False, size_pt=8.5)

    # 16. TABLE 15: Kalkınma Planı ve Etkiler (3 Boyut)
    tbl15 = orig_tables[15]
    for idx, (etki_tur, etki_desc, etki_time) in enumerate(KALKINMA_PLANI_ETKILERI):
        row = tbl15.rows[idx + 1]
        clean_cell(row.cells[0])
        add_para_to_cell(row.cells[0], etki_tur, bold=True, size_pt=9)
        clean_cell(row.cells[1])
        add_para_to_cell(row.cells[1], etki_desc, bold=False, size_pt=8.5)
        clean_cell(row.cells[2])
        add_para_to_cell(row.cells[2], etki_time, bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)

    # 17. TABLE 16: Belirtmek İstediğiniz Diğer Konular
    fill_multiline_text_to_cell(orig_tables[16].rows[0].cells[0], DIGER_KONULAR_METNI, default_size=9.5)

    # 18. EKLER (EK-1 to EK-6)
    ek_p_map = {}
    for p in doc.paragraphs:
        txt = p.text.strip()
        if "EK-1:" in txt:
            ek_p_map["ek1"] = p
        elif "EK-2:" in txt:
            ek_p_map["ek2"] = p
        elif "EK-3:" in txt:
            ek_p_map["ek3"] = p
        elif "EK-4:" in txt:
            ek_p_map["ek4"] = p
        elif "Ek-5:" in txt or "EK-5:" in txt:
            ek_p_map["ek5"] = p
        elif "EK-6:" in txt:
            ek_p_map["ek6"] = p

    # Insert under EK-1: 22 APA references
    if "ek1" in ek_p_map:
        last_elem = ek_p_map["ek1"]
        for idx, ref in enumerate(KAYNAKLAR_APA):
            new_p = doc.add_paragraph()
            new_p.paragraph_format.space_before = Pt(1.5)
            new_p.paragraph_format.space_after = Pt(2.5)
            new_p.paragraph_format.line_spacing = 1.15
            run_num = new_p.add_run(f"[{idx+1}] ")
            run_num.bold = True
            run_num.font.name = "Calibri"
            run_num.font.size = Pt(8.5)
            run_ref = new_p.add_run(ref)
            run_ref.font.name = "Calibri"
            run_ref.font.size = Pt(8.5)
            last_elem._p.addnext(new_p._p)
            last_elem = new_p

    # Insert under EK-2: Budget Table
    if "ek2" in ek_p_map:
        last_elem = ek_p_map["ek2"]
        b_tbl = doc.add_table(rows=len(BUTCE_TABLOSU) + 1, cols=4)
        set_table_borders(b_tbl, color="A0A0A0", sz="4")
        headers = ["Bütçe Kalemi / Açıklama", "Miktar / Süre", "Tahmini Tutar (TL)", "Gerekçe"]
        for c_idx, h in enumerate(headers):
            cell = b_tbl.rows[0].cells[c_idx]
            clean_cell(cell)
            set_cell_background(cell, "2E75B6")
            p = add_para_to_cell(cell, h, bold=True, size_pt=9, align=WD_ALIGN_PARAGRAPH.CENTER)
            p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
        for r_idx, b_item in enumerate(BUTCE_TABLOSU):
            row = b_tbl.rows[r_idx + 1]
            is_total = (r_idx == len(BUTCE_TABLOSU) - 1)
            for c_idx in range(4):
                cell = row.cells[c_idx]
                clean_cell(cell)
                if is_total:
                    set_cell_background(cell, "D9E1F2")
                align = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (1, 2) else WD_ALIGN_PARAGRAPH.LEFT
                add_para_to_cell(cell, b_item[c_idx], bold=is_total, size_pt=8.5, align=align)
        last_elem._p.addnext(b_tbl._tbl)

    # Insert under EK-3: EKİP DİĞER PROJELERİ (KULLANICININ VERDİĞİ LİSTE)
    if "ek3" in ek_p_map:
        last_elem = ek_p_map["ek3"]
        for line in EK3_EKIP_PROJELERI.split('\n'):
            line_s = line.strip()
            if line_s:
                new_p = doc.add_paragraph()
                new_p.paragraph_format.space_before = Pt(1.5)
                new_p.paragraph_format.space_after = Pt(2)
                is_bold = line_s.startswith(('•', 'EK-3:'))
                r = new_p.add_run(line_s)
                r.bold = is_bold
                r.font.name = "Calibri"
                r.font.size = Pt(9)
                last_elem._p.addnext(new_p._p)
                last_elem = new_p

    # Insert under EK-4: Bireysel Projeler (Her üyeye özel!)
    if "ek4" in ek_p_map:
        last_elem = ek_p_map["ek4"]
        for line in member_info["ek4_bireysel_projeler"].split('\n'):
            line_s = line.strip()
            if line_s:
                new_p = doc.add_paragraph()
                new_p.paragraph_format.space_before = Pt(1.5)
                new_p.paragraph_format.space_after = Pt(2)
                is_bold = line_s.startswith(('1.', '2.', '3.', 'Ömer', 'Melih', 'Emirhan', 'Burak'))
                r = new_p.add_run(line_s)
                r.bold = is_bold
                r.font.name = "Calibri"
                r.font.size = Pt(9)
                last_elem._p.addnext(new_p._p)
                last_elem = new_p

    # Insert under EK-5: Takip Edilen Eğitimler (Her üyeye özel!)
    if "ek5" in ek_p_map:
        last_elem = ek_p_map["ek5"]
        for line in member_info["ek5_egitimler"].split('\n'):
            line_s = line.strip()
            if line_s:
                new_p = doc.add_paragraph()
                new_p.paragraph_format.space_before = Pt(1.5)
                new_p.paragraph_format.space_after = Pt(2)
                is_bold = line_s.startswith(('Ömer', 'Melih', 'Emirhan', 'Burak'))
                r = new_p.add_run(line_s)
                r.bold = is_bold
                r.font.name = "Calibri"
                r.font.size = Pt(9)
                last_elem._p.addnext(new_p._p)
                last_elem = new_p

    # Insert under EK-6: Sunum Taslağı (PowerPoint 40 Slayt)
    if "ek6" in ek_p_map:
        last_elem = ek_p_map["ek6"]
        for line in EK6_SUNUM_PLANI.split('\n'):
            line_s = line.strip()
            if line_s:
                new_p = doc.add_paragraph()
                new_p.paragraph_format.space_before = Pt(1)
                new_p.paragraph_format.space_after = Pt(1.5)
                is_bold = line_s.startswith(('PowerPoint', '• Slayt 1:'))
                r = new_p.add_run(line_s)
                r.bold = is_bold
                r.font.name = "Calibri"
                r.font.size = Pt(8.5)
                last_elem._p.addnext(new_p._p)
                last_elem = new_p

    # Save output document (with permission error fallback)
    output_filename = member_info["file_name"]
    try:
        doc.save(output_filename)
        print(f"SUCCESS: Saved directly to {output_filename}")
    except PermissionError:
        fallback_name = output_filename.replace(".docx", "_Guncel.docx")
        doc.save(fallback_name)
        print(f"WARNING: {output_filename} is currently open in Word. Saved to {fallback_name} instead.")

def main():
    template_path = "Ödev (1) (1).docx"
    if not os.path.exists(template_path):
        print(f"ERROR: Template file {template_path} not found!")
        return

    for member_key, member_info in MEMBERS.items():
        build_member_document(template_path, member_key, member_info)

    print("\nALL MEMBER DOCUMENTS PROCESSED!")

if __name__ == "__main__":
    main()
