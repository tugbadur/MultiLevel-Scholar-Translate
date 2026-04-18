import json
import torch
from transformers import AutoModelForSeq2SeqLM, NllbTokenizer

# Model ismi aynı kalıyor
model_name = "facebook/nllb-200-distilled-600M"

print("Model ve Tokenizer yükleniyor...")
# AutoTokenizer yerine doğrudan NllbTokenizer çağırıyoruz
tokenizer = NllbTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

def translate_text(text, src_lang="eng_Latn", tgt_lang="tur_Latn"):
    # Tokenizer'a kaynak dili açıkça belirtiyoruz
    tokenizer.src_lang = src_lang
    
    inputs = tokenizer(text, return_tensors="pt")
    
    # Çeviriyi üretirken hedef dil kodunu doğrudan gönderiyoruz
    translated_tokens = model.generate(
        **inputs, 
        forced_bos_token_id=tokenizer.convert_tokens_to_ids(tgt_lang), 
        max_length=500
    )
    
    result = tokenizer.batch_decode(translated_tokens, skip_special_tokens=True)[0]
    return result

def main():
    try:
        with open("extracted_article.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Hata: extracted_article.json bulunamadı.")
        return

    if "ABSTRACT" in data:
        english_text = data["ABSTRACT"]
        print("Abstract bölünüyor ve çevriliyor...")
        
        # Cümle cümle ilerleyelim
        sentences = english_text.split(". ")
        translated_sentences = []

        for sentence in sentences:
            if len(sentence.strip()) > 5:
                print(f"Çevriliyor: {sentence[:50]}...")
                tr_sentence = translate_text(sentence)
                translated_sentences.append(tr_sentence)
        
        full_translation = ". ".join(translated_sentences)
        print("\n--- TÜRKÇE ÖZET ---")
        print(full_translation)

        # Kaydet
        data["ABSTRACT_TR"] = full_translation
        with open("translated_article.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    main()