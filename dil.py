# -*- coding: utf-8 -*-
"""
DİL AYARLARI — programı başka dillere uyarlamak için sadece bu dosyayı değiştirin.
LANGUAGE SETTINGS — to adapt the program to other languages, edit only this file.

NATIVE  = dublajın yapılacağı ana dil (videolar bu dile çevrilip seslendirilir)
          the language videos are dubbed INTO
LEARN   = öğrenilen dil (öğrenme altyazısı, öğretici sekmesi, kelime kartları)
          the language you are LEARNING
Kodlar Google Translate dil kodlarıdır (ör. en, de, fr, es, ar, ru, iw=İbranice).
Sesler Microsoft Edge TTS adlarıdır. Liste: `edge-tts --list-voices`
"""
NATIVE = "tr"                       # ör. "en", "de", "es"
NATIVE_NAME = "Türkçe"
NATIVE_VOICE_MALE = "tr-TR-AhmetNeural"
NATIVE_VOICE_FEMALE = "tr-TR-EmelNeural"

LEARN = "iw"                        # Google'da İbranice = "iw" (YouTube/Whisper'da "he")
LEARN_ALT = "he"                    # aynı dilin diğer kodu (yoksa LEARN ile aynı yazın)
LEARN_NAME = "İbranice"
LEARN_VOICE_MALE = "he-IL-AvriNeural"
LEARN_VOICE_FEMALE = "he-IL-HilaNeural"
LEARN_SCRIPT = r"[\u0590-\u05FF]"   # öğrenilen dilin harf aralığı (Arapça: [\u0600-\u06FF], Rusça: [\u0400-\u04FF])

# Desteklenen tarayıcılar (Chromium tabanlı hepsi eklentiyi çalıştırır)
BROWSERS = {"brave.exe": "brave://extensions", "chrome.exe": "chrome://extensions",
            "opera.exe": "opera://extensions", "msedge.exe": "edge://extensions",
            "vivaldi.exe": "vivaldi://extensions"}
