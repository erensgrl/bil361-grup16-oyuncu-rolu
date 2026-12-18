# BIL361 Dönem Projesi — Teknik ve Arayüz Sözleşmesi (`PROJECT_SPEC.md`)

**Ders:** BIL361 Veri Bilimine Giriş (2026–2027 Güz)  
**Grup:** Grup 16 (2 Aktif Üye)  
**Konu:** Avrupa'nın 5 Büyük Ligindeki Futbolcuların Maç İçi Performans İstatistiklerinden Oyuncu Rolünün (Mevkisinin) Makine Öğrenmesi ile Sınıflandırılması ve Modern Futbol Ekseninde Analizi  
**Final Teslim (P2):** 20 Aralık 2026 Pazar, 23:59 (Google Classroom)

---

## 1. Kapsam ve Öğretim Üyesi Koşullu Onay Kuralları

Bu bölümdeki kurallar bağlayıcıdır; her iki üyenin ürettiği kod ve metinler bu kararlara uymak zorundadır:

1. **Veri Kaynağı ve Lisans:** Wyscout Public Soccer Match Event & Player Dataset (*Pappalardo et al., Nature Scientific Data, 2019*), Figshare koleksiyonu (`https://figshare.com/collections/Soccer_match_event_dataset/4415000`, DOI: `10.6084/m9.figshare.c.4415000`), Lisans: **CC BY 4.0**.
2. **JSON → CSV Şeffaflığı:** Ham verinin JSON dosyalarından (`players.json`, `teams.json`, `events_{England,Spain,Italy,Germany,France}.json`) nasıl üretildiği `src/build_dataset.py` betiğiyle belgelenir ve bu dönüştürme kodu final notebook'un **3. Veriyi Tanıma** bölümüne eklenir (Colab "Tümünü Çalıştır" testini bozmaması için Markdown kod bloğu veya `os.path.exists` korumalı blok halinde).
3. **Tam Anonimlik (KVKK):** `playerId` ve oyuncu adı (`shortName`) sütunları hem `data/BIL361_Grup16_Veri.csv` dosyasından hem de P2'de yüklenecek CSV'den tamamen çıkarılmıştır.
4. **3 Sınıflı Hedef Değişken:** Kaleciler (`GK`) analiz dışı bırakılır. Modelleme ve analiz yalnızca üç saha oyuncusu sınıfıyla yürütülür: **`DF` (Defans)**, **`MD` (Orta Saha)**, **`FW` (Forvet)**.
5. **Maç Sayısı Alt Sınırı:** Az maçta süre alan oyuncuların oluşturduğu istatistiksel gürültüyü önlemek için sabit eşik **`matches_played >= 5`** olarak belirlenmiştir. Bu eşik **2. Problem Tanımı** bölümünde gerekçesiyle açıkça yazılır.
6. **İsimsiz Hibrit Rol Analizi:** Oyuncu adları bulunmadığı için modern futbol analizi bireysel isimler yerine **profil sapması (arketip)** üzerinden yapılır (ör. gerçekte `DF` olup modelin `MD` tahmin ettiği grubun `avg_x`, `dist_from_center`, `crosses_per_match`, `key_passes_per_match` ortalamalarının klasik `DF -> DF` grubuyla kıyaslanması).

---

## 2. Klasör Yapısı ve Git İş Akışı

```text
bil361-grup16-oyuncu-rolu/
├── PROJECT_SPEC.md                     # Bu sözleşme dosyası
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   └── BIL361_Grup16_Veri.csv          # Anonim ham veri (2568 x 32)
├── src/
│   ├── build_dataset.py                # JSON -> anonim CSV dönüştürme kodu
│   └── data_prep.py                    # Ortak clean_data() sözleşme fonksiyonu
├── notebooks/
│   ├── 01_eda_ve_istatistik.ipynb      # Üye 2 çalışma alanı (Başlık 2, 3, 5, 6, 9, 11)
│   └── 02_temizleme_ve_modelleme.ipynb # Üye 1 çalışma alanı (Başlık 4, 7, 8, 1, 10, 12, 13)
└── deliverables/                       # P2 teslim dosyaları (5 dosya)
    ├── BIL361_Grup16_Notebook.ipynb    # Standalone final notebook
    ├── BIL361_Grup16_Notebook.html     # (veya .pdf)
    ├── BIL361_Grup16_Veri.csv
    ├── BIL361_Grup16_Slaytlar.pdf
    └── BIL361_Grup16_Video.mp4         # Git'e push edilmez (.gitignore)
```

