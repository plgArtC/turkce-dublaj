# -*- coding: utf-8 -*-
"""Hazır 100 cümledeki her kelime için elle hazırlanmış sözlük: okunuş | Türkçe anlam | kök (שורש).
'—' = kökü olmayan görev kelimesi (zamir, edat vb.). Ön ekler: ו=ve, ה=belirli, ב=-de, ל=-e/için, מ=-den, ש=ki, כ=gibi/-ince"""
RAW = """
שלום|şalom|merhaba; barış|ש־ל־ם
קוראים|korim|çağırıyorlar (adım…)|ק־ר־א
לי|li|bana|—
דניאל|Daniel|Daniel|—
אני|ani|ben|—
מטורקיה|mi-Turkiya|Türkiye'den|—
מה|ma|ne|—
שלומך|şlomha|nasılsın (senin esenliğin)|ש־ל־ם
בסדר|be-seder|iyi, tamam (düzende)|ס־ד־ר
תודה|toda|teşekkürler|י־ד־ה
ואתה|ve-ata|ya sen? (ve sen)|—
זה|ze|bu|—
החבר|ha-haver|arkadaş (belirli)|ח־ב־ר
שלי|şeli|benim|—
גם|gam|de, da, ayrıca|—
הוא|hu|o (erkek)|—
בא|ba|geldi / geliyor|ב־ו־א
לכאן|le-kan|buraya|—
בפעם|ba-paam|… defa / kerede|פ־ע־ם
הראשונה|ha-rişona|ilk (belirli)|ר־א־ש
אנחנו|anahnu|biz|—
קבוצה|kvutsa|grup|ק־ב־ץ
וכולנו|ve-kulanu|ve hepimiz|כ־ל־ל
כאן|kan|burada|—
בשביל|bişvil|için|ש־ב־ל
הכנס|ha-kenes|kongre (belirli)|כ־נ־ס
מאיפה|me-eyfo|nereden|—
אתה|ata|sen (erkek)|—
באת|bata|geldin|ב־ו־א
לכנס|la-kenes|kongreye|כ־נ־ס
היא|hi|o (kadın)|—
אחותי|ahoti|kız kardeşim|א־ח־ה
בן|ben|oğul; ("ben adam" = insan)|ב־נ־ה
אדם|adam|insan, kişi|א־ד־ם
טוב|tov|iyi|ט־ו־ב
מאוד|meod|çok|—
הם|hem|onlar|—
מגיעים|magiim|geliyorlar, varıyorlar|נ־ג־ע
מחר|mahar|yarın|—
ואתם|ve-atem|ve siz|—
מתי|matay|ne zaman|—
מי|mi|kim|—
לא|lo|hayır; değil|—
מכיר|makir|tanıyorum|נ־כ־ר
אותו|oto|onu (erkek)|—
נעים|naim|hoş, memnun|נ־ע־ם
מקווה|mekave|umuyorum|ק־ו־ה
שניפגש|şe-nipageş|ki buluşalım|פ־ג־ש
שוב|şuv|yine, tekrar|ש־ו־ב
כן|ken|evet|—
נכון|nahon|doğru|כ־ו־ן
חושב|hoşev|düşünüyorum|ח־ש־ב
דבר|davar|şey|ד־ב־ר
יש|yeş|var|—
פה|po|burada|—
אינטרנט|internet|internet|—
אין|eyn|yok|—
מצטער|mitstaer|üzgünüm, kusura bakma|צ־ע־ר
שאלה|şeela|soru|ש־א־ל
אפשר|efşar|mümkün; …ebilir miyim|—
לשאול|lişol|sormak|ש־א־ל
בכלל|bihlal|hiç, aslında|כ־ל־ל
זמן|zman|zaman, vakit|ז־מ־ן
עכשיו|ahşav|şimdi|—
לדבר|ledaber|konuşmak|ד־ב־ר
אחר|ahar|sonra; başka|א־ח־ר
כך|kah|böyle ("ahar kah" = sonra)|—
רוצה|rotse|istiyorum|ר־צ־ה
קפה|kafe|kahve|—
לבוא|lavo|gelmek|ב־ו־א
איתך|itha|seninle|—
אבל|aval|ama|—
יכול|yahol|yapabilirim|י־כ־ל
לעזור|laazor|yardım etmek|ע־ז־ר
בבקשה|bevakaşa|lütfen|ב־ק־ש
שום|şum|hiçbir|—
בעיה|baaya|sorun|—
הכול|ha-kol|her şey|כ־ל־ל
צריך|tsarih|gerek; ihtiyacım var|צ־ר־ך
משהו|maşehu|bir şey|—
כלום|klum|hiçbir şey|—
מישהו|mişehu|birisi|—
אף|af|hiç ("af ehad" = kimse)|—
אחד|ehad|bir|א־ח־ד
חייב|hayav|zorundayım|ח־י־ב
לעשות|laasot|yapmak|ע־ש־ה
את|et|(belirli nesne işareti)|—
דרך|derek|yol|ד־ר־ך
אחרת|aheret|başka (dişil); yoksa|א־ח־ר
איפה|eyfo|nerede|—
השירותים|ha-şerutim|tuvalet|ש־ר־ת
קרוב|karov|yakın|ק־ר־ב
באיזו|be-eyzo|hangi (…de)|—
שעה|şaa|saat|—
השיעור|ha-şiur|ders (belirli)|ש־ע־ר
מתחיל|matkhil|başlıyor|ת־ח־ל
ומתי|u-matay|ve ne zaman|—
נגמר|nigmar|bitiyor|ג־מ־ר
כמה|kama|kaç, ne kadar|—
עולה|ole|tutuyor (fiyat); çıkıyor|ע־ל־ה
יקר|yakar|pahalı|י־ק־ר
מדי|miday|fazla, çok fazla|—
איך|eyh|nasıl|—
מגיע|magia|varıyorum, gidiyorum|נ־ג־ע
לשם|leşam|oraya|—
ברגל|ba-regel|yürüyerek|ר־ג־ל
למה|lama|neden|—
כולם|kulam|herkes|כ־ל־ל
היום|ha-yom|bugün|—
קרה|kara|oldu|ק־ר־ה
עושים|osim|yapıyoruz|ע־ש־ה
לאן|lean|nereye|—
הולכים|holhim|gidiyoruz|ה־ל־ך
של|şel|-in, -ın (iyelik)|—
התיק|ha-tik|çanta (belirli)|—
הזה|ha-ze|bu (belirli)|—
שלך|şelha|senin|—
איזה|eyze|hangi|—
אוטובוס|otobus|otobüs|—
נוסע|nosea|gidiyor (araçla)|נ־ס־ע
למרכז|la-merkaz|merkeze|ר־כ־ז
העיר|ha-ir|şehir (belirli)|ע־י־ר
מתכוון|mitkaven|kastediyorsun|כ־ו־ן
הבנתי|havanti|anladım|ב־י־ן
בדיוק|bediyuk|tam olarak|ד־י־ק
אומרים|omrim|diyorlar, denir|א־מ־ר
בעברית|be-ivrit|İbranice|ע־ב־ר
להגיע|lehagia|varmak, ulaşmak|נ־ג־ע
לשדה|lisde|-alanına|ש־ד־ה
התעופה|ha-teufa|uçuş ("sde ha-teufa" = havalimanı)|ע־ו־ף
הטיסה|ha-tisa|uçuş (belirli)|ט־ו־ס
בבוקר|ba-boker|sabah|ב־ק־ר
לנוח|lanuah|dinlenmek|נ־ו־ח
קצת|ktsat|biraz|—
עייף|ayef|yorgun|ע־י־ף
מנסה|menase|deniyorum|נ־ס־ה
למצוא|limtso|bulmak|מ־צ־א
מונית|monit|taksi|—
לומד|lomed|öğreniyorum|ל־מ־ד
כל|kol|her|כ־ל־ל
יום|yom|gün|—
כדי|kdey|-mek için|—
עברית|ivrit|İbranice|ע־ב־ר
הולך|holeh|gidiyorum|ה־ל־ך
לאכול|leehol|yemek yemek|א־כ־ל
להחליף|lehahlif|değiştirmek, bozdurmak|ח־ל־ף
כסף|kesef|para|—
צ'יינג'|çeync|döviz bürosu|—
צריכים|tsrihim|gerekiyor (biz)|צ־ר־ך
לקום|lakum|kalkmak|ק־ו־ם
מוקדם|mukdam|erken|ק־ד־ם
נאחר|neaher|geç kalırız|א־ח־ר
לדעת|ladaat|bilmek|י־ד־ע
כי|ki|çünkü|—
חשוב|haşuv|önemli|ח־ש־ב
עוד|od|daha|—
לחזור|lahzor|dönmek|ח־ז־ר
הביתה|habayta|eve|—
יפה|yafe|güzel|י־פ־ה
אתמול|etmol|dün|—
בערב|ba-erev|akşam|ע־ר־ב
היה|haya|idi, vardı|ה־י־ה
שיעור|şiur|ders|ש־ע־ר
נהדר|nehedar|harika|ה־ד־ר
פעם|paam|kez ("af paam" = hiç)|פ־ע־ם
הייתי|hayiti|bulundum, idim|ה־י־ה
בישראל|be-Yisrael|İsrail'de|—
לפני|lifney|önce|פ־נ־ה
שכחתי|şahahti|unuttum|ש־כ־ח
הדרכון|ha-darkon|pasaport (belirli)|—
בחדר|ba-heder|odada|—
אמרת|amarta|dedin|א־מ־ר
שמעתי|şamati|duydum|ש־מ־ע
אותך|otha|seni|—
ראיתי|raiti|gördüm|ר־א־ה
אמר|amar|dedi|א־מ־ר
חשבתי|haşavti|düşündüm|ח־ש־ב
עליך|aleha|senin hakkında|—
וכתבתי|ve-katavti|ve yazdım|כ־ת־ב
לך|leha|sana|—
הודעה|hodaa|mesaj|י־ד־ע
עשית|asita|yaptın|ע־ש־ה
הלכתי|halahti|yürüdüm, gittim|ה־ל־ך
לאיבוד|le-ibud|kaybolmak ("halahti le-ibud" = kayboldum)|א־ב־ד
עזר|azar|yardım etti|ע־ז־ר
כבר|kvar|zaten, artık|—
ידעתי|yadati|biliyordum|י־ד־ע
נלך|neleh|gideceğiz|ה־ל־ך
ביחד|beyahad|birlikte|י־ח־ד
לשיעור|la-şiur|derse|ש־ע־ר
אל|al|(olumsuz emir) yapma|—
תדאג|tidag|endişelen|ד־א־ג
יהיה|yihye|olacak|ה־י־ה
אבוא|avo|geleceğim|ב־ו־א
בשנה|ba-şana|yılda|ש־נ־ה
הבאה|ha-baa|gelecek (sonraki)|ב־ו־א
אכתוב|ehtov|yazacağım|כ־ת־ב
תן|ten|ver|נ־ת־ן
הטלפון|ha-telefon|telefon (belirli)|—
אשאר|eşaer|kalacağım|ש־א־ר
שבוע|şavua|hafta|ש־ב־ע
ואז|ve-az|ve sonra|—
אחזור|ahzor|döneceğim|ח־ז־ר
חכה|hake|bekle|ח־כ־ה
אהיה|ehye|olacağım|ה־י־ה
שם|şam|orada|—
בעוד|beod|… sonra (zaman)|—
חמש|hameş|beş|—
דקות|dakot|dakika|—
אולי|ulay|belki|—
לים|la-yam|denize|—
שנוכל|şe-nuhal|ki yapabileceğiz|י־כ־ל
בוא|bo|gel, hadi|ב־ו־א
מאוחר|meuhar|geç|א־ח־ר
תראה|tire|bak|ר־א־ה
האוטובוס|ha-otobus|otobüs (belirli)|—
תיקח|tikah|al, götür|ל־ק־ח
אותי|oti|beni|—
לכתובת|la-ktovet|adrese|כ־ת־ב
הזאת|ha-zot|bu (dişil, belirli)|—
תפנה|tifne|dön|פ־נ־ה
ימינה|yamina|sağa|י־מ־ן
תמשיך|tamşih|devam et|מ־ש־ך
ישר|yaşar|düz|י־ש־ר
המלון|ha-malon|otel (belirli)|ל־ו־ן
ליד|leyad|yanında|—
הים|ha-yam|deniz (belirli)|—
רחוק|rahok|uzak|ר־ח־ק
יורד|yored|iniyorum|י־ר־ד
בתחנה|ba-tahana|durakta|ח־נ־ה
המקום|ha-makom|yer (belirli)|ק־ו־ם
גדול|gadol|büyük|ג־ד־ל
לוקח|loke'ah|sürüyor; alıyor|ל־ק־ח
מכאן|mikan|buradan|—
קודם|kodem|önce|ק־ד־ם
למלון|la-malon|otele|ל־ו־ן
ואחרי|ve-aharey|ve sonra|א־ח־ר
אליך|eleha|sana (doğru)|—
אולם|ulam|salon|—
לראות|lirot|görmek|ר־א־ה
מספיק|maspik|yeter|ס־פ־ק
ללכת|lalehet|yürümek, gitmek|ה־ל־ך
ירד|yarad|yağdı (indi)|י־ר־ד
גשם|geşem|yağmur|ג־ש־ם
לשלם|leşalem|ödemek|ש־ל־ם
בכרטיס|be-kartis|kartla|—
מזומן|mezuman|nakit|ז־מ־ן
רק|rak|sadece|—
מסתכל|mistakel|bakıyorum|ס־כ־ל
שניים|şnayim|iki (tane)|ש־נ־ה
מזה|mi-ze|bundan|—
וגם|ve-gam|ve ayrıca|—
מים|mayim|su|—
רעב|raev|aç|ר־ע־ב
נאכל|nohal|yiyelim|א־כ־ל
בלי|bli|-siz, olmadan|—
בשר|basar|et|ב־ש־ר
האוכל|ha-ohel|yemek (belirli)|א־כ־ל
ממש|mamaş|gerçekten|מ־ש־ש
טעים|taim|lezzetli|ט־ע־ם
החשבון|ha-heşbon|hesap (belirli)|ח־ש־ב
אוהב|ohev|seviyorum|א־ה־ב
המנה|ha-mana|yemek porsiyonu (belirli)|מ־נ־ה
תמיד|tamid|her zaman|—
אוכל|ohel|yiyorum|א־כ־ל
אותה|ota|onu (dişil)|—
ארוחת|aruhat|… yemeği (öğün)|א־ר־ח
הבוקר|ha-boker|sabah (belirli)|ב־ק־ר
בשבע|be-şeva|saat yedide|ש־ב־ע
בשבת|be-Şabat|Şabat'ta|ש־ב־ת
החנויות|ha-hanuyot|dükkanlar|ח־נ־ה
סגורות|sgurot|kapalı (çoğul)|ס־ג־ר
חייבים|hayavim|zorundayız|ח־י־ב
לקנות|liknot|satın almak|ק־נ־ה
שמח|sameah|mutlu|ש־מ־ח
להיות|lihyot|olmak|ה־י־ה
מרגיש|margiş|hissediyorum|ר־ג־ש
כמו|kmo|gibi|—
בבית|ba-bayit|evde|—
שזה|şe-ze|ki bu|—
רעיון|rayon|fikir|ר־ע־ה
בטוח|batuah|emin|ב־ט־ח
צודק|tsodek|haklı|צ־ד־ק
קשה|kaşe|zor|ק־ש־ה
באמת|beemet|gerçekten|א־מ־ן
מדהים|madhim|harika, şaşırtıcı|ד־ה־ם
כזה|kaze|böyle|—
התגעגעתי|hitgaagati|özledim|ג־ע־ג־ע
יודע|yodea|biliyorum|י־ד־ע
רבה|raba|çok (teşekkür)|ר־ב־ב
על|al|üzerine; için|—
באתי|bati|geldim|ב־ו־א
להשתתף|lehiştatef|katılmak|ש־ת־ף
בכנס|ba-kenes|kongrede|כ־נ־ס
העולמי|ha-olami|dünya (sıfat, belirli)|ע־ל־ם
כולנו|kulanu|hepimiz|כ־ל־ל
לב|lev|kalp|ל־ב־ב
הקשר|ha-keşer|bağ (belirli)|ק־ש־ר
בין|beyn|arasında|ב־י־ן
החברים|ha-haverim|arkadaşlar, dostlar|ח־ב־ר
הדבר|ha-davar|şey (belirli)|ד־ב־ר
הכי|ha-hi|en|—
אהבתי|ahavti|sevdim|א־ה־ב
לחשוב|lahşov|düşünmek|ח־ש־ב
השני|ha-şeni|diğeri ("ehad al ha-şeni" = birbirimiz)|ש־נ־ה
האור|ha-or|ışık (belirli)|א־ו־ר
מתגלה|mitgale|ortaya çıkar|ג־ל־ה
בלב|ba-lev|kalpte|ל־ב־ב
כשאנחנו|keşe-anahnu|biz …-ince|—
מתחברים|mithabrim|birleşiyoruz, bağlanıyoruz|ח־ב־ר
לתרגם|letargem|tercüme etmek|ת־ר־ג־ם
באיזה|be-eyze|hangi (…de)|—
שולחן|şulhan|masa|ש־ל־ח
יושבים|yoşvim|oturuyoruz|י־ש־ב
מקום|makom|yer|ק־ו־ם
לידך|leyadha|yanında (senin)|—
בואו|bou|gelin, hadi (çoğul)|ב־ו־א
נשיר|naşir|şarkı söyleyelim|ש־י־ר
להתראות|lehitraot|görüşürüz|ר־א־ה
חבר|haver|arkadaş, dost|ח־ב־ר
תשמור|tişmor|koru, dikkat et|ש־מ־ר
עצמך|atsmeha|kendin|ע־צ־ם
"""
LEX = {}
for line in RAW.strip().splitlines():
    p = line.split("|")
    if len(p) == 4:
        LEX[p[0]] = {"rm": p[1], "tr": p[2], "root": "" if p[3] == "—" else p[3]}

