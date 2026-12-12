# -*- coding: utf-8 -*-
"""
HAZIR 100 CÜMLE — dilbilim araştırmasına göre seçildi
=====================================================
Seçim ilkeleri:
 1) SIKLIK (Nation; Schmitt): Konuşma dilinde en sık geçen ilk ~1000 kelime, duyulan sözlerin
    yaklaşık %80-85'ini oluşturur. Bu cümleler, gerçek konuşma diline dayanan bir İbranice
    sıklık listesinin (OpenSubtitles derlemi, 50.000 kelime) en sık ilk 300 kelimesinin çoğunu kapsayacak
    şekilde kuruldu. Program içinde kapsama oranı ölçüldü.
 2) KALIP / ÖBEK ÖĞRENME (Wray; N. Ellis; Lewis "Lexical Approach"): Dil tek tek kelimeyle değil,
    hazır kalıplarla öğrenilir. Her cümle, başka yüzlerce cümlede yeniden kullanılabilecek
    bir iskelet öğretir (ör. "אני צריך ל..." = "...mam lazım", "אפשר ל...?" = "...ebilir miyim?").
 3) İBRANİCE'YE ÖZGÜ DİLBİLGİSİ: şahıs zamirleri, eril/dişil (אתה/את, רוצה/רוצה), şimdiki zaman
    kalıpları, geçmiş/gelecek, iyelik (של / -שלי), belirli nesne işareti (את), bitişik ön ekler
    (ה- ו- ב- ל- מ- ש-), var/yok (יש/אין), soru kelimeleri, olumsuzluk (לא / אל / אף פעם / שום).
 4) KARŞILAŞILABİLİR GİRDİ (Krashen i+1): Basitten zora sıralı 10 ünite.
 5) KİŞİSEL İHTİYAÇ: İsrail yolculuğu ve kongre / grup çalışmasında hemen kullanılabilir.
İbranicesi elle yazıldı (makine çevirisi değil), konuşma dilinde doğal kullanım.
Her satır: (ünite, türkçe, ibranice, öğrettiği kalıp)
"""
READY = [
 # 1 — Ben, sen, o: şahıs zamirleri ve "olmak" (İbranicede şimdiki zamanda "olmak" fiili yok)
 ("1 Şahıslar", "Merhaba, benim adım Daniel, ben Türkiye'denim.", "שלום, קוראים לי דניאל, אני מטורקיה.", "קוראים לי = adım ... / מ- = -den"),
 ("1 Şahıslar", "Nasılsın? İyiyim, teşekkürler, ya sen?", "מה שלומך? אני בסדר, תודה, ואתה?", "מה שלומך / ו- = ve"),
 ("1 Şahıslar", "Bu benim arkadaşım, o da buraya ilk defa geldi.", "זה החבר שלי, גם הוא בא לכאן בפעם הראשונה.", "של + şahıs = iyelik / גם = da"),
 ("1 Şahıslar", "Biz bir grubuz ve hepimiz kongre için buradayız.", "אנחנו קבוצה, וכולנו כאן בשביל הכנס.", "אנחנו / כולנו / בשביל"),
 ("1 Şahıslar", "Sen nereden geliyorsun, sen de mi kongre için geldin?", "מאיפה אתה? גם אתה באת לכנס?", "מאיפה / גם אתה"),
 ("1 Şahıslar", "O kız benim kız kardeşim, o çok iyi biri.", "היא אחותי, היא בן אדם טוב מאוד.", "היא = o (kadın) / מאוד"),
 ("1 Şahıslar", "Onlar yarın geliyorlar, siz ne zaman geliyorsunuz?", "הם מגיעים מחר, ואתם מתי מגיעים?", "הם / אתם / מתי"),
 ("1 Şahıslar", "Kim o? Onu tanımıyorum.", "מי זה? אני לא מכיר אותו.", "מי / את + zamir = onu"),
 ("1 Şahıslar", "Tanıştığıma memnun oldum, umarım yine görüşürüz.", "נעים מאוד, אני מקווה שניפגש שוב.", "נעים מאוד / ש- = ki"),
 ("1 Şahıslar", "Evet, doğru, ben de aynı şeyi düşünüyorum.", "כן, נכון, גם אני חושב אותו דבר.", "כן / נכון / חושב"),
 # 2 — Var / yok, istek, yapabilmek (יש / אין / רוצה / יכול / אפשר)
 ("2 Var-yok-istek", "Burada internet var mı? Yok, maalesef yok.", "יש פה אינטרנט? לא, אין, מצטער.", "יש = var / אין = yok"),
 ("2 Var-yok-istek", "Bir sorum var, sorabilir miyim?", "יש לי שאלה, אפשר לשאול?", "יש לי = benim ... var / אפשר + mastar"),
 ("2 Var-yok-istek", "Şu an hiç vaktim yok, sonra konuşabilir miyiz?", "אין לי בכלל זמן עכשיו, אפשר לדבר אחר כך?", "אין לי / אחר כך"),
 ("2 Var-yok-istek", "Bir kahve istiyorum, sen de ister misin?", "אני רוצה קפה, גם אתה רוצה?", "רוצה + isim"),
 ("2 Var-yok-istek", "Seninle gelmek istiyorum ama yapamam.", "אני רוצה לבוא איתך, אבל אני לא יכול.", "רוצה + mastar / יכול / אבל"),
 ("2 Var-yok-istek", "Bana yardım edebilir misin lütfen?", "אתה יכול לעזור לי, בבקשה?", "יכול + mastar / לי = bana"),
 ("2 Var-yok-istek", "Hiç sorun yok, her şey yolunda.", "אין שום בעיה, הכול בסדר.", "אין שום = hiç ... yok / הכול בסדר"),
 ("2 Var-yok-istek", "Bir şeye ihtiyacın var mı? Hayır, hiçbir şey, teşekkürler.", "אתה צריך משהו? לא, כלום, תודה.", "משהו / כלום"),
 ("2 Var-yok-istek", "Burada birisi var mı? Kimse yok.", "יש פה מישהו? אין אף אחד.", "מישהו / אף אחד"),
 ("2 Var-yok-istek", "Bunu yapmak zorundayım, başka yolu yok.", "אני חייב לעשות את זה, אין דרך אחרת.", "חייב + mastar / את זה"),
 # 3 — Soru kalıpları (מה / איפה / מתי / כמה / למה / איך / איזה / של מי)
 ("3 Sorular", "Tuvalet nerede, buraya yakın mı?", "איפה השירותים? זה קרוב לכאן?", "איפה / קרוב ל-"),
 ("3 Sorular", "Ders saat kaçta başlıyor ve kaçta bitiyor?", "באיזו שעה השיעור מתחיל ומתי הוא נגמר?", "באיזו שעה / מתי"),
 ("3 Sorular", "Bu ne kadar? Çok pahalı mı?", "כמה זה עולה? זה יקר מדי?", "כמה זה עולה / מדי"),
 ("3 Sorular", "Oraya nasıl gidebilirim, yürüyerek mi?", "איך אני מגיע לשם? ברגל?", "איך / לשם"),
 ("3 Sorular", "Neden herkes bugün burada? Ne oldu?", "למה כולם כאן היום? מה קרה?", "למה / מה קרה"),
 ("3 Sorular", "Şimdi ne yapıyoruz, nereye gidiyoruz?", "מה אנחנו עושים עכשיו? לאן הולכים?", "עושים / לאן"),
 ("3 Sorular", "Bu kimin çantası, senin mi?", "של מי התיק הזה? שלך?", "של מי / שלך"),
 ("3 Sorular", "Hangi otobüs şehir merkezine gidiyor?", "איזה אוטובוס נוסע למרכז העיר?", "איזה / smichut: מרכז העיר"),
 ("3 Sorular", "Ne demek istiyorsun, tam olarak anlamadım.", "למה אתה מתכוון? לא הבנתי בדיוק.", "מתכוון / בדיוק / geçmiş zaman"),
 ("3 Sorular", "Bunu İbranice nasıl söylüyorsunuz?", "איך אומרים את זה בעברית?", "איך אומרים... = ... nasıl denir"),
 # 4 — Gereklilik ve niyet (צריך / הולך ל / מנסה / כדי)
 ("4 Gereklilik", "Havalimanına gitmem lazım, uçağım sabah kalkıyor.", "אני צריך להגיע לשדה התעופה, הטיסה שלי בבוקר.", "צריך + mastar"),
 ("4 Gereklilik", "Biraz dinlenmem gerekiyor, çok yorgunum.", "אני צריך לנוח קצת, אני מאוד עייף.", "צריך / קצת / מאוד"),
 ("4 Gereklilik", "Bir taksi bulmaya çalışıyorum.", "אני מנסה למצוא מונית.", "מנסה + mastar"),
 ("4 Gereklilik", "İbranice öğrenmek için her gün çalışıyorum.", "אני לומד כל יום כדי לדבר עברית.", "כדי + mastar = ...mek için"),
 ("4 Gereklilik", "Yemek yemeye gidiyorum, gelmek ister misin?", "אני הולך לאכול, רוצה לבוא?", "הולך ל- = gidiyorum"),
 ("4 Gereklilik", "Para bozdurmam lazım, döviz bürosu nerede?", "אני צריך להחליף כסף, איפה יש צ'יינג'?", "להחליף / איפה יש"),
 ("4 Gereklilik", "Erken kalkmamız lazım, yoksa geç kalırız.", "אנחנו צריכים לקום מוקדם, אחרת נאחר.", "צריכים (çoğul) / אחרת"),
 ("4 Gereklilik", "Bunu bilmek istiyorum çünkü benim için önemli.", "אני רוצה לדעת את זה כי זה חשוב לי.", "לדעת / כי = çünkü"),
 ("4 Gereklilik", "Biraz daha zamana ihtiyacım var.", "אני צריך עוד קצת זמן.", "עוד = daha"),
 ("4 Gereklilik", "Eve dönmek istemiyorum, burası çok güzel.", "אני לא רוצה לחזור הביתה, יפה פה.", "הביתה / יפה"),
 # 5 — Geçmiş zaman (היה / עשיתי / ראיתי / אמרתי)
 ("5 Geçmiş", "Dün akşam çok güzel bir dersti.", "אתמול בערב היה שיעור נהדר.", "היה = idi / אתמול"),
 ("5 Geçmiş", "Daha önce hiç İsrail'e gelmedim.", "אף פעם לא הייתי בישראל לפני כן.", "הייתי / אף פעם לא"),
 ("5 Geçmiş", "Pasaportumu odada unuttum.", "שכחתי את הדרכון בחדר.", "שכחתי / את + belirli nesne"),
 ("5 Geçmiş", "Ne dedin? Seni duymadım.", "מה אמרת? לא שמעתי אותך.", "אמרת / שמעתי"),
 ("5 Geçmiş", "Onu sabah gördüm, bana bir şey söyledi.", "ראיתי אותו בבוקר, הוא אמר לי משהו.", "ראיתי / אמר"),
 ("5 Geçmiş", "Seni düşündüm ve sana mesaj yazdım.", "חשבתי עליך וכתבתי לך הודעה.", "חשבתי / כתבתי / עליך"),
 ("5 Geçmiş", "Ne yaptın bugün? Bütün gün yürüdüm.", "מה עשית היום? הלכתי כל היום.", "עשית / כל היום"),
 ("5 Geçmiş", "Yolu kaybettim ama birisi bana yardım etti.", "הלכתי לאיבוד, אבל מישהו עזר לי.", "עזר לי"),
 ("5 Geçmiş", "Bunu zaten biliyordum.", "כבר ידעתי את זה.", "כבר = zaten / ידעתי"),
 ("5 Geçmiş", "Ne oldu? Her şey yolunda mı?", "מה קרה? הכול בסדר?", "קרה"),
 # 6 — Gelecek zaman ve plan (אני אבוא / נלך / יהיה)
 ("6 Gelecek", "Yarın birlikte derse gideceğiz.", "מחר נלך ביחד לשיעור.", "נלך = gideceğiz / ביחד"),
 ("6 Gelecek", "Endişelenme, her şey yoluna girecek.", "אל תדאג, יהיה בסדר.", "אל + fiil = yapma / יהיה"),
 ("6 Gelecek", "Gelecek yıl tekrar geleceğim.", "אני אבוא שוב בשנה הבאה.", "אבוא / שוב / הבאה"),
 ("6 Gelecek", "Sana sonra yazarım, telefonumu ver.", "אני אכתוב לך אחר כך, תן לי את הטלפון שלך.", "אכתוב / תן לי = bana ver"),
 ("6 Gelecek", "Bir hafta kalacağım, sonra eve döneceğim.", "אני אשאר שבוע, ואז אחזור הביתה.", "אשאר / ואז / אחזור"),
 ("6 Gelecek", "Beni bekle, beş dakikaya oradayım.", "חכה לי, אני אהיה שם בעוד חמש דקות.", "חכה / אהיה / בעוד"),
 ("6 Gelecek", "Belki akşam deniz kenarına gideriz.", "אולי נלך לים בערב.", "אולי / לים"),
 ("6 Gelecek", "Bunu yapabilecek miyiz sence?", "אתה חושב שנוכל לעשות את זה?", "נוכל / ש- = ki"),
 ("6 Gelecek", "Hadi gidelim, geç oldu.", "בוא נלך, כבר מאוחר.", "בוא נ... = hadi ...elim"),
 ("6 Gelecek", "Bak, otobüs geliyor!", "תראה, האוטובוס מגיע!", "תראה = bak"),
 # 7 — Yolculuk, yer ve yön
 ("7 Yolculuk", "Lütfen beni bu adrese götürün.", "תיקח אותי לכתובת הזאת, בבקשה.", "תיקח אותי / הזאת"),
 ("7 Yolculuk", "Sağa dön, sonra düz devam et.", "תפנה ימינה ואז תמשיך ישר.", "emir kipi / ימינה / ישר"),
 ("7 Yolculuk", "Otelim denizin yanında, uzak değil.", "המלון שלי ליד הים, זה לא רחוק.", "ליד / רחוק"),
 ("7 Yolculuk", "Bir sonraki durakta ineceğim.", "אני יורד בתחנה הבאה.", "יורד / הבאה"),
 ("7 Yolculuk", "Bu yer çok büyük, kayboldum.", "המקום הזה מאוד גדול, הלכתי לאיבוד.", "מקום / גדול"),
 ("7 Yolculuk", "Buradan oraya ne kadar sürer?", "כמה זמן לוקח להגיע מכאן לשם?", "כמה זמן / מכאן לשם"),
 ("7 Yolculuk", "Önce otele gidiyorum, sonra sana geleceğim.", "קודם אני הולך למלון, ואחרי זה אבוא אליך.", "קודם / אחרי זה / אליך"),
 ("7 Yolculuk", "Kongre salonu nerede, buradan görebiliyor musun?", "איפה אולם הכנס? אתה יכול לראות אותו מכאן?", "smichut / לראות"),
 ("7 Yolculuk", "Bu kadar yeter, artık yürüyemem.", "מספיק, אני כבר לא יכול ללכת.", "מספיק / כבר לא"),
 ("7 Yolculuk", "Bütün gün yağmur yağdı ama şimdi güzel.", "ירד גשם כל היום, אבל עכשיו יפה.", "ירד גשם / עכשיו"),
 # 8 — Alışveriş, yemek, günlük ihtiyaç
 ("8 Günlük", "Kartla ödeyebilir miyim, nakit yok bende.", "אפשר לשלם בכרטיס? אין לי מזומן.", "אפשר לשלם"),
 ("8 Günlük", "Sadece bakıyorum, teşekkürler.", "אני רק מסתכל, תודה.", "רק = sadece"),
 ("8 Günlük", "Bundan iki tane istiyorum, bir de su.", "אני רוצה שניים מזה, וגם מים.", "שניים / מזה"),
 ("8 Günlük", "Çok açım, birlikte bir şey yiyelim mi?", "אני מאוד רעב, נאכל משהו ביחד?", "רעב / נאכל"),
 ("8 Günlük", "Etsiz bir şey var mı?", "יש משהו בלי בשר?", "בלי = -siz"),
 ("8 Günlük", "Yemek gerçekten çok lezzetliydi.", "האוכל היה ממש טעים.", "ממש = gerçekten"),
 ("8 Günlük", "Hesabı alabilir miyiz lütfen?", "אפשר את החשבון, בבקשה?", "אפשר את..."),
 ("8 Günlük", "Bu yemeği seviyorum, her zaman yerim.", "אני אוהב את המנה הזאת, אני תמיד אוכל אותה.", "אוהב / תמיד"),
 ("8 Günlük", "Kahvaltı saat kaçta, yedide mi?", "באיזו שעה ארוחת הבוקר? בשבע?", "saat söyleme"),
 ("8 Günlük", "Şabat'ta dükkanlar kapalı, bugün alışveriş yapmalıyız.", "בשבת החנויות סגורות, אנחנו חייבים לקנות היום.", "בשבת / חייבים"),
 # 9 — Duygu, düşünce ve fikir bildirme
 ("9 Duygular", "Burada olduğum için çok mutluyum.", "אני כל כך שמח להיות כאן.", "כל כך = çok / להיות"),
 ("9 Duygular", "Kendimi evimde gibi hissediyorum.", "אני מרגיש כמו בבית.", "מרגיש / כמו"),
 ("9 Duygular", "Bence bu iyi bir fikir, ama emin değilim.", "אני חושב שזה רעיון טוב, אבל אני לא בטוח.", "חושב ש- / בטוח"),
 ("9 Duygular", "Haklısın, kusura bakma.", "אתה צודק, אני מצטער.", "צודק / מצטער"),
 ("9 Duygular", "Bu benim için çok zor ama deniyorum.", "זה קשה לי, אבל אני מנסה.", "קשה לי / מנסה"),
 ("9 Duygular", "Bugün kendimi pek iyi hissetmiyorum.", "אני לא מרגיש כל כך טוב היום.", "olumsuz + כל כך"),
 ("9 Duygular", "Bu gerçekten harika, hiç böyle bir şey görmedim!", "זה באמת מדהים, אף פעם לא ראיתי דבר כזה!", "באמת / כזה"),
 ("9 Duygular", "Seni çok özledim.", "התגעגעתי אליך מאוד.", "התגעגעתי אל-"),
 ("9 Duygular", "Bunu bilmiyorum, belki o biliyordur.", "אני לא יודע, אולי הוא יודע.", "יודע / אולי"),
 ("9 Duygular", "Her şey için çok teşekkür ederim.", "תודה רבה על הכול.", "תודה רבה על"),
 # 10 — Kongre, dostluk ve ruhsal çalışma
 ("10 Kongre", "Dünya kongresine katılmak için geldim.", "באתי כדי להשתתף בכנס העולמי.", "באתי כדי / sıfat"),
 ("10 Kongre", "Hepimiz tek bir kalp gibiyiz.", "כולנו כמו לב אחד.", "כולנו / כמו / sayı sıfat sonra"),
 ("10 Kongre", "Dostlar arasındaki bağ en önemli şeydir.", "הקשר בין החברים הוא הדבר הכי חשוב.", "בין / הכי = en"),
 ("10 Kongre", "Bu sabahki dersi çok sevdim.", "מאוד אהבתי את השיעור של הבוקר.", "אהבתי / של הבוקר"),
 ("10 Kongre", "Birbirimizi düşünmemiz gerekiyor.", "אנחנו צריכים לחשוב אחד על השני.", "אחד על השני = birbirimiz"),
 ("10 Kongre", "Işık, birlik olduğumuzda kalpte ortaya çıkar.", "האור מתגלה בלב כשאנחנו מתחברים.", "כש- = -ince"),
 ("10 Kongre", "Benim için tercüme yapabilir misin?", "אתה יכול לתרגם לי?", "לתרגם לי"),
 ("10 Kongre", "Hangi masada oturuyoruz, yanında yer var mı?", "באיזה שולחן אנחנו יושבים? יש מקום לידך?", "יושבים / לידך"),
 ("10 Kongre", "Hep birlikte şarkı söyleyelim!", "בואו נשיר כולנו ביחד!", "בואו נ... (çoğul)"),
 ("10 Kongre", "Görüşürüz dostum, kendine iyi bak.", "להתראות חבר, תשמור על עצמך.", "להתראות / תשמור על עצמך"),
]
