# -*- coding: utf-8 -*-
"""KATEGORİLİ TEMEL İBRANİCE SÖZLÜK (kelime kartları için)
Seçim ilkeleri: konuşma dilinde en sık kullanılan kelimeler (OpenSubtitles sıklık listesi) + günlük hayatta
ve İsrail yolculuğunda gerçekten gereken kelimeler. Her kategori kendi içinde önem sırasına göre dizildi.
 - Fiiller mastar (ל-) hâlinde; yanında şimdiki zaman eril tekil biçimi notta.
 - Sıfatlar eril tekil; dişil biçimi notta.
 - İsimlerde cinsiyet notta (e = eril, d = dişil); düzensiz çoğullar notta.
Biçim: kategori | ibranice | okunuş | türkçe | kök (— yok) | not
Başka dil için: aynı biçimde yeni bir dosya yazmanız yeterli."""

KATEGORILER = [
    "Selamlaşma ve kalıplar", "Zamirler", "Soru kelimeleri", "Edat ve bağlaçlar", "Zarflar",
    "Fiiller", "Sıfatlar", "Aile ve insanlar", "Beden", "Ev ve eşyalar", "Yiyecek ve içecek",
    "Giysiler", "Şehir ve yolculuk", "Doğa ve hava", "Hayvanlar", "Zaman ve takvim",
    "Sayılar", "Renkler", "İş, okul, teknoloji", "Duygu ve soyut", "Kongre ve ruhsal",
]

