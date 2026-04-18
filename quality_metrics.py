import evaluate

# BLEU metriğini yükle
bleu = evaluate.load("sacrebleu")

# Senin modelinin çıktısı
predictions = ["Bellek Dioraması, günlük fotoğrafları karma gerçeklikte dinamik 3D dioramalara dönüştürür."]

# Bir insanın (veya senin) hazırladığın doğru kabul edilen çeviri
references = [["Memory Diorama, günlük fotoğrafları karma gerçeklikte dinamik 3B dioramalara dönüştürür."]]

results = bleu.compute(predictions=predictions, references=references)

print(f"BLEU Skoru: {results['score']:.2f}")