# Dilbilgisi bilgisi (kelime türü · özellikler). Fiillerde: binyan · zaman · şahıs/cinsiyet/sayı
GRAM_RAW = """
שלום|isim · eril tekil · selamlaşma
קוראים|fiil · pa'al · şimdiki z. · eril çoğul (kalıp: "bana … diyorlar")
לי|edat + zamir · ל + אני = bana
דניאל|özel isim
אני|şahıs zamiri · 1. tekil · cinsiyetsiz
מטורקיה|ön ek מ (-den) + özel isim
מה|soru kelimesi
שלומך|isim + iyelik eki · שלום + ך (senin, eril)
בסדר|zarf öbeği · ב (-de) + סדר (düzen)
תודה|isim · dişil · ünlem olarak kullanılır
ואתה|bağlaç ו (ve) + şahıs zamiri · 2. tekil eril
זה|işaret zamiri · eril tekil
החבר|ha (belirli) + isim · eril tekil
שלי|iyelik zamiri · 1. tekil (benim)
גם|zarf / bağlaç
הוא|şahıs zamiri · 3. tekil eril
בא|fiil · pa'al · geçmiş/şimdiki z. · 3. tekil eril
לכאן|yön zarfı · ל + כאן
בפעם|edat ב + isim · dişil tekil
הראשונה|ha + sıra sayı sıfatı · dişil tekil
אנחנו|şahıs zamiri · 1. çoğul
קבוצה|isim · dişil tekil
וכולנו|ו (ve) + כל + נו (hepimiz)
כאן|yer zarfı
בשביל|edat · için
הכנס|ha + isim · eril tekil
מאיפה|soru kelimesi · מ + איפה (nereden)
אתה|şahıs zamiri · 2. tekil eril (kadına: את)
באת|fiil · pa'al · geçmiş z. · 2. tekil eril
לכנס|ל + (ha) + isim · eril
היא|şahıs zamiri · 3. tekil dişil
אחותי|isim + iyelik · אחות (kız kardeş, dişil) + י (benim)
בן|isim · eril tekil
אדם|isim · eril tekil
טוב|sıfat · eril tekil (dişil: טובה)
מאוד|zarf · derece
הם|şahıs zamiri · 3. çoğul eril
מגיעים|fiil · hif'il · şimdiki z. · eril çoğul
מחר|zaman zarfı
ואתם|ו + şahıs zamiri · 2. çoğul eril
מתי|soru kelimesi · zaman
מי|soru kelimesi · kişi
לא|olumsuzluk edatı
מכיר|fiil · hif'il · şimdiki z. · eril tekil
אותו|nesne zamiri · את + הוא (onu)
נעים|sıfat · eril tekil
מקווה|fiil · pi'el · şimdiki z. · eril tekil
שניפגש|ש (ki) + fiil · nif'al · gelecek z. · 1. çoğul
שוב|zarf
כן|evet / onay
נכון|sıfat · eril tekil · "doğru"
חושב|fiil · pa'al · şimdiki z. · eril tekil
דבר|isim · eril tekil
יש|varlık bildiren kelime (var)
פה|yer zarfı
אינטרנט|isim · eril (alıntı)
אין|olumsuz varlık (yok)
מצטער|fiil · hitpa'el · şimdiki z. · eril tekil
שאלה|isim · dişil tekil
אפשר|kipsel kelime · mümkün
לשאול|fiil · pa'al · mastar
בכלל|zarf · ב + כלל
זמן|isim · eril tekil
עכשיו|zaman zarfı
לדבר|fiil · pi'el · mastar
אחר|zarf / sıfat · eril
כך|zarf
רוצה|fiil · pa'al · şimdiki z. · eril/dişil tekil
קפה|isim · eril (alıntı)
לבוא|fiil · pa'al · mastar
איתך|edat + zamir · עם + אתה (seninle)
אבל|bağlaç
יכול|fiil · pa'al · şimdiki z. · eril tekil
לעזור|fiil · pa'al · mastar
בבקשה|kalıp ifade · lütfen
שום|belirleyici · olumsuz (hiçbir)
בעיה|isim · dişil tekil
הכול|ha + belirleyici (her şey)
צריך|sıfat-fiil · eril tekil (gereklilik)
משהו|belgisiz zamir
כלום|belgisiz zamir · olumsuz
מישהו|belgisiz zamir · kişi
אף|olumsuz edat
אחד|sayı · eril (dişil: אחת)
חייב|sıfat · eril tekil (zorunda)
לעשות|fiil · pa'al · mastar
את|belirli nesne işareti (çevrilmez)
דרך|isim · dişil/eril tekil
אחרת|sıfat · dişil tekil / zarf (yoksa)
איפה|soru kelimesi · yer
השירותים|ha + isim · eril çoğul
קרוב|sıfat · eril tekil
באיזו|ב + soru sıfatı · dişil
שעה|isim · dişil tekil
השיעור|ha + isim · eril tekil
מתחיל|fiil · hif'il · şimdiki z. · eril tekil
ומתי|ו + soru kelimesi
נגמר|fiil · nif'al · şimdiki/geçmiş z. · eril tekil
כמה|soru kelimesi · miktar
עולה|fiil · pa'al · şimdiki z. · eril tekil
יקר|sıfat · eril tekil
מדי|zarf · fazla
איך|soru kelimesi · nasıl
מגיע|fiil · hif'il · şimdiki z. · eril tekil
לשם|yön zarfı · ל + שם
ברגל|ב + isim · dişil (ayak)
למה|soru kelimesi · neden
כולם|belirleyici + zamir (herkes)
היום|ha + isim · zaman zarfı (bugün)
קרה|fiil · pa'al · geçmiş z. · 3. tekil eril
עושים|fiil · pa'al · şimdiki z. · eril çoğul
לאן|soru kelimesi · yön
הולכים|fiil · pa'al · şimdiki z. · eril çoğul
של|iyelik edatı
התיק|ha + isim · eril tekil
הזה|ha + işaret sıfatı · eril tekil
שלך|iyelik zamiri · 2. tekil eril
איזה|soru sıfatı · eril
אוטובוס|isim · eril (alıntı)
נוסע|fiil · pa'al · şimdiki z. · eril tekil
למרכז|ל + isim · eril tekil
העיר|ha + isim · dişil tekil
מתכוון|fiil · hitpa'el · şimdiki z. · eril tekil
הבנתי|fiil · hif'il · geçmiş z. · 1. tekil
בדיוק|zarf · ב + דיוק
אומרים|fiil · pa'al · şimdiki z. · eril çoğul
בעברית|ב + isim · dişil (dil adı)
להגיע|fiil · hif'il · mastar
לשדה|ל + isim (tamlama) · eril
התעופה|ha + isim · dişil
הטיסה|ha + isim · dişil tekil
בבוקר|ב + isim · eril
לנוח|fiil · pa'al · mastar
קצת|zarf · miktar
עייף|sıfat · eril tekil
מנסה|fiil · pi'el · şimdiki z. · eril tekil
למצוא|fiil · pa'al · mastar
מונית|isim · dişil tekil
לומד|fiil · pa'al · şimdiki z. · eril tekil
כל|belirleyici (her)
יום|isim · eril tekil
כדי|bağlaç · amaç
עברית|isim · dişil (dil adı)
הולך|fiil · pa'al · şimdiki z. · eril tekil
לאכול|fiil · pa'al · mastar
להחליף|fiil · hif'il · mastar
כסף|isim · eril tekil
צ'יינג'|isim · eril (alıntı)
צריכים|sıfat-fiil · eril çoğul (gereklilik)
לקום|fiil · pa'al · mastar
מוקדם|zarf / sıfat · eril
נאחר|fiil · pi'el · gelecek z. · 1. çoğul
לדעת|fiil · pa'al · mastar
כי|bağlaç · sebep
חשוב|sıfat · eril tekil
עוד|zarf · daha
לחזור|fiil · pa'al · mastar
הביתה|yön zarfı · eve
יפה|sıfat · eril/dişil tekil
אתמול|zaman zarfı
בערב|ב + isim · eril
היה|fiil · pa'al · geçmiş z. · 3. tekil eril
שיעור|isim · eril tekil
נהדר|sıfat · eril tekil
פעם|isim · dişil tekil
הייתי|fiil · pa'al · geçmiş z. · 1. tekil
בישראל|ב + özel isim
לפני|edat · önce
שכחתי|fiil · pa'al · geçmiş z. · 1. tekil
הדרכון|ha + isim · eril tekil
בחדר|ב + isim · eril tekil
אמרת|fiil · pa'al · geçmiş z. · 2. tekil eril
שמעתי|fiil · pa'al · geçmiş z. · 1. tekil
אותך|nesne zamiri · את + אתה (seni)
ראיתי|fiil · pa'al · geçmiş z. · 1. tekil
אמר|fiil · pa'al · geçmiş z. · 3. tekil eril
חשבתי|fiil · pa'al · geçmiş z. · 1. tekil
עליך|edat + zamir · על + אתה
וכתבתי|ו + fiil · pa'al · geçmiş z. · 1. tekil
לך|edat + zamir · ל + אתה (sana)
הודעה|isim · dişil tekil
עשית|fiil · pa'al · geçmiş z. · 2. tekil eril
הלכתי|fiil · pa'al · geçmiş z. · 1. tekil
לאיבוד|ל + isim · kalıp
עזר|fiil · pa'al · geçmiş z. · 3. tekil eril
כבר|zarf
ידעתי|fiil · pa'al · geçmiş z. · 1. tekil
נלך|fiil · pa'al · gelecek z. · 1. çoğul
ביחד|zarf · birlikte
לשיעור|ל + (ha) + isim · eril
אל|olumsuz emir edatı
תדאג|fiil · pa'al · gelecek/emir · 2. tekil eril
יהיה|fiil · pa'al · gelecek z. · 3. tekil eril
אבוא|fiil · pa'al · gelecek z. · 1. tekil
בשנה|ב + isim · dişil tekil
הבאה|ha + sıfat-fiil · dişil tekil
אכתוב|fiil · pa'al · gelecek z. · 1. tekil
תן|fiil · pa'al · emir · 2. tekil eril
הטלפון|ha + isim · eril tekil
אשאר|fiil · nif'al · gelecek z. · 1. tekil
שבוע|isim · eril tekil
ואז|ו + zarf
אחזור|fiil · pa'al · gelecek z. · 1. tekil
חכה|fiil · pi'el · emir · 2. tekil eril
אהיה|fiil · pa'al · gelecek z. · 1. tekil
שם|yer zarfı
בעוד|edat · (zaman) sonra
חמש|sayı · dişil
דקות|isim · dişil çoğul
אולי|zarf · olasılık
לים|ל + (ha) + isim · eril
שנוכל|ש + fiil · pa'al · gelecek z. · 1. çoğul
בוא|fiil · pa'al · emir · 2. tekil eril
מאוחר|sıfat / zarf · eril
תראה|fiil · pa'al · emir/gelecek · 2. tekil eril
האוטובוס|ha + isim · eril tekil
תיקח|fiil · pa'al · gelecek/emir · 2. tekil eril
אותי|nesne zamiri · את + אני (beni)
לכתובת|ל + isim · dişil tekil
הזאת|ha + işaret sıfatı · dişil tekil
תפנה|fiil · pa'al · gelecek/emir · 2. tekil eril
ימינה|yön zarfı
תמשיך|fiil · hif'il · gelecek/emir · 2. tekil eril
ישר|zarf / sıfat · eril
המלון|ha + isim · eril tekil
ליד|edat · yanında
הים|ha + isim · eril tekil
רחוק|sıfat · eril tekil
יורד|fiil · pa'al · şimdiki z. · eril tekil
בתחנה|ב + (ha) + isim · dişil tekil
המקום|ha + isim · eril tekil
גדול|sıfat · eril tekil
לוקח|fiil · pa'al · şimdiki z. · eril tekil
מכאן|yer zarfı · מ + כאן
קודם|zarf
למלון|ל + (ha) + isim · eril
ואחרי|ו + edat
אליך|edat + zamir · אל + אתה
אולם|isim · eril tekil
לראות|fiil · pa'al · mastar
מספיק|sıfat / zarf · yeterli
ללכת|fiil · pa'al · mastar
ירד|fiil · pa'al · geçmiş z. · 3. tekil eril
גשם|isim · eril tekil
לשלם|fiil · pi'el · mastar
בכרטיס|ב + isim · eril tekil
מזומן|isim · eril tekil
רק|zarf · sadece
מסתכל|fiil · hitpa'el · şimdiki z. · eril tekil
שניים|sayı · eril
מזה|מ + işaret zamiri
וגם|ו + zarf
מים|isim · eril çoğul (hep çoğul)
רעב|sıfat · eril tekil
נאכל|fiil · pa'al · gelecek z. · 1. çoğul
בלי|edat · -sız
בשר|isim · eril tekil
האוכל|ha + isim · eril tekil
ממש|zarf
טעים|sıfat · eril tekil
החשבון|ha + isim · eril tekil
אוהב|fiil · pa'al · şimdiki z. · eril tekil
המנה|ha + isim · dişil tekil
תמיד|zarf · sıklık
אוכל|fiil · pa'al · şimdiki z. · eril tekil
אותה|nesne zamiri · את + היא (onu, dişil)
ארוחת|isim (tamlama hali) · dişil
הבוקר|ha + isim · eril
בשבע|ב + sayı · dişil
בשבת|ב + (ha) + isim · dişil
החנויות|ha + isim · dişil çoğul
סגורות|sıfat (edilgen) · dişil çoğul
חייבים|sıfat · eril çoğul (zorunda)
לקנות|fiil · pa'al · mastar
שמח|sıfat · eril tekil
להיות|fiil · pa'al · mastar
מרגיש|fiil · hif'il · şimdiki z. · eril tekil
כמו|edat · gibi
בבית|ב + (ha) + isim · eril tekil
שזה|ש + işaret zamiri
רעיון|isim · eril tekil
בטוח|sıfat · eril tekil
צודק|fiil/sıfat · pa'al · şimdiki z. · eril tekil
קשה|sıfat · eril/dişil tekil
באמת|zarf · ב + אמת (gerçek)
מדהים|sıfat (hif'il) · eril tekil
כזה|sıfat · eril tekil (böyle bir)
התגעגעתי|fiil · hitpa'el · geçmiş z. · 1. tekil
יודע|fiil · pa'al · şimdiki z. · eril tekil
רבה|sıfat · dişil tekil
על|edat
באתי|fiil · pa'al · geçmiş z. · 1. tekil
להשתתף|fiil · hitpa'el · mastar
בכנס|ב + (ha) + isim · eril
העולמי|ha + sıfat · eril tekil
כולנו|belirleyici + zamir (hepimiz)
לב|isim · eril tekil
הקשר|ha + isim · eril tekil
בין|edat · arasında
החברים|ha + isim · eril çoğul
הדבר|ha + isim · eril tekil
הכי|derece zarfı · en
אהבתי|fiil · pa'al · geçmiş z. · 1. tekil
לחשוב|fiil · pa'al · mastar
השני|ha + sıra sayı sıfatı · eril tekil
האור|ha + isim · eril tekil
מתגלה|fiil · hitpa'el · şimdiki z. · eril tekil
בלב|ב + (ha) + isim · eril
כשאנחנו|כש (-ince) + şahıs zamiri
מתחברים|fiil · hitpa'el · şimdiki z. · eril çoğul
לתרגם|fiil · pi'el (4 harfli kök) · mastar
באיזה|ב + soru sıfatı · eril
שולחן|isim · eril tekil
יושבים|fiil · pa'al · şimdiki z. · eril çoğul
מקום|isim · eril tekil
לידך|edat + zamir · ליד + אתה
בואו|fiil · pa'al · emir · 2. çoğul
נשיר|fiil · pa'al · gelecek z. · 1. çoğul
להתראות|fiil · hitpa'el · mastar (vedalaşma)
חבר|isim · eril tekil (dişil: חברה)
תשמור|fiil · pa'al · gelecek/emir · 2. tekil eril
עצמך|dönüşlü zamir · 2. tekil eril (kendin)
"""
GRAM = {}
for line in GRAM_RAW.strip().splitlines():
    w, _, g = line.partition("|")
    GRAM[w] = g
