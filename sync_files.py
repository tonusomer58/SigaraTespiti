import shutil
import os

# Her zaman en taze docx'leri _Guncel olarak da kopyalayalım
files_to_sync = [
    ("Yazilim_Analizi_Proje_Odevi_Burak_Akdemir.docx", "Yazilim_Analizi_Proje_Odevi_Burak_Akdemir_Guncel.docx"),
    ("Yazilim_Analizi_Proje_Odevi_Omer_Tonus.docx", "Yazilim_Analizi_Proje_Odevi_Omer_Tonus_Guncel.docx"),
    ("Yazilim_Analizi_Proje_Odevi_Melih_Basaran.docx", "Yazilim_Analizi_Proje_Odevi_Melih_Basaran_Guncel.docx"),
    ("Yazilim_Analizi_Proje_Odevi_Emirhan_Koc.docx", "Yazilim_Analizi_Proje_Odevi_Emirhan_Koc_Guncel.docx"),
    ("GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx", "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx")
]

for src, dst in files_to_sync:
    if os.path.exists(src):
        try:
            shutil.copyfile(src, dst)
            print(f"SUCCESS: Synchronized {src} -> {dst}")
        except PermissionError:
            print(f"LOCKED: {dst} is currently open.")
