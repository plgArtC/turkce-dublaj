# 🎙 Türkçe Dublaj — canlı dublaj + İbranice öğrenme

**TR:** Tarayıcıda izlediğin YouTube (veya herhangi bir) videoyu **anında Türkçe seslendiren**, altyazıyı
**İbranice öğrenme dersine** dönüştüren ücretsiz, açık kaynak Windows programı.
**EN:** Free, open‑source Windows app that **live‑dubs** browser videos into your language and turns
subtitles into **language‑learning lessons** (Turkish ↔ Hebrew by default — easy to change, see *Other languages*).

> Kişisel / eğitim amaçlı yapıldı. Ticari değildir. Ücretli hiçbir servis gerektirmez.

---

## ✨ Özellikler

### Canlı Dublaj
- **YouTube altyazı modu (beklemesiz):** Tarayıcı eklentisi videonun altyazısını ve saniyesini programa bildirir.
  Program altyazıyı çevirir, **önceden seslendirir** ve her cümleyi videoda başladığı **anda** okur.
  Durdur / sar / hızlandır → dublaj da uyar. Reklamda susar.
- **Dinleme modu:** Altyazısı olmayan videolarda ya da başka sitelerde, seçilen programın sesini
  (yalnızca o programın sesini, sanal kabloya gerek yok) ekran kartında **Whisper** ile yazıya döker ve çevirir.
- **Karakter sesleri:** Ses tonundan kalın erkek / erkek / kadın / ince ses; altyazıda konuşmacı yazıyorsa her birine ayrı ses.
- **Türkçe video → İbranice** çeviri ve (isteğe bağlı) İbranice seslendirme.
- Çeviri okunurken video sesini kısar, hız ayarı (Uygula düğmeli), F9 ile aç/kapat.
- Aşamalı ve kendini denetleyen iş sırası: altyazı → çeviri → ses → çalma; denetçi işçileri izler, takılırsa yeniden başlatır.
- **⟳ Toparlan** düğmesi, sekme değişince otomatik toparlanma.

### İbranice öğrenme
- **Öğrenme altyazısı:** Türkçe cümle + İbranicesi; eşleşen kelimeler aynı renkte, İbranice kelimenin
  üstünde Türkçe anlamı, altında okunuşu. Üstüne gelince sesli okur. Tek ayarla büyüt/küçült (A− / A+).
- **Öğretici sekmesi:** Dilbilim ilkelerine göre seçilmiş **100 hazır cümle** (sıklık + kalıp öğrenme),
  kendi cümlelerin, altyazıdan / ekrandan gelenler, favoriler. Kelime bilgisi: tür, cinsiyet, zaman, **kök (שורש)**, resim.
- **Kelime kartları:** Aralıklı tekrar (Leitner), 4 mod (Tanı / Hatırla / Dinle / Test), kök ailesi, örnek cümle,
  günlük hedef ve seri. **21 kategoride ~600 kelime** (fiil, zamir, edat, sıfat, zarf, soru + konular), kart karta tıklayınca çevrilir ve okunur.
- **Tarayıcıda tıkla → çeviri:** Herhangi bir sitede kelimeye tıkla, şeffaf kutuda İbranicesi çıksın; çift tıkla → öğreticiye eklensin.

---

## 💻 Gereksinimler
- Windows 10 (2004+) / 11
- İnternet (çeviri + ses için)
- Dinleme modu için önerilen: NVIDIA ekran kartı (yoksa işlemcide daha yavaş çalışır)
- Tarayıcı: **Brave, Google Chrome, Opera, Microsoft Edge** (Chromium tabanlı hepsi)

## 📦 Kurulum
1. Depoyu indir (**Code → Download ZIP**) ve hızlı bir diske çıkar (ör. `D:\TurkceDublaj`).
2. **`KUR.bat`**'a çift tıkla. Python 3.11, paketler ve ses tanıma modeli (~1.6 GB, bir kerelik) kurulur.
   Masaüstünde **Türkçe Dublaj** kısayolu oluşur.
