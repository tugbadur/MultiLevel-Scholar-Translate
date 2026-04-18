import fitz # PyMuPDF
import re
import json

def extract_structured_text(pdf_path):
    """
    Academic PDF'lerden metni bölümlere (ABSTRACT, CONCLUSION vb.) ayırarak çeker.
    Başlık numaralarını ve sayfa sonu kaymalarını yönetmek için Regex ve koordinat filtresi kullanır.
    """
    doc = fitz.open(pdf_path)
    sections = {}
    current_section = "PRE_TITLE"
    sections[current_section] = ""
    
    # Yakalanmak istenen ana bölümler ve olası varyasyonları
    target_sections = [
        "ABSTRACT", "KEYWORDS", "INTRODUCTION", 
        "RELATED WORK", "METHODS", "RESULTS", 
        "DISCUSSION", "CONCLUSION", "CONCLUSIONS", 
        "SUMMARY", "REFERENCES"
    ]

    for page in doc:
        page_height = page.rect.height
        # Üst %10 (header) ve alt %8 (footer/sayfa no) kısımlarını filtrele
        # Alt sınırı %92 yaparak sayfa sonundaki kısa paragrafları koruyoruz.
        top_margin = page_height * 0.10
        bottom_margin = page_height * 0.92

        blocks = page.get_text("blocks")
        
        for b in blocks:
            x0, y0, x1, y1, text, block_no, block_type = b
            clean_text = text.strip()
            
            # 1. Adım: Koordinat bazlı filtreleme (Header/Footer temizliği)
            if y0 < top_margin or y1 > bottom_margin:
                continue
            
            # 2. Adım: Bölüm başlığı kontrolü (Regex ile)
            is_title = False
            for section_name in target_sections:
                # Desen: Satırın başında isteğe bağlı rakam, nokta ve boşluk; sonra başlık adı
                # Örn: "6 Conclusion", "I. INTRODUCTION", "ABSTRACT"
                pattern = rf"^\s*(\d+\.?\s*|[IVX]+\.?\s*)?{section_name}"
                
                if re.search(pattern, clean_text, re.IGNORECASE) and len(clean_text.split()) < 5:
                    current_section = section_name
                    if current_section not in sections:
                        sections[current_section] = ""
                    is_title = True
                    break
            
            # 3. Adım: Eğer başlık değilse, metni temizleyip mevcut bölüme ekle
            if not is_title:
                # Satır sonu tirelerini birleştir ve fazla boşlukları sil
                clean_text = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', clean_text)
                sections[current_section] += clean_text + " "

    # Son temizlik: Her bölümdeki fazla boşlukları normalize et
    for key in sections:
        sections[key] = " ".join(sections[key].split())
        
    return sections

# --- Ana Çalıştırma (Main Execution) ---
if __name__ == "__main__":
    pdf_file = "article1.pdf"  # Buraya işlemek istediğin PDF adını yaz
    article_data = extract_structured_text(pdf_file)

    print(f"\n--- İşlem Tamamlandı: {pdf_file} ---")
    print(f"Tespit Edilen Bölümler: {list(article_data.keys())}")

    # Kritik bölüm kontrolleri
    for sec in ["ABSTRACT", "CONCLUSION", "CONCLUSIONS"]:
        if sec in article_data and len(article_data[sec]) > 0:
            print(f"\n[{sec}] bulundu. İlk 200 karakter: {article_data[sec][:200]}...")
        elif sec in ["ABSTRACT", "CONCLUSION"]:
            print(f"\n[Uyarı] {sec} bölümü boş veya bulunamadı.")

    # JSON dosyasına kaydet
    output_filename = "extracted_article.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        json.dump(article_data, f, ensure_ascii=False, indent=4)
    
    print(f"\nVeriler '{output_filename}' dosyasına başarıyla kaydedildi.")