# -*- coding: utf-8 -*-
"""EN ÖNEMLİ 300 İBRANİCE KELİME
Seçim: gerçek konuşma dilinden derlenmiş sıklık listesinin (OpenSubtitles, 50 bin kelime) en üst
sıraları + günlük ihtiyaç (beden, ev, yolculuk, yemek, renkler, sayılar). Ön ekli çekimli biçimler değil,
kelimenin temel hali (sözlük biçimi) alındı. Fiillerde mastar (ל-) biçimi.
Biçim: ibranice | okunuş | türkçe | kök (— = kökü yok)"""
RAW = """
אני|ani|ben|—
אתה|ata|sen (erkek)|—
את|at|sen (kadın)|—
הוא|hu|o (erkek)|—
היא|hi|o (kadın)|—
אנחנו|anahnu|biz|—
אתם|atem|siz|—
הם|hem|onlar|—
זה|ze|bu (eril)|—
זאת|zot|bu (dişil)|—
לא|lo|hayır, değil|—
כן|ken|evet|—
מה|ma|ne|—
מי|mi|kim|—
איפה|eyfo|nerede|—
מתי|matay|ne zaman|—
למה|lama|neden|—
איך|eyh|nasıl|—
כמה|kama|kaç, ne kadar|—
איזה|eyze|hangi|—
יש|yeş|var|—
אין|eyn|yok|—
של|şel|-in (iyelik)|—
עם|im|ile|—
על|al|üzerinde, hakkında|—
אל|el|-e doğru|—
בלי|bli|-sız, olmadan|—
גם|gam|de, da|—
רק|rak|sadece|—
אבל|aval|ama|—
או|o|veya|—
אם|im|eğer|—
כי|ki|çünkü|—
אז|az|o zaman|—
עוד|od|daha|—
כבר|kvar|zaten|—
עכשיו|ahşav|şimdi|—
היום|ha-yom|bugün|—
מחר|mahar|yarın|—
אתמול|etmol|dün|—
פה|po|burada|—
שם|şam|orada|—
מאוד|meod|çok|—
קצת|ktsat|biraz|—
הרבה|harbe|çok, birçok|ר־ב־ה
כל|kol|her, bütün|כ־ל־ל
הכול|ha-kol|her şey|כ־ל־ל
משהו|maşehu|bir şey|—
מישהו|mişehu|birisi|—
כלום|klum|hiçbir şey|—
תמיד|tamid|her zaman|—
אף פעם|af paam|asla, hiç|—
אולי|ulay|belki|—
בטח|betah|tabii, kesin|ב־ט־ח
נכון|nahon|doğru|כ־ו־ן
בסדר|be-seder|tamam, iyi|ס־ד־ר
תודה|toda|teşekkürler|י־ד־ה
בבקשה|bevakaşa|lütfen|ב־ק־ש
סליחה|sliha|affedersin|ס־ל־ח
שלום|şalom|merhaba, barış|ש־ל־ם
להתראות|lehitraot|görüşürüz|ר־א־ה
בוקר טוב|boker tov|günaydın|ב־ק־ר
לילה טוב|layla tov|iyi geceler|—
יפה|yafe|güzel|י־פ־ה
טוב|tov|iyi|ט־ו־ב
רע|ra|kötü|ר־ע־ע
גדול|gadol|büyük|ג־ד־ל
קטן|katan|küçük|ק־ט־ן
חדש|hadaş|yeni|ח־ד־ש
ישן|yaşan|eski|י־ש־ן
חם|ham|sıcak|ח־מ־ם
קר|kar|soğuk|ק־ר־ר
קל|kal|kolay, hafif|ק־ל־ל
קשה|kaşe|zor|ק־ש־ה
מהר|maher|hızlı|מ־ה־ר
לאט|leat|yavaş|—
קרוב|karov|yakın|ק־ר־ב
רחוק|rahok|uzak|ר־ח־ק
חשוב|haşuv|önemli|ח־ש־ב
שמח|sameah|mutlu|ש־מ־ח
עצוב|atsuv|üzgün|ע־צ־ב
עייף|ayef|yorgun|ע־י־ף
רעב|raev|aç|ר־ע־ב
צמא|tsame|susamış|צ־מ־א
חולה|hole|hasta|ח־ל־ה
בריא|bari|sağlıklı|ב־ר־א
יקר|yakar|pahalı; sevgili|י־ק־ר
זול|zol|ucuz|ז־ל־ל
פתוח|patuah|açık|פ־ת־ח
סגור|sagur|kapalı|ס־ג־ר
נכון|nahon|doğru|כ־ו־ן
אחר|aher|başka|א־ח־ר
ראשון|rişon|birinci, ilk|ר־א־ש
אחרון|aharon|son|א־ח־ר
להיות|lihyot|olmak|ה־י־ה
לעשות|laasot|yapmak|ע־ש־ה
ללכת|lalehet|gitmek, yürümek|ה־ל־ך
לבוא|lavo|gelmek|ב־ו־א
לרצות|lirtsot|istemek|ר־צ־ה
לדעת|ladaat|bilmek|י־ד־ע
להגיד|lehagid|söylemek|נ־ג־ד
לומר|lomar|demek|א־מ־ר
לדבר|ledaber|konuşmak|ד־ב־ר
לראות|lirot|görmek|ר־א־ה
לשמוע|lişmoa|duymak|ש־מ־ע
להבין|lehavin|anlamak|ב־י־ן
לחשוב|lahşov|düşünmek|ח־ש־ב
לאהוב|leehov|sevmek|א־ה־ב
לתת|latet|vermek|נ־ת־ן
לקחת|lakahat|almak|ל־ק־ח
לקבל|lekabel|almak, kabul etmek|ק־ב־ל
לאכול|leehol|yemek|א־כ־ל
לשתות|liştot|içmek|ש־ת־ה
לישון|lişon|uyumak|י־ש־ן
לקום|lakum|kalkmak|ק־ו־ם
לשבת|laşevet|oturmak|י־ש־ב
לעמוד|laamod|durmak, ayakta durmak|ע־מ־ד
לעבוד|laavod|çalışmak|ע־ב־ד
ללמוד|lilmod|öğrenmek|ל־מ־ד
ללמד|lelamed|öğretmek|ל־מ־ד
לקרוא|likro|okumak; çağırmak|ק־ר־א
לכתוב|lihtov|yazmak|כ־ת־ב
לשאול|lişol|sormak|ש־א־ל
לענות|laanot|cevap vermek|ע־נ־ה
לעזור|laazor|yardım etmek|ע־ז־ר
לחפש|lehapes|aramak|ח־פ־ש
למצוא|limtso|bulmak|מ־צ־א
לצאת|latset|çıkmak|י־צ־א
להיכנס|lehikanes|girmek|כ־נ־ס
לחזור|lahzor|dönmek|ח־ז־ר
להישאר|lehişaer|kalmak|ש־א־ר
להגיע|lehagia|varmak|נ־ג־ע
לנסוע|linsoa|(araçla) gitmek|נ־ס־ע
לטוס|latus|uçmak|ט־ו־ס
לשלם|leşalem|ödemek|ש־ל־ם
לקנות|liknot|satın almak|ק־נ־ה
למכור|limkor|satmak|מ־כ־ר
לפתוח|liftoah|açmak|פ־ת־ח
לסגור|lisgor|kapatmak|ס־ג־ר
להתחיל|lehathil|başlamak|ת־ח־ל
לגמור|ligmor|bitirmek|ג־מ־ר
לחכות|lehakot|beklemek|ח־כ־ה
לשים|lasim|koymak|ש־י־ם
להביא|lehavi|getirmek|ב־ו־א
לשכוח|lişkoah|unutmak|ש־כ־ח
לזכור|lizkor|hatırlamak|ז־כ־ר
להרגיש|lehargiş|hissetmek|ר־ג־ש
לנסות|lenasot|denemek|נ־ס־ה
להמשיך|lehamşih|devam etmek|מ־ש־ך
לשחק|lesahek|oynamak|ש־ח־ק
לשיר|laşir|şarkı söylemek|ש־י־ר
לרקוד|lirkod|dans etmek|ר־ק־ד
לבכות|livkot|ağlamak|ב־כ־ה
לצחוק|litshok|gülmek|צ־ח־ק
להאמין|lehaamin|inanmak|א־מ־ן
לפגוש|lifgoş|buluşmak|פ־ג־ש
להתקשר|lehitkaşer|telefon etmek|ק־ש־ר
לשלוח|lişloah|göndermek|ש־ל־ח
לבשל|levaşel|yemek pişirmek|ב־ש־ל
לנקות|lenakot|temizlemek|נ־ק־ה
לרוץ|larutz|koşmak|ר־ו־ץ
לגור|lagur|oturmak (ikamet)|ג־ו־ר
לחיות|lihyot|yaşamak|ח־י־ה
למות|lamut|ölmek|מ־ו־ת
לתרגם|letargem|tercüme etmek|ת־ר־ג־ם
להתפלל|lehitpalel|dua etmek|פ־ל־ל
לברך|levareh|kutsamak, dua etmek|ב־ר־ך
יכול|yahol|yapabilir|י־כ־ל
צריך|tsarih|gerek, lazım|צ־ר־ך
חייב|hayav|zorunda|ח־י־ב
אפשר|efşar|mümkün|—
אסור|asur|yasak|א־ס־ר
מותר|mutar|serbest, izinli|נ־ת־ר
בית|bayit|ev|—
חדר|heder|oda|ח־ד־ר
דלת|delet|kapı|ד־ל־ת
חלון|halon|pencere|ח־ל־ן
שולחן|şulhan|masa|ש־ל־ח
כיסא|kise|sandalye|—
מיטה|mita|yatak|נ־ט־ה
מטבח|mitbah|mutfak|ט־ב־ח
מפתח|mafteah|anahtar|פ־ת־ח
מים|mayim|su|—
לחם|lehem|ekmek|ל־ח־ם
אוכל|ohel|yemek|א־כ־ל
בשר|basar|et|ב־ש־ר
דג|dag|balık|ד־ג־ג
עוף|of|tavuk|ע־ו־ף
ביצה|beytsa|yumurta|—
חלב|halav|süt|ח־ל־ב
גבינה|gvina|peynir|ג־ב־ן
פרי|pri|meyve|פ־ר־ה
תפוח|tapuah|elma|נ־פ־ח
ירק|yarak|sebze|י־ר־ק
קפה|kafe|kahve|—
תה|te|çay|—
יין|yayin|şarap|—
סוכר|sukar|şeker|—
מלח|melah|tuz|מ־ל־ח
אדם|adam|insan|א־ד־ם
איש|iş|adam|—
אישה|işa|kadın|—
ילד|yeled|çocuk (erkek)|י־ל־ד
ילדה|yalda|kız çocuk|י־ל־ד
אבא|aba|baba|—
אמא|ima|anne|—
אח|ah|erkek kardeş|—
אחות|ahot|kız kardeş|—
בן|ben|oğul|ב־נ־ה
בת|bat|kız (evlat)|ב־נ־ה
משפחה|mişpaha|aile|ש־פ־ח
חבר|haver|arkadaş|ח־ב־ר
חברה|havera|kız arkadaş; şirket|ח־ב־ר
שֵׁם|şem|isim, ad|—
גוף|guf|vücut|—
ראש|roş|baş|ר־א־ש
פנים|panim|yüz|פ־נ־ה
עין|ayin|göz|—
אוזן|ozen|kulak|א־ז־ן
אף|af|burun|—
פֶּה|pe|ağız|—
שן|şen|diş|ש־נ־ן
לחי|lehi|yanak|—
יד|yad|el|—
אצבע|etsba|parmak|—
מרפק|marpek|dirsek|ר־פ־ק
רגל|regel|ayak, bacak|ר־ג־ל
בטן|beten|karın, göbek|ב־ט־ן
לב|lev|kalp|ל־ב־ב
נשמה|neşama|ruh|נ־ש־ם
בגד|beged|elbise, giysi|ב־ג־ד
חולצה|hultsa|gömlek, tişört|—
מכנסיים|mihnasayim|pantolon|כ־נ־ס
נעל|naal|ayakkabı|נ־ע־ל
גרב|gerev|çorap|—
עיר|ir|şehir|ע־י־ר
רחוב|rehov|sokak|ר־ח־ב
דרך|derek|yol|ד־ר־ך
מקום|makom|yer|ק־ו־ם
ארץ|erets|ülke, toprak|—
עולם|olam|dünya|ע־ל־ם
ים|yam|deniz|—
הר|har|dağ|—
עץ|ets|ağaç|ע־צ־ץ
פרח|perah|çiçek|פ־ר־ח
שמש|şemeş|güneş|—
ירח|yareah|ay (gökteki)|—
כוכב|kohav|yıldız|—
גשם|geşem|yağmur|ג־ש־ם
אור|or|ışık|א־ו־ר
אש|eş|ateş|—
אוויר|avir|hava|—
כלב|kelev|köpek|—
חתול|hatul|kedi|—
עכבר|ahbar|fare|—
ציפור|tsipor|kuş|—
סוס|sus|at|—
מכונית|mehonit|araba|כ־ו־ן
אוטובוס|otobus|otobüs|—
רכבת|rakevet|tren|ר־כ־ב
מונית|monit|taksi|—
מטוס|matos|uçak|ט־ו־ס
תחנה|tahana|durak, istasyon|ח־נ־ה
שדה תעופה|sde teufa|havalimanı|ע־ו־ף
מלון|malon|otel|ל־ו־ן
בית חולים|beyt holim|hastane|ח־ל־ה
חנות|hanut|dükkan|ח־נ־ה
מסעדה|misada|restoran|ס־ע־ד
בית כנסת|beyt kneset|sinagog|כ־נ־ס
טלפון|telefon|telefon|—
מחשב|mahşev|bilgisayar|ח־ש־ב
מסך|masah|ekran|ס־כ־ך
מיקרופון|mikrofon|mikrofon|—
קול|kol|ses|—
מוזיקה|muzika|müzik|—
שיר|şir|şarkı|ש־י־ר
ספר|sefer|kitap|ס־פ־ר
מילה|mila|kelime|מ־ל־ל
שפה|safa|dil|—
שאלה|şeela|soru|ש־א־ל
תשובה|tşuva|cevap; tövbe|ש־ו־ב
כסף|kesef|para; gümüş|—
עבודה|avoda|iş|ע־ב־ד
שיעור|şiur|ders|ש־ע־ר
כנס|kenes|kongre|כ־נ־ס
קבוצה|kvutsa|grup|ק־ב־ץ
זמן|zman|zaman|ז־מ־ן
שעה|şaa|saat|—
דקה|daka|dakika|ד־ק־ק
יום|yom|gün|—
לילה|layla|gece|—
בוקר|boker|sabah|ב־ק־ר
ערב|erev|akşam|ע־ר־ב
שבוע|şavua|hafta|ש־ב־ע
חודש|hodeş|ay (takvim)|ח־ד־ש
שנה|şana|yıl|ש־נ־ה
שבת|şabat|Şabat, cumartesi|ש־ב־ת
חג|hag|bayram|ח־ג־ג
חיים|hayim|hayat|ח־י־ה
אהבה|ahava|sevgi, aşk|א־ה־ב
שמחה|simha|sevinç|ש־מ־ח
אמת|emet|gerçek|א־מ־ן
דבר|davar|şey; söz|ד־ב־ר
בעיה|baaya|sorun|—
רעיון|rayon|fikir|ר־ע־ה
קשר|keşer|bağ, ilişki|ק־ש־ר
כוונה|kavana|niyet|כ־ו־ן
אחד|ehad|bir|א־ח־ד
שניים|şnayim|iki|ש־נ־ה
שלוש|şaloş|üç|—
ארבע|arba|dört|ר־ב־ע
חמש|hameş|beş|—
שש|şeş|altı|—
שבע|şeva|yedi|—
שמונה|şmone|sekiz|—
תשע|teşa|dokuz|—
עשר|eser|on|—
מאה|mea|yüz (sayı)|—
אלף|elef|bin|—
לבן|lavan|beyaz|ל־ב־ן
שחור|şahor|siyah|ש־ח־ר
אדום|adom|kırmızı|א־ד־ם
כחול|kahol|mavi|—
ירוק|yarok|yeşil|י־ר־ק
צהוב|tsahov|sarı|צ־ה־ב
ורוד|varod|pembe|—
סגול|sagol|mor|—
כתום|katom|turuncu|—
חום|hum|kahverengi|—
ימין|yamin|sağ|י־מ־ן
שמאל|smol|sol|ש־מ־ל
למעלה|lemala|yukarı|ע־ל־ה
למטה|lemata|aşağı|—
לפני|lifney|önce; önünde|פ־נ־ה
אחרי|aharey|sonra; arkasında|א־ח־ר
בין|beyn|arasında|ב־י־ן
ליד|leyad|yanında|—
בתוך|betoh|içinde|—
יחד|yahad|birlikte|י־ח־ד
"""
WORDS = []
_seen = set()
for line in RAW.strip().splitlines():
    p = line.split("|")
    if len(p) == 4 and p[0] not in _seen:
        _seen.add(p[0])
        WORDS.append({"he": p[0], "rm": p[1], "tr": p[2], "root": "" if p[3] == "—" else p[3]})