### Branch ve Birleştirme Kuralları
- `main` dalına doğrudan notebook geliştirmesi yapılmaz.
- **Üye 1 (Eren):** `feature/modeling` dalında yalnızca `notebooks/02_temizleme_ve_modelleme.ipynb` ve `src/` üzerinde çalışır.
- **Üye 2:** `feature/eda-stats` dalında yalnızca `notebooks/01_eda_ve_istatistik.ipynb` üzerinde çalışır.
- İki üye aynı `.ipynb` dosyasını eş zamanlı düzenlemez; birleştirme işlemi Üye 1 tarafından `deliverables/BIL361_Grup16_Notebook.ipynb` dosyasında yapılır.
- Ham `.json`, `.zip` ve `.mp4` dosyaları `.gitignore` ile repo dışında tutulur.

---

## 3. Veri ve Arayüz Sözleşmesi (Interface Contract)

Birleştirme sırasında kod değişikliği gerekmemesi için aşağıdaki değişken adları, sabitler ve dönüşümler **ortak sözleşme** olarak kilitlenmiştir:

| Parametre / Öğe | Kilitlenen Değer |
| :--- | :--- |
| Ham DataFrame adı | `df_raw` (`data/BIL361_Grup16_Veri.csv` — **2.568 satır × 32 sütun**, tekrar eden satır: `0`) |
| Temiz + türetilmiş DataFrame adı | `df_clean` (`clean_data(df_raw, min_matches=5)` — **2.048 satır × 47 sütun**) |
| Hedef değişken | `role_code` (`MD`: 814, `DF`: 752, `FW`: 482) |
| Sabitler | `MIN_MATCHES = 5`, `RANDOM_STATE = 42`, `AGE_REF_DATE = "2018-06-01"` |
| Dil ve görsel standardı | Tüm Markdown açıklamaları, grafik başlıkları, eksen etiketleri ve lejantlar **Türkçe** |

### 3.1. `clean_data()` İçindeki Sabit Temizleme Adımları ve Satır Etkileri
1. **Kaleci filtresi:** `role_code != 'GK'` → **201 satır** çıkarılır (kalan: 2.367).
2. **Maç alt sınırı:** `matches_played >= 5` → **319 satır** çıkarılır (kalan: **2.048**).
3. **Sütun düşürme:** Kaleciye özgü `saves` sütunu (kalan saha oyuncularında yalnızca 13 gözlemde >0) çıkarılır.
4. **Metin ve eksik kategori temizliği:** `team_name` içindeki Unicode kaçış dizileri (`\u00e1` vb. — **169 satır**) çözülür; eksik `team_name` değerleri (**162 satır**) `"Bilinmiyor"` ile doldurulur. `foot` sütunundaki metin `"null"`/`""` değerleri `np.nan` yapılır.
5. **Hatalı sıfır değerler:** `height <= 0` (**1 satır**) ve `weight <= 0` (**3 satır**) kayıtları `np.nan` olarak işaretlenir.
6. **Tarihten yaş türetme:** `birthDate` sütunundan 2017–2018 sezonu sonu (`2018-06-01`) baz alınarak sayısal `age` sütunu üretilir ve `birthDate` düşürülür.

### 3.2. `df_clean` Üzerindeki Ortak Türetilmiş Öznitelikler (16 Yeni Sütun)
- **Maç başı oranlar (12 sütun):** `actions_per_match`, `passes_per_match`, `key_passes_per_match`, `crosses_per_match`, `shots_per_match`, `goals_per_match`, `duels_per_match`, `dribbles_per_match`, `defensive_duels_per_match`, `interceptions_per_match`, `clearances_per_match`, `fouls_per_match` (ilgili toplam / `matches_played`).
- **Verimlilik oranları (3 sütun):** `pass_accuracy` (`accurate_passes / total_passes`), `duel_win_rate` (`duels_won / duels`), `shot_accuracy` (`shots_on_target / shots`) — payda `0` ise `0.0`.
- **Taktiksel konum metriği (1 sütun):** `dist_from_center = |avg_y - 50.0|` (`0`: saha merkezi, `50`: taç çizgisi).

### 3.3. Veri Sızıntısı (Data Leakage) Kuralı
- `df_clean` içindeki `height` (1 `NaN`), `weight` (3 `NaN`) ve `foot` (1 `NaN`) eksikleri **bilinçli olarak doldurulmadan bırakılır**.
- **Üye 2 (EDA & İstatistik):** Bu sütunları kullandığı grafik/testlerde `df_clean` tablosunu yerinde değiştirmeden `.dropna()` uygular.
- **Üye 1 (Modelleme):** Önce `train_test_split(..., test_size=0.2, stratify=y, random_state=42)` ile eğitim/test ayrımını yapar; `SimpleImputer`, `StandardScaler` ve `OneHotEncoder` işlemlerinin tamamını `ColumnTransformer` + `Pipeline` içinde yalnızca eğitim verisine uydurur. Test kümesine yalnızca son değerlendirmede bakılır.

---

## 4. Final Notebook Yapısı (Zorunlu 13 Başlık) ve İş Bölümü