RAW = """
Selamlaşma ve kalıplar|שלום|şalom|merhaba; hoşça kal; barış|ש־ל־ם|e
Selamlaşma ve kalıplar|בוקר טוב|boker tov|günaydın|ב־ק־ר|cevap: בוקר אור (boker or)
Selamlaşma ve kalıplar|ערב טוב|erev tov|iyi akşamlar|ע־ר־ב|
Selamlaşma ve kalıplar|לילה טוב|layla tov|iyi geceler|ל־י־ל|
Selamlaşma ve kalıplar|להתראות|lehitraot|görüşürüz|ר־א־ה|
Selamlaşma ve kalıplar|ביי|bay|bay bay (günlük)|—|
Selamlaşma ve kalıplar|תודה|toda|teşekkürler|י־ד־ה|
Selamlaşma ve kalıplar|תודה רבה|toda raba|çok teşekkürler|י־ד־ה|
Selamlaşma ve kalıplar|בבקשה|bevakaşa|lütfen; buyurun|ב־ק־ש|
Selamlaşma ve kalıplar|סליחה|sliha|affedersiniz; pardon|ס־ל־ח|
Selamlaşma ve kalıplar|מה שלומך|ma şlomha|nasılsın? (erkeğe)|ש־ל־ם|kadına: מה שלומך (ma şlomeh)
Selamlaşma ve kalıplar|מה נשמע|ma nişma|ne haber?|ש־מ־ע|
Selamlaşma ve kalıplar|בסדר|be-seder|tamam; iyiyim|ס־ד־ר|
Selamlaşma ve kalıplar|הכול בסדר|ha-kol be-seder|her şey yolunda|ס־ד־ר|
Selamlaşma ve kalıplar|נעים מאוד|naim meod|memnun oldum|נ־ע־ם|
Selamlaşma ve kalıplar|ברוך הבא|baruh ha-ba|hoş geldin|ב־ר־ך|kadına: ברוכה הבאה
Selamlaşma ve kalıplar|בהצלחה|be-hatslaha|başarılar; bol şans|צ־ל־ח|
Selamlaşma ve kalıplar|מזל טוב|mazal tov|tebrikler!|—|
Selamlaşma ve kalıplar|בתיאבון|be-teavon|afiyet olsun|א־ב־ה|
Selamlaşma ve kalıplar|לחיים|lehayim|şerefe (hayata!)|ח־י־ה|
Selamlaşma ve kalıplar|שבת שלום|şabat şalom|iyi Şabatlar|ש־ב־ת|
Selamlaşma ve kalıplar|אין בעיה|eyn baaya|sorun yok|—|
Selamlaşma ve kalıplar|אין דבר|eyn davar|önemli değil|ד־ב־ר|
Selamlaşma ve kalıplar|יאללה|yalla|hadi! (günlük)|—|Arapçadan
Selamlaşma ve kalıplar|סבבה|sababa|süper, tamam (günlük)|—|
Selamlaşma ve kalıplar|בטח|betah|tabii ki|ב־ט־ח|
Selamlaşma ve kalıplar|כמובן|kamuvan|elbette|ב־י־ן|
Selamlaşma ve kalıplar|אני לא מבין|ani lo mevin|anlamıyorum|ב־י־ן|kadın: אני לא מבינה
Selamlaşma ve kalıplar|רגע|rega|bir saniye; an|ר־ג־ע|e
Zamirler|אני|ani|ben|—|
Zamirler|אתה|ata|sen (erkek)|—|
Zamirler|את|at|sen (kadın)|—|
Zamirler|הוא|hu|o (erkek)|—|
Zamirler|היא|hi|o (kadın)|—|
Zamirler|אנחנו|anahnu|biz|—|
Zamirler|אתם|atem|siz (erkek/karma)|—|
Zamirler|אתן|aten|siz (kadınlar)|—|
Zamirler|הם|hem|onlar (erkek/karma)|—|
Zamirler|הן|hen|onlar (kadınlar)|—|
Zamirler|זה|ze|bu (eril)|—|
Zamirler|זאת|zot|bu (dişil)|—|
Zamirler|אלה|ele|bunlar|—|
Zamirler|שלי|şeli|benim|—|
Zamirler|שלך|şelha|senin (erkeğe)|—|kadına: שלך (şeleh)
Zamirler|שלו|şelo|onun (erkek)|—|
Zamirler|שלה|şela|onun (kadın)|—|
Zamirler|שלנו|şelanu|bizim|—|
Zamirler|שלכם|şelahem|sizin|—|
Zamirler|שלהם|şelahem|onların|—|
Zamirler|אותי|oti|beni|—|את + אני
Zamirler|אותך|otha|seni (erkek)|—|kadın: otah
Zamirler|אותו|oto|onu (erkek)|—|
Zamirler|אותה|ota|onu (kadın)|—|
Zamirler|לי|li|bana|—|ל + אני
Zamirler|לך|leha|sana (erkeğe)|—|kadına: lah
Zamirler|לו|lo|ona (erkeğe)|—|
Zamirler|לה|la|ona (kadına)|—|
Zamirler|לנו|lanu|bize|—|
Zamirler|איתי|iti|benimle|—|
Zamirler|איתך|itha|seninle|—|
Zamirler|עצמי|atsmi|kendim|ע־צ־ם|
Zamirler|משהו|maşehu|bir şey|—|
Zamirler|מישהו|mişehu|birisi|—|
Zamirler|כלום|klum|hiçbir şey|—|
Zamirler|אף אחד|af ehad|hiç kimse|—|
Zamirler|כולם|kulam|herkes|כ־ל־ל|
Zamirler|הכול|ha-kol|her şey|כ־ל־ל|
Soru kelimeleri|מה|ma|ne?|—|
Soru kelimeleri|מי|mi|kim?|—|
Soru kelimeleri|איפה|eyfo|nerede?|—|
Soru kelimeleri|לאן|lean|nereye?|—|
Soru kelimeleri|מאיפה|me-eyfo|nereden?|—|
Soru kelimeleri|מתי|matay|ne zaman?|—|
Soru kelimeleri|למה|lama|neden?|—|
Soru kelimeleri|מדוע|madua|niçin? (resmi)|—|
Soru kelimeleri|איך|eyh|nasıl?|—|
Soru kelimeleri|כמה|kama|kaç? ne kadar?|—|
Soru kelimeleri|איזה|eyze|hangi? (eril)|—|dişil: איזו (eyzo)
Soru kelimeleri|של מי|şel mi|kimin?|—|
Soru kelimeleri|האם|haim|… mi? (soru eki)|—|resmi dilde soru başı
Soru kelimeleri|כמה זה עולה|kama ze ole|bu ne kadar?|ע־ל־ה|
Edat ve bağלaçlar|של|şel|-in, -ın (iyelik)|—|
Edat ve bağlaçlar|עם|im|ile|—|
Edat ve bağlaçlar|בלי|bli|-sız, olmadan|—|
Edat ve bağlaçlar|על|al|üzerinde; hakkında|—|
Edat ve bağlaçlar|אל|el|-e doğru|—|
Edat ve bağlaçlar|מן|min|-den (ön ek: מ-)|—|
Edat ve bağlaçlar|ב-|be-|-de, içinde (ön ek)|—|kelimeye bitişir
Edat ve bağlaçlar|ל-|le-|-e, için (ön ek)|—|kelimeye bitişir
Edat ve bağlaçlar|ו-|ve-|ve (ön ek)|—|kelimeye bitişir
Edat ve bağlaçlar|ש-|şe-|ki, -en (ön ek)|—|kelimeye bitişir
Edat ve bağlaçlar|את|et|(belirli nesne işareti)|—|çevrilmez
Edat ve bağlaçlar|בין|beyn|arasında|ב־י־ן|
Edat ve bağlaçlar|ליד|leyad|yanında|—|
Edat ve bağלaçlar|לפני|lifney|önce; önünde|פ־נ־ה|
Edat ve bağlaçlar|אחרי|aharey|sonra; arkasında|א־ח־ר|
Edat ve bağlaçlar|מתחת|mitahat|altında|—|
Edat ve bağlaçlar|מעל|meal|üstünde|ע־ל־ה|
Edat ve bağlaçlar|בתוך|betoh|içinde|—|
Edat ve bağlaçlar|בשביל|bişvil|için|ש־ב־ל|
Edat ve bağlaçlar|בגלל|biglal|yüzünden, … dolayı|ג־ל־ל|
Edat ve bağlaçlar|עד|ad|-e kadar|—|
Edat ve bağlaçlar|כמו|kmo|gibi|—|
Edat ve bağlaçlar|ו|ve|ve|—|
Edat ve bağlaçlar|אבל|aval|ama|—|
Edat ve bağlaçlar|או|o|veya|—|
Edat ve bağlaçlar|אם|im|eğer|—|
Edat ve bağlaçlar|כי|ki|çünkü|—|
Edat ve bağlaçlar|אז|az|o zaman, öyleyse|—|
Edat ve bağlaçlar|גם|gam|de, da; ayrıca|—|
Edat ve bağlaçlar|כדי|kdey|-mek için|—|
Edat ve bağlaçlar|כאשר|kaaşer|-dığında (resmi)|—|günlük: כש- (keşe-)
Edat ve bağlaçlar|אלא|ela|-ın aksine, bilakis|—|
Edat ve bağlaçlar|למרות|lamrot|rağmen|—|
Zarflar|עכשיו|ahşav|şimdi|—|
Zarflar|היום|ha-yom|bugün|—|
Zarflar|מחר|mahar|yarın|—|
Zarflar|אתמול|etmol|dün|—|
Zarflar|כבר|kvar|zaten; artık|—|
Zarflar|עוד|od|daha; hâlâ|—|
Zarflar|עדיין|adayin|hâlâ|—|
Zarflar|תמיד|tamid|her zaman|—|
Zarflar|אף פעם|af paam|asla, hiç|פ־ע־ם|
Zarflar|לפעמים|lifamim|bazen|פ־ע־ם|
Zarflar|הרבה|harbe|çok, birçok|ר־ב־ה|
Zarflar|קצת|ktsat|biraz|—|
Zarflar|מאוד|meod|çok (derece)|—|
Zarflar|רק|rak|sadece|—|
Zarflar|ממש|mamaş|gerçekten, tam|מ־ש־ש|
Zarflar|באמת|beemet|gerçekten mi / gerçekten|א־מ־ן|
Zarflar|אולי|ulay|belki|—|
Zarflar|פה|po|burada|—|eş: כאן (kan)
Zarflar|שם|şam|orada|—|
Zarflar|הנה|hine|işte|—|
Zarflar|מהר|maher|hızlı, çabuk|מ־ה־ר|
Zarflar|לאט|leat|yavaş|—|
Zarflar|ביחד|beyahad|birlikte|י־ח־ד|
Zarflar|לבד|levad|yalnız, tek başına|ב־ד־ד|
Zarflar|מוקדם|mukdam|erken|ק־ד־ם|
Zarflar|מאוחר|meuhar|geç|א־ח־ר|
Zarflar|ימינה|yamina|sağa|י־מ־ן|
Zarflar|שמאלה|smola|sola|ש־מ־ל|
Zarflar|ישר|yaşar|düz, dosdoğru|י־ש־ר|
Zarflar|למעלה|lemala|yukarı|ע־ל־ה|
Zarflar|למטה|lemata|aşağı|—|
Zarflar|הביתה|habayta|eve (doğru)|—|
Zarflar|כמעט|kimat|neredeyse|—|
Fiiller|להיות|lihyot|olmak|ה־י־ה|geçmiş: היה (haya)
Fiiller|לעשות|laasot|yapmak|ע־ש־ה|şimdiki: עושה (ose)
Fiiller|ללכת|lalehet|gitmek, yürümek|ה־ל־ך|şimdiki: הולך (holeh)
Fiiller|לבוא|lavo|gelmek|ב־ו־א|şimdiki: בא (ba)
Fiiller|לרצות|lirtsot|istemek|ר־צ־ה|şimdiki: רוצה (rotse)
Fiiller|לדעת|ladaat|bilmek|י־ד־ע|şimdiki: יודע (yodea)
Fiiller|להגיד|lehagid|söylemek|נ־ג־ד|geçmiş: אמר (amar)
Fiiller|לדבר|ledaber|konuşmak|ד־ב־ר|şimdiki: מדבר (medaber)
Fiiller|לראות|lirot|görmek|ר־א־ה|şimdiki: רואה (roe)
Fiiller|לשמוע|lişmoa|duymak|ש־מ־ע|şimdiki: שומע (şomea)
Fiiller|להבין|lehavin|anlamak|ב־י־ן|şimdiki: מבין (mevin)
Fiiller|לחשוב|lahşov|düşünmek|ח־ש־ב|şimdiki: חושב (hoşev)
Fiiller|לאהוב|leehov|sevmek|א־ה־ב|şimdiki: אוהב (ohev)
Fiiller|לתת|latet|vermek|נ־ת־ן|emir: תן (ten)
Fiiller|לקחת|lakahat|almak|ל־ק־ח|şimdiki: לוקח (loke'ah)
Fiiller|לקבל|lekabel|almak, kabul etmek|ק־ב־ל|şimdiki: מקבל (mekabel)
Fiiller|לאכול|leehol|yemek yemek|א־כ־ל|şimdiki: אוכל (ohel)
Fiiller|לשתות|liştot|içmek|ש־ת־ה|şimdiki: שותה (şote)
Fiiller|לישון|lişon|uyumak|י־ש־ן|şimdiki: ישן (yaşen)
Fiiller|לקום|lakum|kalkmak|ק־ו־ם|şimdiki: קם (kam)
Fiiller|לשבת|laşevet|oturmak|י־ש־ב|şimdiki: יושב (yoşev)
Fiiller|לעמוד|laamod|ayakta durmak|ע־מ־ד|şimdiki: עומד (omed)
Fiiller|לעבוד|laavod|çalışmak|ע־ב־ד|şimdiki: עובד (oved)
Fiiller|ללמוד|lilmod|öğrenmek; ders çalışmak|ל־מ־ד|şimdiki: לומד (lomed)
Fiiller|ללמד|lelamed|öğretmek|ל־מ־ד|şimdiki: מלמד (melamed)
Fiiller|לקרוא|likro|okumak; çağırmak|ק־ר־א|şimdiki: קורא (kore)
Fiiller|לכתוב|lihtov|yazmak|כ־ת־ב|şimdiki: כותב (kotev)
Fiiller|לשאול|lişol|sormak|ש־א־ל|şimdiki: שואל (şoel)
Fiiller|לענות|laanot|cevap vermek|ע־נ־ה|şimdiki: עונה (one)
Fiiller|לעזור|laazor|yardım etmek|ע־ז־ר|şimdiki: עוזר (ozer)
Fiiller|לחפש|lehapes|aramak (bir şeyi)|ח־פ־ש|şimdiki: מחפש (mehapes)
Fiiller|למצוא|limtso|bulmak|מ־צ־א|şimdiki: מוצא (motse)
Fiiller|לצאת|latset|çıkmak|י־צ־א|şimdiki: יוצא (yotse)
Fiiller|להיכנס|lehikanes|girmek|כ־נ־ס|şimdiki: נכנס (nihnas)
Fiiller|לחזור|lahzor|dönmek|ח־ז־ר|şimdiki: חוזר (hozer)
Fiiller|להישאר|lehişaer|kalmak|ש־א־ר|şimdiki: נשאר (nişar)
Fiiller|להגיע|lehagia|varmak, ulaşmak|נ־ג־ע|şimdiki: מגיע (magia)
Fiiller|לנסוע|linsoa|(araçla) gitmek|נ־ס־ע|şimdiki: נוסע (nosea)
Fiiller|לטוס|latus|uçmak|ט־ו־ס|şimdiki: טס (tas)
Fiiller|לשלם|leşalem|ödemek|ש־ל־ם|şimdiki: משלם (meşalem)
Fiiller|לקנות|liknot|satın almak|ק־נ־ה|şimdiki: קונה (kone)
Fiiller|למכור|limkor|satmak|מ־כ־ר|şimdiki: מוכר (mohar)
Fiiller|לפתוח|liftoah|açmak|פ־ת־ח|şimdiki: פותח (poteah)
Fiiller|לסגור|lisgor|kapatmak|ס־ג־ר|şimdiki: סוגר (soger)
Fiiller|להתחיל|lehathil|başlamak|ת־ח־ל|şimdiki: מתחיל (mathil)
Fiiller|לגמור|ligmor|bitirmek|ג־מ־ר|şimdiki: גומר (gomer)
Fiiller|לחכות|lehakot|beklemek|ח־כ־ה|şimdiki: מחכה (mehake)
Fiiller|לשים|lasim|koymak|ש־י־ם|şimdiki: שם (sam)
Fiiller|להביא|lehavi|getirmek|ב־ו־א|şimdiki: מביא (mevi)
Fiiller|לשכוח|lişkoah|unutmak|ש־כ־ח|şimdiki: שוכח (şoheah)
Fiiller|לזכור|lizkor|hatırlamak|ז־כ־ר|şimdiki: זוכר (zoher)
Fiiller|להרגיש|lehargiş|hissetmek|ר־ג־ש|şimdiki: מרגיש (margiş)
Fiiller|לנסות|lenasot|denemek|נ־ס־ה|şimdiki: מנסה (menase)
Fiiller|להמשיך|lehamşih|devam etmek|מ־ש־ך|şimdiki: ממשיך (mamşih)
Fiiller|לשחק|lesahek|oynamak|ש־ח־ק|şimdiki: משחק (mesahek)
Fiiller|לשיר|laşir|şarkı söylemek|ש־י־ר|şimdiki: שר (şar)
Fiiller|לרקוד|lirkod|dans etmek|ר־ק־ד|şimdiki: רוקד (roked)
Fiiller|לבכות|livkot|ağlamak|ב־כ־ה|şimdiki: בוכה (bohe)
Fiiller|לצחוק|litshok|gülmek|צ־ח־ק|şimdiki: צוחק (tsohek)
Fiiller|להאמין|lehaamin|inanmak|א־מ־ן|şimdiki: מאמין (maamin)
Fiiller|לפגוש|lifgoş|buluşmak, rastlamak|פ־ג־ש|şimdiki: פוגש (pogeş)
Fiiller|להתקשר|lehitkaşer|telefon etmek|ק־ש־ר|şimdiki: מתקשר (mitkaşer)
Fiiller|לשלוח|lişloah|göndermek|ש־ל־ח|şimdiki: שולח (şoleah)
Fiiller|לבשל|levaşel|yemek pişirmek|ב־ש־ל|şimdiki: מבשל (mevaşel)
Fiiller|לנקות|lenakot|temizlemek|נ־ק־ה|şimdiki: מנקה (menake)
Fiiller|לרוץ|larutz|koşmak|ר־ו־ץ|şimdiki: רץ (rats)
Fiiller|לגור|lagur|ikamet etmek, oturmak|ג־ו־ר|şimdiki: גר (gar)
Fiiller|לחיות|lihyot|yaşamak|ח־י־ה|şimdiki: חי (hay)
Fiiller|למות|lamut|ölmek|מ־ו־ת|şimdiki: מת (met)
Fiiller|לתרגם|letargem|tercüme etmek|ת־ר־ג־ם|şimdiki: מתרגם (metargem)
Fiiller|להתפלל|lehitpalel|dua etmek|פ־ל־ל|şimdiki: מתפלל (mitpalel)
Fiiller|לברך|levareh|kutsamak, hayır dua etmek|ב־ר־ך|şimdiki: מברך (mevareh)
Fiiller|לשמור|lişmor|korumak, saklamak|ש־מ־ר|şimdiki: שומר (şomer)
Fiiller|לסדר|lesader|düzenlemek, ayarlamak|ס־ד־ר|şimdiki: מסדר (mesader)
Fiiller|להחליט|lehahlit|karar vermek|ח־ל־ט|şimdiki: מחליט (mahlit)
Fiiller|לנוח|lanuah|dinlenmek|נ־ו־ח|şimdiki: נח (nah)
Fiiller|לרחוץ|lirhots|yıkamak, yıkanmak|ר־ח־ץ|şimdiki: רוחץ (rohets)
Fiiller|להתלבש|lehitlabeş|giyinmek|ל־ב־ש|şimdiki: מתלבש (mitlabeş)
Fiiller|ללבוש|lilboş|giymek|ל־ב־ש|şimdiki: לובש (loveş)
Fiiller|לנהוג|linhog|araba sürmek|נ־ה־ג|şimdiki: נוהג (noheg)
Fiiller|להזמין|lehazmin|davet etmek; sipariş vermek|ז־מ־ן|şimdiki: מזמין (mazmin)
Fiiller|לספר|lesaper|anlatmak|ס־פ־ר|şimdiki: מספר (mesaper)
Fiiller|לספור|lispor|saymak|ס־פ־ר|şimdiki: סופר (sofer)
Fiiller|להראות|leharot|göstermek|ר־א־ה|şimdiki: מראה (mare)
Fiiller|להסביר|lehasbir|açıklamak|ס־ב־ר|şimdiki: מסביר (masbir)
Fiiller|להשתמש|lehiştameş|kullanmak|ש־מ־ש|şimdiki: משתמש (miştameş)
Fiiller|לעבור|laavor|geçmek|ע־ב־ר|şimdiki: עובר (over)
Fiiller|להבטיח|lehavtiah|söz vermek|ב־ט־ח|şimdiki: מבטיח (mavtiah)
Fiiller|לשנות|leşanot|değiştirmek|ש־נ־ה|şimdiki: משנה (meşane)
Fiiller|לבקש|levakeş|rica etmek, istemek|ב־ק־ש|şimdiki: מבקש (mevakeş)
Fiiller|להצליח|lehatsliah|başarmak|צ־ל־ח|şimdiki: מצליח (matsliah)
Fiiller|לפחד|lefahed|korkmak|פ־ח־ד|şimdiki: מפחד (mefahed)
Fiiller|לכעוס|lihos|kızmak|כ־ע־ס|şimdiki: כועס (koes)
Fiiller|להתחבר|lehithaber|bağlanmak, birleşmek|ח־ב־ר|şimdiki: מתחבר (mithaber)
Fiiller|להשתתף|lehiştatef|katılmak|ש־ת־ף|şimdiki: משתתף (miştatef)
Fiiller|יכול|yahol|-ebilmek (yapabilirim)|י־כ־ל|dişil: יכולה (yehola)
Fiiller|צריך|tsarih|gerekmek, lazım|צ־ר־ך|dişil: צריכה (tsriha)
Fiiller|חייב|hayav|zorunda olmak|ח־י־ב|dişil: חייבת (hayevet)
Sıfatlar|טוב|tov|iyi|ט־ו־ב|dişil: טובה (tova)
Sıfatlar|רע|ra|kötü|ר־ע־ע|dişil: רעה (raa)
Sıfatlar|גדול|gadol|büyük|ג־ד־ל|dişil: גדולה (gdola)
Sıfatlar|קטן|katan|küçük|ק־ט־ן|dişil: קטנה (ktana)
Sıfatlar|חדש|hadaş|yeni|ח־ד־ש|dişil: חדשה (hadaşa)
Sıfatlar|ישן|yaşan|eski|י־ש־ן|dişil: ישנה (yeşana)
Sıfatlar|יפה|yafe|güzel|י־פ־ה|dişil: יפה (yafa)
Sıfatlar|חם|ham|sıcak|ח־מ־ם|dişil: חמה (hama)
Sıfatlar|קר|kar|soğuk|ק־ר־ר|dişil: קרה (kara)
Sıfatlar|קל|kal|kolay; hafif|ק־ל־ל|dişil: קלה (kala)
Sıfatlar|קשה|kaşe|zor; sert|ק־ש־ה|dişil: קשה (kaşa)
Sıfatlar|ארוך|aroh|uzun|א־ר־ך|dişil: ארוכה (aruka)
Sıfatlar|קצר|katsar|kısa|ק־צ־ר|dişil: קצרה (ktsara)
Sıfatlar|גבוה|gavoa|yüksek, uzun boylu|ג־ב־ה|dişil: גבוהה (gvoha)
Sıfatlar|נמוך|namuh|alçak, kısa boylu|מ־ו־ך|dişil: נמוכה (nemuha)
Sıfatlar|קרוב|karov|yakın|ק־ר־ב|dişil: קרובה (krova)
Sıfatlar|רחוק|rahok|uzak|ר־ח־ק|dişil: רחוקה (rehoka)
Sıfatlar|חשוב|haşuv|önemli|ח־ש־ב|dişil: חשובה (haşuva)
Sıfatlar|שמח|sameah|mutlu|ש־מ־ח|dişil: שמחה (smeha)
Sıfatlar|עצוב|atsuv|üzgün|ע־צ־ב|dişil: עצובה (atsuva)
Sıfatlar|עייף|ayef|yorgun|ע־י־ף|dişil: עייפה (ayefa)
Sıfatlar|רעב|raev|aç|ר־ע־ב|dişil: רעבה (reeva)
Sıfatlar|צמא|tsame|susamış|צ־מ־א|dişil: צמאה (tsmea)
Sıfatlar|חולה|hole|hasta|ח־ל־ה|dişil: חולה (hola)
Sıfatlar|בריא|bari|sağlıklı|ב־ר־א|dişil: בריאה (bria)
Sıfatlar|יקר|yakar|pahalı; değerli|י־ק־ר|dişil: יקרה (yekara)
Sıfatlar|זול|zol|ucuz|ז־ל־ל|dişil: זולה (zola)
Sıfatlar|פתוח|patuah|açık|פ־ת־ח|dişil: פתוחה (ptuha)
Sıfatlar|סגור|sagur|kapalı|ס־ג־ר|dişil: סגורה (sgura)
Sıfatlar|נקי|naki|temiz|נ־ק־ה|dişil: נקייה (nekiya)
Sıfatlar|מלוכלך|meluhlah|kirli|ל־כ־ל־ך|dişil: מלוכלכת
Sıfatlar|מלא|male|dolu|מ־ל־א|dişil: מלאה (melea)
Sıfatlar|ריק|reyk|boş|ר־י־ק|dişil: ריקה (reyka)
Sıfatlar|טעים|taim|lezzetli|ט־ע־ם|dişil: טעימה (teima)
Sıfatlar|נחמד|nehmad|hoş, sevimli|ח־מ־ד|dişil: נחמדה (nehmada)
Sıfatlar|מעניין|meanyen|ilginç|ע־נ־י־ן|dişil: מעניינת
Sıfatlar|מוכן|muhan|hazır|כ־ו־ן|dişil: מוכנה (muhana)
Sıfatlar|נכון|nahon|doğru|כ־ו־ן|dişil: נכונה (nehona)
Sıfatlar|אחר|aher|başka|א־ח־ר|dişil: אחרת (aheret)
Sıfatlar|ראשון|rişon|birinci, ilk|ר־א־ש|dişil: ראשונה (rişona)
Sıfatlar|אחרון|aharon|son|א־ח־ר|dişil: אחרונה (aharona)
Sıfatlar|חזק|hazak|güçlü|ח־ז־ק|dişil: חזקה (hazaka)
Sıfatlar|חלש|halaş|zayıf|ח־ל־ש|dişil: חלשה (halaşa)
Sıfatlar|עשיר|aşir|zengin|ע־ש־ר|dişil: עשירה (aşira)
Sıfatlar|עני|ani|fakir|ע־נ־ה|dişil: ענייה (aniya)
Sıfatlar|צעיר|tsair|genç|צ־ע־ר|dişil: צעירה (tseira)
Sıfatlar|זקן|zaken|yaşlı|ז־ק־ן|dişil: זקנה (zkena)
Sıfatlar|מהיר|mahir|hızlı|מ־ה־ר|dişil: מהירה (mehira)
Sıfatlar|שקט|şaket|sessiz, sakin|ש־ק־ט|dişil: שקטה (şketa)
Sıfatlar|בטוח|batuah|emin; güvenli|ב־ט־ח|dişil: בטוחה (betuha)
Sıfatlar|מפורסם|mefursam|ünlü|פ־ר־ס־ם|dişil: מפורסמת
Aile ve insanlar|אדם|adam|insan|א־ד־ם|e
Aile ve insanlar|בן אדם|ben adam|insan, kişi|א־ד־ם|e
Aile ve insanlar|איש|iş|adam|—|e · çoğul: אנשים (anaşim)
Aile ve insanlar|אישה|işa|kadın; eş|—|d · çoğul: נשים (naşim)
Aile ve insanlar|אנשים|anaşim|insanlar|—|çoğul
Aile ve insanlar|ילד|yeled|çocuk (erkek)|י־ל־ד|e · çoğul: ילדים
Aile ve insanlar|ילדה|yalda|kız çocuk|י־ל־ד|d
Aile ve insanlar|תינוק|tinok|bebek|—|e
Aile ve insanlar|משפחה|mişpaha|aile|ש־פ־ח|d
Aile ve insanlar|אבא|aba|baba|—|e · resmi: אב (av)
Aile ve insanlar|אמא|ima|anne|—|d · resmi: אם (em)
Aile ve insanlar|הורים|horim|anne-baba|ה־ר־ה|çoğul
Aile ve insanlar|אח|ah|erkek kardeş|—|e
Aile ve insanlar|אחות|ahot|kız kardeş; hemşire|—|d
Aile ve insanlar|בן|ben|oğul|ב־נ־ה|e
Aile ve insanlar|בת|bat|kız (evlat)|ב־נ־ה|d
Aile ve insanlar|סבא|saba|dede|—|e
Aile ve insanlar|סבתא|savta|nine|—|d
Aile ve insanlar|בעל|baal|koca|ב־ע־ל|e
Aile ve insanlar|דוד|dod|amca, dayı|—|e
Aile ve insanlar|חבר|haver|arkadaş, dost|ח־ב־ר|e · dişil: חברה
Aile ve insanlar|שכן|şahen|komşu|ש־כ־ן|e
Aile ve insanlar|אורח|oreah|misafir|א־ר־ח|e
Aile ve insanlar|מורה|more|öğretmen|י־ר־ה|e · dişil: מורה (mora)
Aile ve insanlar|רופא|rofe|doktor|ר־פ־א|e · dişil: רופאה
Aile ve insanlar|תלמיד|talmid|öğrenci|ל־מ־ד|e · dişil: תלמידה
Aile ve insanlar|רב|rav|haham, öğretmen|ר־ב־ב|e
Beden|גוף|guf|vücut|—|e
Beden|ראש|roş|baş|ר־א־ש|e
Beden|פנים|panim|yüz|פ־נ־ה|e · hep çoğul
Beden|עין|ayin|göz|—|d · çoğul: עיניים
Beden|אוזן|ozen|kulak|א־ז־ן|d
Beden|אף|af|burun|—|e
Beden|פה|pe|ağız|—|e
Beden|שן|şen|diş|ש־נ־ן|d · çoğul: שיניים
Beden|לשון|laşon|dil (organ); dil|—|d
Beden|שיער|sear|saç|—|e
Beden|לחי|lehi|yanak|—|d
Beden|צוואר|tsavar|boyun|—|e
Beden|כתף|katef|omuz|—|d
Beden|יד|yad|el, kol|—|d · çoğul: ידיים
Beden|אצבע|etsba|parmak|—|d
Beden|מרפק|marpek|dirsek|ר־פ־ק|e
Beden|רגל|regel|ayak, bacak|ר־ג־ל|d · çoğul: רגליים
Beden|ברך|berek|diz|ב־ר־ך|d
Beden|בטן|beten|karın, göbek|ב־ט־ן|d
Beden|גב|gav|sırt|—|e
Beden|לב|lev|kalp|ל־ב־ב|e
Beden|דם|dam|kan|—|e
Beden|עור|or|deri|—|e
Ev ve eşyalar|בית|bayit|ev|—|e · çoğul: בתים (batim)
Ev ve eşyalar|דירה|dira|daire, ev|ד־ו־ר|d
Ev ve eşyalar|חדר|heder|oda|ח־ד־ר|e
Ev ve eşyalar|חדר שינה|heder şena|yatak odası|י־ש־ן|e
Ev ve eşyalar|מטבח|mitbah|mutfak|ט־ב־ח|e
Ev ve eşyalar|שירותים|şerutim|tuvalet|ש־ר־ת|e · çoğul
Ev ve eşyalar|מקלחת|miklahat|duş; banyo|ק־ל־ח|d
Ev ve eşyalar|דלת|delet|kapı|ד־ל־ת|d
Ev ve eşyalar|חלון|halon|pencere|ח־ל־ן|e
Ev ve eşyalar|קיר|kir|duvar|—|e
Ev ve eşyalar|רצפה|ritspa|zemin, yer|ר־צ־ף|d
Ev ve eşyalar|גג|gag|çatı|—|e
Ev ve eşyalar|ארובה|aruba|baca|—|d
Ev ve eşyalar|שולחן|şulhan|masa|ש־ל־ח|e
Ev ve eşyalar|כיסא|kise|sandalye|—|e
Ev ve eşyalar|מיטה|mita|yatak|נ־ט־ה|d
Ev ve eşyalar|ספה|sapa|kanepe|—|d
Ev ve eşyalar|ארון|aron|dolap|—|e
Ev ve eşyalar|מקרר|mekarer|buzdolabı|ק־ר־ר|e
Ev ve eşyalar|מפתח|mafteah|anahtar|פ־ת־ח|e
Ev ve eşyalar|מנורה|menora|lamba|נ־ו־ר|d
Ev ve eşyalar|כוס|kos|bardak|—|d
Ev ve eşyalar|צלחת|tsalahat|tabak|—|d
Ev ve eşyalar|כף|kaf|kaşık|—|d
Ev ve eşyalar|מזלג|mazleg|çatal|—|e
Ev ve eşyalar|סכין|sakin|bıçak|—|d
Ev ve eşyalar|מגבת|magevet|havlu|נ־ג־ב|d
Ev ve eşyalar|סבון|sabon|sabun|—|e
Ev ve eşyalar|תיק|tik|çanta|—|e
Ev ve eşyalar|ספר|sefer|kitap|ס־פ־ר|e
Ev ve eşyalar|עט|et|kalem (tükenmez)|—|e
Ev ve eşyalar|נייר|neyar|kâğıt|—|e
Ev ve eşyalar|שעון|şaon|saat (alet)|ש־ע־ן|e
Yiyecek ve içecek|אוכל|ohel|yemek|א־כ־ל|e
Yiyecek ve içecek|מים|mayim|su|—|e · hep çoğul
Yiyecek ve içecek|לחם|lehem|ekmek|ל־ח־ם|e
Yiyecek ve içecek|פיתה|pita|pide ekmeği|—|d
Yiyecek ve içecek|בשר|basar|et|ב־ש־ר|e
Yiyecek ve içecek|עוף|of|tavuk|ע־ו־ף|e
Yiyecek ve içecek|דג|dag|balık|ד־ג־ג|e
Yiyecek ve içecek|ביצה|beytsa|yumurta|—|d
Yiyecek ve içecek|חלב|halav|süt|ח־ל־ב|e
Yiyecek ve içecek|גבינה|gvina|peynir|ג־ב־ן|d
Yiyecek ve içecek|אורז|orez|pirinç|—|e
Yiyecek ve içecek|סלט|salat|salata|—|e
Yiyecek ve içecek|פרי|pri|meyve|פ־ר־ה|e · çoğul: פירות
Yiyecek ve içecek|תפוח|tapuah|elma|נ־פ־ח|e
Yiyecek ve içecek|בננה|banana|muz|—|d
Yiyecek ve içecek|תפוז|tapuz|portakal|—|e
Yiyecek ve içecek|ענבים|anavim|üzüm|—|çoğul
Yiyecek ve içecek|ירק|yarak|sebze|י־ר־ק|e · çoğul: ירקות
Yiyecek ve içecek|עגבנייה|agvaniya|domates|—|d
Yiyecek ve içecek|מלפפון|melafefon|salatalık|—|e
Yiyecek ve içecek|תפוח אדמה|tapuah adama|patates|א־ד־ם|e
Yiyecek ve içecek|בצל|batsal|soğan|—|e
Yiyecek ve içecek|חומוס|humus|humus|—|e
Yiyecek ve içecek|פלאפל|falafel|falafel|—|e
Yiyecek ve içecek|מרק|marak|çorba|—|e
Yiyecek ve içecek|עוגה|uga|pasta, kek|—|d
Yiyecek ve içecek|קפה|kafe|kahve|—|e
Yiyecek ve içecek|תה|te|çay|—|e
Yiyecek ve içecek|מיץ|mits|meyve suyu|—|e
Yiyecek ve içecek|יין|yayin|şarap|—|e
Yiyecek ve içecek|סוכר|sukar|şeker|—|e
Yiyecek ve içecek|מלח|melah|tuz|מ־ל־ח|e
Yiyecek ve içecek|ארוחת בוקר|aruhat boker|kahvaltı|א־ר־ח|d
Yiyecek ve içecek|ארוחת ערב|aruhat erev|akşam yemeği|א־ר־ח|d
Yiyecek ve içecek|מסעדה|misada|restoran|ס־ע־ד|d
Yiyecek ve içecek|תפריט|tafrit|menü|פ־ר־ט|e
Yiyecek ve içecek|חשבון|heşbon|hesap (fatura)|ח־ש־ב|e
Giysiler|בגד|beged|giysi|ב־ג־ד|e · çoğul: בגדים
Giysiler|חולצה|hultsa|gömlek, tişört|—|d
Giysiler|מכנסיים|mihnasayim|pantolon|כ־נ־ס|çoğul
Giysiler|שמלה|simla|elbise (kadın)|—|d
Giysiler|חצאית|hatsait|etek|—|d
Giysiler|מעיל|meil|mont, palto|—|e
Giysiler|נעליים|naalayim|ayakkabı(lar)|נ־ע־ל|çoğul · tekil: נעל
Giysiler|גרביים|garbayim|çoraplar|—|çoğul · tekil: גרב
Giysiler|כובע|kova|şapka|—|e
Giysiler|כיפה|kipa|kipa (takke)|—|d
Giysiler|משקפיים|mişkafayim|gözlük|—|çoğul
Şehir ve yolculuk|עיר|ir|şehir|ע־י־ר|d · çoğul: ערים
Şehir ve yolculuk|רחוב|rehov|sokak|ר־ח־ב|e
Şehir ve yolculuk|דרך|derek|yol|ד־ר־ך|d/e
Şehir ve yolculuk|כביש|kviş|cadde, karayolu|כ־ב־ש|e
Şehir ve yolculuk|מקום|makom|yer|ק־ו־ם|e
Şehir ve yolculuk|ארץ|erets|ülke; toprak|—|d · הארץ = İsrail
Şehir ve yolculuk|מכונית|mehonit|araba|כ־ו־ן|d · günlük: אוטו
Şehir ve yolculuk|אוטובוס|otobus|otobüs|—|e
Şehir ve yolculuk|רכבת|rakevet|tren|ר־כ־ב|d
Şehir ve yolculuk|מונית|monit|taksi|—|d
Şehir ve yolculuk|מטוס|matos|uçak|ט־ו־ס|e
Şehir ve yolculuk|אופניים|ofanayim|bisiklet|—|çoğul
Şehir ve yolculuk|תחנה|tahana|durak, istasyon|ח־נ־ה|d
Şehir ve yolculuk|שדה תעופה|sde teufa|havalimanı|ע־ו־ף|e
Şehir ve yolculuk|טיסה|tisa|uçuş|ט־ו־ס|d
Şehir ve yolculuk|כרטיס|kartis|bilet; kart|—|e
Şehir ve yolculuk|דרכון|darkon|pasaport|ד־ר־ך|e
Şehir ve yolculuk|מזוודה|mizvada|bavul|—|d
Şehir ve yolculuk|מלון|malon|otel|ל־ו־ן|e
Şehir ve yolculuk|בית חולים|beyt holim|hastane|ח־ל־ה|e
Şehir ve yolculuk|בית מרקחת|beyt merkahat|eczane|ר־ק־ח|e
Şehir ve yolculuk|חנות|hanut|dükkân|ח־נ־ה|d
Şehir ve yolculuk|סופר|super|süpermarket|—|e
Şehir ve yolculuk|שוק|şuk|pazar, çarşı|—|e
Şehir ve yolculuk|בנק|bank|banka|—|e
Şehir ve yolculuk|בית כנסת|beyt kneset|sinagog|כ־נ־ס|e
Şehir ve yolculuk|גן|gan|bahçe; park|ג־נ־ן|e
Şehir ve yolculuk|חוף|hof|sahil, plaj|—|e
Şehir ve yolculuk|גשר|geşer|köprü|—|e
Şehir ve yolculuk|כתובת|ktovet|adres|כ־ת־ב|d
Şehir ve yolculuk|מפה|mapa|harita|—|d
Şehir ve yolculuk|משטרה|miştara|polis|ש־ט־ר|d
Doğa ve hava|עולם|olam|dünya; sonsuzluk|ע־ל־ם|e
Doğa ve hava|ים|yam|deniz|—|e
Doğa ve hava|הר|har|dağ|—|e
Doğa ve hava|מדבר|midbar|çöl|ד־ב־ר|e
Doğa ve hava|נהר|nahar|nehir|—|e
Doğa ve hava|עץ|ets|ağaç; tahta|ע־צ־ץ|e
Doğa ve hava|פרח|perah|çiçek|פ־ר־ח|e
Doğa ve hava|שמש|şemeş|güneş|—|d
Doğa ve hava|ירח|yareah|ay (gökteki)|—|e
Doğa ve hava|כוכב|kohav|yıldız|—|e
Doğa ve hava|שמיים|şamayim|gökyüzü|—|çoğul
Doğa ve hava|אור|or|ışık|א־ו־ר|e
Doğa ve hava|חושך|hoşeh|karanlık|ח־ש־ך|e
Doğa ve hava|גשם|geşem|yağmur|ג־ש־ם|e
Doğa ve hava|שלג|şeleg|kar|—|e
Doğa ve hava|רוח|ruah|rüzgâr; ruh|ר־ו־ח|d
Doğa ve hava|ענן|anan|bulut|ע־נ־ן|e
Doğa ve hava|אש|eş|ateş|—|d
Doğa ve hava|אוויר|avir|hava|—|e
Doğa ve hava|מזג אוויר|mezeg avir|hava durumu|—|e
Doğa ve hava|חום|hom|sıcaklık; ateş (hastalık)|ח־מ־ם|e
Hayvanlar|כלב|kelev|köpek|—|e
Hayvanlar|חתול|hatul|kedi|—|e
Hayvanlar|עכבר|ahbar|fare|—|e
Hayvanlar|ציפור|tsipor|kuş|—|d
Hayvanlar|סוס|sus|at|—|e
Hayvanlar|פרה|para|inek|—|d
Hayvanlar|כבש|keves|koyun, kuzu|—|e
Hayvanlar|גמל|gamal|deve|—|e
Hayvanlar|אריה|arye|aslan|—|e
Hayvanlar|נחש|nahaş|yılan|—|e
Hayvanlar|דבורה|dvora|arı|—|d
Hayvanlar|פרפר|parpar|kelebek|—|e
Zaman ve takvim|זמן|zman|zaman|ז־מ־ן|e
Zaman ve takvim|שעה|şaa|saat (süre)|—|d
Zaman ve takvim|דקה|daka|dakika|ד־ק־ק|d
Zaman ve takvim|רגע|rega|an|ר־ג־ע|e
Zaman ve takvim|יום|yom|gün|—|e · çoğul: ימים
Zaman ve takvim|לילה|layla|gece|—|e
Zaman ve takvim|בוקר|boker|sabah|ב־ק־ר|e
Zaman ve takvim|צהריים|tsohorayim|öğle|צ־ה־ר|çoğul
Zaman ve takvim|ערב|erev|akşam|ע־ר־ב|e
Zaman ve takvim|שבוע|şavua|hafta|ש־ב־ע|e
Zaman ve takvim|חודש|hodeş|ay (takvim)|ח־ד־ש|e
Zaman ve takvim|שנה|şana|yıl|ש־נ־ה|d · çoğul: שנים
Zaman ve takvim|יום ראשון|yom rişon|pazar günü|ר־א־ש|e
Zaman ve takvim|יום שני|yom şeni|pazartesi|ש־נ־ה|e
Zaman ve takvim|יום שלישי|yom şlişi|salı|—|e
Zaman ve takvim|יום רביעי|yom revii|çarşamba|ר־ב־ע|e
Zaman ve takvim|יום חמישי|yom hamişi|perşembe|—|e
Zaman ve takvim|יום שישי|yom şişi|cuma|—|e
Zaman ve takvim|שבת|şabat|Şabat, cumartesi|ש־ב־ת|d
Zaman ve takvim|חג|hag|bayram|ח־ג־ג|e
Zaman ve takvim|סוף שבוע|sof şavua|hafta sonu|—|e
Zaman ve takvim|קיץ|kayits|yaz|—|e
Zaman ve takvim|חורף|horef|kış|—|e
Sayılar|אפס|efes|sıfır|—|
Sayılar|אחד|ehad|bir|א־ח־ד|dişil: אחת (ahat)
Sayılar|שניים|şnayim|iki|ש־נ־ה|dişil: שתיים (ştayim)
Sayılar|שלוש|şaloş|üç|—|eril: שלושה (şloşa)
Sayılar|ארבע|arba|dört|ר־ב־ע|eril: ארבעה
Sayılar|חמש|hameş|beş|—|eril: חמישה
Sayılar|שש|şeş|altı|—|eril: שישה
Sayılar|שבע|şeva|yedi|—|eril: שבעה
Sayılar|שמונה|şmone|sekiz|—|
Sayılar|תשע|teşa|dokuz|—|eril: תשעה
Sayılar|עשר|eser|on|—|eril: עשרה
Sayılar|עשרים|esrim|yirmi|—|
Sayılar|מאה|mea|yüz|—|
Sayılar|אלף|elef|bin|—|
Sayılar|מיליון|milyon|milyon|—|
Sayılar|חצי|hetsi|yarım|ח־צ־ה|
Renkler|צבע|tseva|renk|צ־ב־ע|e
Renkler|לבן|lavan|beyaz|ל־ב־ן|dişil: לבנה
Renkler|שחור|şahor|siyah|ש־ח־ר|dişil: שחורה
Renkler|אדום|adom|kırmızı|א־ד־ם|dişil: אדומה
Renkler|כחול|kahol|mavi|—|dişil: כחולה
Renkler|ירוק|yarok|yeşil|י־ר־ק|dişil: ירוקה
Renkler|צהוב|tsahov|sarı|צ־ה־ב|dişil: צהובה
Renkler|כתום|katom|turuncu|—|dişil: כתומה
Renkler|סגול|sagol|mor|—|dişil: סגולה
Renkler|ורוד|varod|pembe|—|dişil: ורודה
Renkler|חום|hum|kahverengi|—|dişil: חומה
Renkler|אפור|afor|gri|—|dişil: אפורה
İş, okul, teknoloji|עבודה|avoda|iş|ע־ב־ד|d
İş, okul, teknoloji|משרד|misrad|ofis, bakanlık|ש־ר־ד|e
İş, okul, teknoloji|כסף|kesef|para; gümüş|—|e
İş, okul, teknoloji|מחיר|mehir|fiyat|—|e
İş, okul, teknoloji|בית ספר|beyt sefer|okul|ס־פ־ר|e
İş, okul, teknoloji|שיעור|şiur|ders|ש־ע־ר|e
İş, okul, teknoloji|שאלה|şeela|soru|ש־א־ל|d
İş, okul, teknoloji|תשובה|tşuva|cevap; tövbe|ש־ו־ב|d
İş, okul, teknoloji|מילה|mila|kelime|מ־ל־ל|d
İş, okul, teknoloji|משפט|mişpat|cümle; mahkeme|ש־פ־ט|e
İş, okul, teknoloji|שפה|safa|dil (lisan)|—|d
İş, okul, teknoloji|עברית|ivrit|İbranice|ע־ב־ר|d
İş, okul, teknoloji|אנגלית|anglit|İngilizce|—|d
İş, okul, teknoloji|טורקית|turkit|Türkçe|—|d
İş, okul, teknoloji|טלפון|telefon|telefon|—|e
İş, okul, teknoloji|מחשב|mahşev|bilgisayar|ח־ש־ב|e
İş, okul, teknoloji|מסך|masah|ekran|ס־כ־ך|e
İş, okul, teknoloji|מיקרופון|mikrofon|mikrofon|—|e
İş, okul, teknoloji|אינטרנט|internet|internet|—|e
İş, okul, teknoloji|הודעה|hodaa|mesaj, bildirim|י־ד־ע|d
İş, okul, teknoloji|תמונה|tmuna|resim, fotoğraf|—|d
İş, okul, teknoloji|סרט|seret|film|—|e
İş, okul, teknoloji|שיר|şir|şarkı; şiir|ש־י־ר|e
İş, okul, teknoloji|מוזיקה|muzika|müzik|—|d
İş, okul, teknoloji|קול|kol|ses|—|e
Duygu ve soyut|אהבה|ahava|sevgi, aşk|א־ה־ב|d
Duygu ve soyut|שמחה|simha|sevinç|ש־מ־ח|d
Duygu ve soyut|פחד|pahad|korku|פ־ח־ד|e
Duygu ve soyut|תקווה|tikva|umut|ק־ו־ה|d
Duygu ve soyut|אמת|emet|gerçek, hakikat|א־מ־ן|d
Duygu ve soyut|שקר|şeker|yalan|ש־ק־ר|e
Duygu ve soyut|חיים|hayim|hayat|ח־י־ה|e · hep çoğul
Duygu ve soyut|מוות|mavet|ölüm|מ־ו־ת|e
Duygu ve soyut|שלום|şalom|barış|ש־ל־ם|e
Duygu ve soyut|דבר|davar|şey; söz|ד־ב־ר|e · çoğul: דברים
Duygu ve soyut|בעיה|baaya|sorun|—|d
Duygu ve soyut|רעיון|rayon|fikir|ר־ע־ה|e
Duygu ve soyut|מזל|mazal|şans|—|e
Duygu ve soyut|כוח|koah|güç|—|e
Duygu ve soyut|סבלנות|savlanut|sabır|ס־ב־ל|d
Duygu ve soyut|עזרה|ezra|yardım|ע־ז־ר|d
Duygu ve soyut|חופש|hofeş|tatil; özgürlük|ח־פ־ש|e
Duygu ve soyut|בריאות|briut|sağlık|ב־ר־א|d
Duygu ve soyut|סיבה|siba|sebep|ס־ב־ב|d
Duygu ve soyut|חלום|halom|rüya; hayal|ח־ל־ם|e
Kongre ve ruhsal|כנס|kenes|kongre|כ־נ־ס|e
Kongre ve ruhsal|קבוצה|kvutsa|grup|ק־ב־ץ|d
Kongre ve ruhsal|חברים|haverim|dostlar|ח־ב־ר|çoğul
Kongre ve ruhsal|קשר|keşer|bağ, ilişki|ק־ש־ר|e
Kongre ve ruhsal|לב|lev|kalp|ל־ב־ב|e
Kongre ve ruhsal|נשמה|neşama|ruh, can|נ־ש־ם|d
Kongre ve ruhsal|בורא|bore|Yaradan|ב־ר־א|e
Kongre ve ruhsal|אור|or|ışık|א־ו־ר|e
Kongre ve ruhsal|כוונה|kavana|niyet|כ־ו־ן|d
Kongre ve ruhsal|תפילה|tfila|dua|פ־ל־ל|d
Kongre ve ruhsal|ברכה|braha|bereket; hayır dua|ב־ר־ך|d
Kongre ve ruhsal|חכמה|hohma|bilgelik|ח־כ־ם|d
Kongre ve ruhsal|קבלה|kabala|Kabala; kabul; makbuz|ק־ב־ל|d
Kongre ve ruhsal|ערבות|arvut|karşılıklı sorumluluk|ע־ר־ב|d
Kongre ve ruhsal|אחדות|ahdut|birlik|א־ח־ד|d
Kongre ve ruhsal|נתינה|netina|vermek, verme (cömertlik)|נ־ת־ן|d
Kongre ve ruhsal|רצון|ratson|istek, arzu|ר־צ־ה|e
Kongre ve ruhsal|תיקון|tikun|düzeltme, ıslah|ת־ק־ן|e
Kongre ve ruhsal|עולם|olam|dünya; âlem|ע־ל־ם|e
"""
WORDS = []
_seen = set()
for line in RAW.strip().splitlines():
    p = line.split("|")
    if len(p) < 5:
        continue
    cat = p[0].replace("bağלaçlar", "bağlaçlar")
    key = (cat, p[1])
    if key in _seen:
        continue
    _seen.add(key)
    WORDS.append({"cat": cat, "he": p[1], "rm": p[2], "tr": p[3],
                  "root": "" if p[4] == "—" else p[4], "note": p[5] if len(p) > 5 else ""})
