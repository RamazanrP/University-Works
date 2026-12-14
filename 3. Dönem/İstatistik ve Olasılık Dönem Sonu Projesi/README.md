# BLM2011 İstatistik ve Olasılık Hesapları — Dönem Projesi

**Konu:** Lichess Satranç Verisi Üzerinde Hipotez Testleri (*Beyaz Avantajı Gerçek mi, Siyah Nasıl Cevap Veriyor?*)  
**Veri Seti:** [Kaggle — Chess Game Dataset (Lichess)](https://www.kaggle.com/datasets/datasnaek/chess) (`games.csv`, 20.058 ham maç → 19.113 tekil maç)

## Kurulum
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```
`games.csv` dosyasını `data/` klasörünün içine yerleştirin.

## Çalıştırma

### 1. Betimsel İstatistikler, Tablolar ve Grafikler
```powershell
.\.venv\Scripts\python.exe src\descriptive.py
.\.venv\Scripts\python.exe src\analysis.py
```
Tüm CSV tabloları `outputs/` klasörüne, PNG grafikler `outputs/figures/` klasörüne kaydedilir.

### 2. İnteraktif Arayüz (Streamlit)
```powershell
.\.venv\Scripts\streamlit.exe run app\streamlit_app.py
```
Tarayıcıda açılan arayüzden veri ön işleme özetini, betimsel istatistikleri, kovaryans matrisini, 7 hipotez testinin canlı $\alpha$ (0,01 / 0,05 / 0,10) dağılım grafiklerini ve özel bulguları inceleyebilirsiniz.

## Proje Yapısı
- `src/hypothesis.py` — 5 temel hipotez testinin ders formülleriyle elle kodlanmış çekirdeği
- `src/data_prep.py` — Veri yükleme, tekrar temizliği ve eşleştirilmiş oyuncu (`paired`) tablosu
- `src/descriptive.py` — Betimsel istatistikler, kovaryans, IQR aykırı değerler ve keşif grafikleri
- `src/analysis.py` — 7 araştırma sorusunun analizi, `scipy` doğrulaması ve teorik dağılım grafikleri
- `app/streamlit_app.py` — İnteraktif proje arayüzü
- `tests/check_core.py` — Formül çekirdeğinin `scipy` doğrulama testi
- `outputs/` — Üretilen CSV tabloları ve PNG grafikler

## Uygulanan 7 Hipotez Testi
1. **Q1 (Tek Örneklem t — Çift yönlü):** Ortalama beyaz reytingi 1600'den farklı mı?
2. **Q2 (Tek Örneklem Oran Z — Sağ yönlü):** Yüksek Elo ($\ge 1800$) maçlarda beyazın kazanma payı %50'den büyük mü?
3. **Q3 (Bağımsız İki Örneklem t — Çift yönlü):** Dereceli ve derecesiz maçların ortalama hamle sayısı farklı mı?
4. **Q4 (Bağımsız İki Örneklem t — Sağ yönlü):** Siyahın kazandığı maçlar, beyazın kazandıklarından daha mı uzun sürüyor?
5. **Q5 (Bağımlı / Paired t — Çift yönlü):** Aynı oyuncunun beyaz ve siyah taşlarla kazanma oranı farklı mı?
6. **Q6 (İki Örneklem Oran Z — Sağ yönlü):** Çok yüksek Elo ($\ge 2000$) maçlarda beraberlik oranı diğer maçlardan yüksek mi?
7. **Q7 (İki Örneklem Oran Z — Çift yönlü):** Siyah ve beyaz galibiyetlerinde süreden kazanma (`outoftime`) payı farklı mı?