3. Programı aç → altta **“Tarayıcı eklentisini kur”** → çıkan adımlar:
   - Brave: `brave://extensions` · Chrome: `chrome://extensions` · Opera: `opera://extensions` · Edge: `edge://extensions`
   - **Geliştirici modu**nu aç → **Paketlenmemiş öğe yükle** → `tarayici_eklentisi` klasörünü seç → YouTube sekmesini yenile.
4. YouTube'da video aç → **F9**.

Sorun olursa `HATA_AYIKLA.bat` ile aç; ayrıntılar `hata_log.txt` dosyasına yazılır.

---

## 🌍 Başka dillere uyarlamak / Other languages
Tüm dil ayarları **`dil.py`** dosyasında:

```python
NATIVE = "tr"                     # dublaj dili (ör. "en", "de", "es", "ar")
NATIVE_VOICE_MALE = "tr-TR-AhmetNeural"
NATIVE_VOICE_FEMALE = "tr-TR-EmelNeural"
LEARN = "iw"                      # öğrenilen dil (Google kodu)
LEARN_VOICE_MALE = "he-IL-AvriNeural"
LEARN_VOICE_FEMALE = "he-IL-HilaNeural"
LEARN_SCRIPT = r"[\u0590-\u05FF]"  # öğrenilen dilin harf aralığı
```
- Ses adlarının listesi: `venv\Scripts\edge-tts --list-voices`
- Öğrenme içeriği (isteğe bağlı, yeni dil için yeniden yazılabilir):
  - `hazir_cumleler.py` — 100 cümle (ünite, ana dil, öğrenilen dil, kalıp notu)
  - `kelimeler.py` — kategorili kelimeler (kategori | kelime | okunuş | anlam | kök | not)
  - `sozluk.py` — cümlelerdeki kelimelerin okunuş / anlam / kök / dilbilgisi bilgisi
- Arayüz metinleri Türkçedir; çevirmek için `dublaj.py`, `study.py`, `cards.py` içindeki metinleri değiştirin.
- Yeni dil desteği eklediyseniz Pull Request'e açığız 🙌

**EN quick guide:** edit `dil.py` (target dubbing language, learned language, Edge‑TTS voices, script range).
Optionally replace the learning content files. UI strings are Turkish.

---

## 🧩 Nasıl çalışır (mimari)
| Dosya | Görev |
|---|---|
| `dublaj.py` | Arayüz, ayarlar (tek kaynak + dinleyiciler), dinleme modu (Whisper), tek kopya kilidi |
| `ytmode.py` | YouTube altyazı modu: altyazı alma planı → çeviri işçisi → ses işçisi → zamanlı çalma + denetçi |
| `learn.py` | Altyazı penceresi, öğrenme altyazısı, kelime eşleştirme, İbranice ses |
| `study.py` / `cards.py` | Öğretici sekmesi ve kelime kartları |
| `proccap.exe` (`proccap_kaynak.cs`) | Sadece seçilen programın sesini yakalar (Windows Process Loopback API) |
| `tarayici_eklentisi/` | Chromium eklentisi: video saniyesi, oynatıcının altyazısı, tıklanan kelime |

Kullanılan açık kaynaklar: faster-whisper, edge-tts, customtkinter, youtube-transcript-api, yt-dlp, Twemoji.
Çeviri için Google Translate'in herkese açık uç noktası kullanılır (resmi API değildir; yoğun kullanımda geçici olarak yavaşlayabilir).

## 🔒 Gizlilik
- Eklenti bilgileri **yalnızca bilgisayarınızdaki programa** (`127.0.0.1`) gönderir.
- Kişisel ayarlar (`ayarlar.json`), öğrenme kayıtları (`ogrenme.json`) ve günlük (`hata_log.txt`) depoya dahil değildir.

## ⚖️ Lisans
MIT — dilediğiniz gibi kullanın, değiştirin, paylaşın. Emoji resimleri Twemoji (CC‑BY 4.0).
İbranice içerikler elle hazırlanmıştır; hata görürseniz Issue açın.
