# 🎙 İbranice Türkçe Öğren Dublaj — canlı dublaj + İbranice/Türkçe öğrenme

*(eski adı: Türkçe Dublaj)*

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
- **⟳ Toparlan** düğmesi, sekme değişince otomatik toparlanma. **🔊/🔇** düğmesi ile dublaj sesini anında kes.
- **Kesintisiz dublaj (v3.4):** Sürekli açık ses akışı; geride kalınca cümle atılmaz, perdeyi bozmadan hızlandırılır (WSOLA).
  Edge sesi gelmezse Google sesi, o da olmazsa Windows'un kendi (internetsiz) sesi devreye girer. Takılma kendiliğinden
  algılanır ve toparlanır. Canlı çeviri listesinde her cümlenin **İbranicesi** de görünür.
- **Akıllı hız:** Seslendirme, cümlenin videoya sığması için gereken hızı önceki cümlelerden öğrenir ve baştan doğru hızla üretir.
- **Hız (v3):** Kalıcı çeviri önbelleği (bir kez çevrilen anında gelir), açık tutulan bağlantı, Silero VAD ile daha temiz
  ve hızlı tanıma, YouTube Shorts desteği. Türkçe videoyu Türkçe seslendirmez (dil tespiti).

### ✂ Ekran alıntısından çeviri (v3)
- **✂ / F8:** Ekranın herhangi bir yerini fareyle seç → yazıyı **Windows OCR** okur (bilgisayarda, hızlı, ücretsiz).
  İngilizce / İbranice → Türkçe, Türkçe → İbranice. Çeviri **sesli okunur**, seçilen yerin yanında kart olarak çıkar,
  log'a yazılır, kesilen görüntü **panoya** kopyalanır (Ctrl+V).
- **Tarayıcıda Alt + sürükle:** Seçilen alan çevrilir; sayfa yazısıysa doğrudan okunur, resim/video ise OCR'a gider.
- İlk kurulumda **`OCR_KUR.bat`** çalıştır (Pillow, Windows OCR bağlantısı ve İngilizce/Türkçe/İbranice OCR dil paketleri).

### 📊 Sistem sekmesi (v3)
- **(v3.5)** Otomatik bakım programın kendi belleğini artık diske atmaz (sonraki tıklamada donma yapıyordu).
  Pencere 2 sn'den uzun takılırsa *donma bekçisi* nerede takıldığını `hata_log.txt`'ye yazar; günlük kendini küçültür.
- CPU, GPU, RAM ve internet için canlı grafik, internet gecikmesi, programın kendi bellek/çeviri durumu.
- **🧹 Hızlı tazele:** boşta bekleyen RAM'i geri al, 1 günden eski geçici dosyaları sil, DNS önbelleğini yenile
  (belge/ayar silinmez, önce onay sorar). Program kendi çöpünü düzenli toplar, kullanılmayan ses modelini ekran kartından boşaltır.

### İbranice öğrenme
- **Öğrenme altyazısı (v3):** Her İbranice kelimenin hemen altında Türkçe anlamı ve okunuşu, altında cümlenin Türkçesi;
  eşleşen kelimeler aynı renkte. Üstüne gelince sesli okur, Türkçe karşılığı parlar. İçeriğe göre boyutlanan sade panel,
  araç çubuğu sadece fare üstündeyken; küçültünce tutamaklı mini çubuk (yeri hatırlanır). A− / A+ ile ölçek.
  Okunurluk ayarları (altyazı aracında ve Ayarlar'da, ikisi aynı ayar): **Renkli / düz beyaz** yazı, arka plan saydamlığı,
  **kutusuz** (sadece dış hatlı yazı) mod, yazı parlaklığı.
- **Öğretici sekmesi:** Dilbilim ilkelerine göre seçilmiş **100 hazır cümle** (sıklık + kalıp öğrenme),
  kendi cümlelerin, altyazıdan / ekrandan gelenler, favoriler. Kelime bilgisi: tür, cinsiyet, zaman, **kök (שורש)**, resim.
  **(v3.5)** Türkçe ve İbranice satırlar yakın; anlam ve okunuş her İbranice kelimenin altında. Kelimenin üstüne gelince
  eşini gösteren ince, köşeli tek bir çizgi çıkar. Cümle sesi kart açılınca önceden hazırlanır: **dinle** anında çalar
  (▶ / … / ■ durdur), Edge sesi gelmezse Google / Windows sesine geçer.
- **Kelime kartları:** Aralıklı tekrar (Leitner), 4 mod (Tanı / Hatırla / Dinle / Test), kök ailesi, örnek cümle,
  günlük hedef ve seri. **21 kategoride ~600 kelime** (fiil, zamir, edat, sıfat, zarf, soru + konular), kart karta tıklayınca çevrilir ve okunur.
- **Tarayıcıda kelime bilgisi:** Herhangi bir sitede **Shift** basılıyken farenin altındaki kelimenin İbranicesi + sesi
  (ayarlardan Tıklama / Üzerine gelince de seçilebilir). Fare bir kelimede durunca çeviri ve sesi önden hazırlanır,
  Shift'e basınca anında çıkar. Çift tıkla → öğreticiye eklensin.


### 🗂 Arşiv ve 📜 Kutsal metinler (v3.3)
- **Arşiv:** Ekran alıntıları (görüntü + yazı + çeviri) "Son alıntılar"a düşer (en çok 40 / 3 gün, sonra kendiliğinden silinir);
  📌 ile arşive attıkların kalıcıdır. Çeviri kartı okuma bitince 1 sn sonra kibarca kapanır, her yerinden taşınabilir.
- **Kutsal metinler (Sefaria):** Tora, Tanah, Tehillim, Mişna, Pirkei Avot, Talmud, Zohar, Sefer Yetzira, Kabala (Sefirot)
  kaynaklarından rastgele ya da konuya göre (ör. "sevgi", "Musa", "sefirot") İbranice metin çeker, Türkçeye çevirir,
  önce İbranicesini sonra Türkçesini sesli okur. ⏮/⏭ ile sırayla gez, "Sırayla devam" açıkken kendiliğinden ilerler;
  son 10 metin yan listede (internetsiz de açılır). Metinler [Sefaria](https://www.sefaria.org) açık kütüphanesinden gelir.

---

## 💻 Gereksinimler
- Windows 10 (2004+) / 11
- İnternet (çeviri + ses için)
- Dinleme modu için önerilen: NVIDIA ekran kartı (yoksa işlemcide daha yavaş çalışır)
- Tarayıcı: **Brave, Google Chrome, Opera, Microsoft Edge** (Chromium tabanlı hepsi)

## 📦 Kurulum
1. Depoyu indir (**Code → Download ZIP**) ve hızlı bir diske çıkar (ör. `D:\TurkceDublaj`).
2. **`KUR.bat`**'a çift tıkla. Python 3.11, paketler ve ses tanıma modeli (~1.6 GB, bir kerelik) kurulur.
   Masaüstünde **İbranice Türkçe Öğren Dublaj** kısayolu oluşur. Ekran alıntısı çevirisi için ardından **`OCR_KUR.bat`** (yönetici izni ister).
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