| # | Zorunlu Notebook Başlığı | Sorumlu | Çıktı / Kabul Kriteri |
| :-: | :--- | :---: | :--- |
| 1 | Proje özeti | Üye 1 | En fazla 5 cümle: soru, veri, yöntem, ana sonuç |
| 2 | Problem tanımı | Üye 2 | Tek paragraf: soru, 3 sınıf (`DF`, `MD`, `FW`), `matches_played >= 5` sınırı, hedef kitle |
| 3 | Veriyi tanıma | Üye 2 + Üye 1 | Kaynak/CC BY 4.0 lisansı, 32 sütunluk Türkçe sözlük, `info()`/`describe()` (Üye 2); JSON→CSV dönüştürme kodu ve açıklaması (Üye 1) |
| 4 | Veri temizleme | Üye 1 | Tüm kontroller, gerekçeler, etkilenen satır sayıları özet tablosu, `df_clean` üretimi |
| 5 | Keşifsel analiz | Üye 2 | En az 6 okunaklı Türkçe grafik + her grafiğin altında sayısal bulgu cümlesi + en az 2 `groupby` tablosu |
| 6 | İstatistiksel çıkarım | Üye 2 | En az 2 metrikte normallik/varyans kontrolü (Shapiro-Wilk, Levene), Kruskal-Wallis/ANOVA + post-hoc + %95 güven aralığı + düz Türkçe yorum |
| 7 | Modelleme | Üye 1 | Öznitelik seçimi (ham toplam vs. maç başı), sızıntısız `Pipeline`, Baseline (`DummyClassifier`) + en az 2 farklı model (`LogisticRegression`, `RandomForest`, `HistGradientBoosting`/`SVC`) |
| 8 | Doğrulama ve ayarlama | Üye 1 | 5 katlı `StratifiedKFold` CV, `GridSearchCV`/`RandomizedSearchCV`, kilitli test kümesinde Karmaşıklık Matrisi, sınıf bazlı Precision/Recall/F1 + Hibrit Rol Sapma Analizi |
| 9 | Etik, önyargı ve sınırlılıklar | Üye 2 | Zarar görebilecek gruplar, eksik temsil edilenler (tek sezon, 5 erkek ligi, `<5` maç), kullanılmaması gereken alanlar, KVKK/anonimlik |
| 10 | Sonuç ve öneriler | Üye 1 | Araştırma sorusuna net yanıt, en önemli 3 bulgu, kulüp scouting/teknik ekiplerine somut öneri |
| 11 | Kaynaklar | Üye 2 | Wyscout/Nature makalesi, Figshare URL, kullanılan Python kütüphaneleri ve yararlanılan tüm kaynaklar |
| 12 | Katkı tablosu | Üye 1 | Her iki üyenin sorumlu olduğu aşamaların net dökümü |
| 13 | Yapay zekâ kullanım beyanı | Üye 1 | Kullanılan YZ araçları, hangi bölümlerde ve ne amaçla kullanıldığı |

---

## 5. Final Teslim (P2) ve Video Sunum Kontrol Listesi

Google Classroom P2 ödevine **tek bir üye** aşağıdaki 5 dosyayı yükleyip **Teslim et**'e basar; diğer üye ödevi **Tamamlandı olarak işaretle** ile kapatır:

- [ ] `BIL361_Grup16_Notebook.ipynb` — Google Colab'da *Yeniden Başlat ve Tümünü Çalıştır* ile baştan sona sıfır hata, tüm çıktılar kayıtlı, dış `src/` dosyasına bağımlı değil (standalone).
- [ ] `BIL361_Grup16_Notebook.html` (veya `.pdf`) — Çıktılarla birlikte dışa aktarım.
- [ ] `BIL361_Grup16_Veri.csv` — Anonim ham CSV (`2568 × 32`, `playerId` ve `shortName` yok).
- [ ] `BIL361_Grup16_Slaytlar.pdf` — Videoda kullanılan slaytlar (Üye 1 hazırlar).
- [ ] `BIL361_Grup16_Video.mp4` — **8–10 dakika** (10. dakikayı kesinlikle geçmez), **720p MP4**, doğrudan Classroom'a yüklenir (YouTube/Drive linki yasak).
  - [ ] Her üye kendi bölümünü kendi sesiyle sunar (kişi başı ~4–4,5 dk, en az 1,5 dk şartı sağlanır).
  - [ ] Her üye konuşmaya adını söyleyerek başlar; yapay zekâ sesi veya avatar kullanılmaz.
  - [ ] Kod satır satır okunmaz; soru, kararlar, bulgular ve yorumlar anlatılır.
  - [ ] Her iki üye de tüm notebook adımlarını sözlü görüşmede açıklayabilecek şekilde son halini gözden geçirir.
