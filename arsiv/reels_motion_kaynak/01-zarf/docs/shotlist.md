# Zarf açılışı: çekim listesi (ONAY BEKLİYOR — build yok)
14,0 s · 74,66 "bpm" (= vals ölçüsü: 1 vuruş = 1 ölçü "BİR-iki-üç" = 0,804 s) · 17 vuruş (0–16) · format: yalnız 9x16 (1080x1920)
Müzik: USAF Band Strauss Waltz Medley, özgün kayıtta 111,57 s'den 14 s (kamu malı; docs/music_license.md) · VO: yok
Izgara: t = 0,599 + vuruş × 0,8036 s. 4 ölçülük cümle başları (büyük değişimler): 0 → 0,60 · 4 → 3,81 · 8 → 7,03 · 12 → 10,24 · 16 → 13,46
Renk: mürdüm #2b1526 (vurgu/son kart), krem #ede5d7, fildişi #faf7f0, altın #d0ae6a (tek vurgu), gri-mürdüm #5e4f5a
Yazı: Display = Archivo 800 (sitenin başlık yüzü), UI = DM Sans. Türkçe harfler latin + latin-ext dosyalarında ayrı
(fonts/display(-ext).woff2, ui(-ext).woff2) → index.html'e unicode-range'li ikinci @font-face eklenecek.

Tüm ekranlar gerçek: 390x844 @2x kare kare telefon kayıtları (kaynak/tanitim_tr/dusty-blue-champagne) ve yerel siteden çekimler.
Davetiye yalnız telefon ekranının içinde görünür; telefon dışında kâğıt nesne yok. Çift adı her ekranda "Elif & Kerem" (aynı kayıt seti).

| # | vuruş | süre (s) | çekim | ekranda (asset) | hareket | çıkış (geçiş) | ses |
|---|-------|----------|-------|-----------------|---------|----------------|-----|
| 1 | ön-vuruş–1 | 0,00–1,40 | Kanca: kapalı zarf | Telefon çerçevesi içinde `assets/seq/acilis/0001.jpg` (Dusty Blue, mühürlü zarf, "DAVETLİSİNİZ Elif & Kerem"). Üstte büyük yazı: **"Gerçek bir davetiye gibi"** (Display, mürdüm, krem zemin) | İlk karede telefon mühre 1,7x yakın; log ölçekli geri çekilme 1,7→1,0 (0–1,4 s). Yazı kelime kelime aşağıdan yaylanarak (ölçü başında "Gerçek", sonra "bir davetiye", "gibi") | Vuruş 1'de (1,40) mühre dokunma halkası (altın), kayıttaki gerçek dokunuşla aynı nokta | müzik; dokunma anı vuruş 1 |
| 2 | 1–5 | 1,40–4,62 | Gerçek açılış | `assets/seq/acilis/0013→0290.jpg` (kayıt 0,5–4,8 s; ~1,35x hızlandırılmış, eşlemesi: mühür düşüşü ≈ v2 2,21 s, kapak açılışı ≈ v3 3,01 s, kart yükselişi v3–v4, kart tam ≈ v5). Yazıya ekleme: **"açılır."** v3'te (kapak açıldığı an) altın alt çizgiyle | Telefon sabit, kamera 1,00→1,08 yavaş log itiş; yazı satırı v3'te yerine oturur (yay, hafif sekme) | Kartın fotoğrafı büyüyerek ekrana yayılır → anasayfa (eşleşen kesme: kayıtta da kart anasayfaya dönüşür) | v4 (3,81) cümle başı = kart çıkışı |
| 3 | 5–8 | 4,62–7,03 | Misafirin gördüğü site | `assets/seq/anasayfa/` (geri sayım saniyeleri gerçekten işliyor: "309 GÜN · 07 SAAT…", "Boğaziçi Teras", YANIT düğmesi). Yazı: **"Hikâyeniz, ayrıntılar ve RSVP"** (sitenin kendi cümlesi) | Telefon 6° eğimden düze döner, yazı satırı soldan sağa maskeyle açılır | v8'den hemen önce telefon ekranı sola kayarak sayfa değişimine geçer | v5 kesme, v6 yazı |
| 4 | 8–10 | 7,03–8,63 | Dört sayfa, ölçü başına bir sayfa | `assets/seq/sayfalar/t4.5.jpg` (Hikâye kartı) → `t8.0.jpg` (Günün Akışı: Tören 16:30, Kokteyl, Resepsiyon) → `t15.5.jpg` (Bizimle misiniz? + Yanıtınız formu). Alt şeritte sitenin sekmeleri GİRİŞ · HİKÂYE · DETAY · YANIT, etkin sekme altın | Her sayfa bir öncekinin üstüne yatay kaydırma (ikisi de ekranda; boş kare yok), 0,8 s'de bir. Yazı: **"Misafirlerinizin gerçekten kullanacağı dört sayfa"** | Son sayfadan sonra telefon küçülüp sağa çekilir, editör telefonu soldan girer (whip, iki ekran birlikte görünür) | v8 cümle başı, v9 tık |
| 5 | 10–12 | 8,63–10,24 | Düzenleme | `assets/seq/duzenle/` (Türkçe editör: "Biz" → İkinci partner "Kerem" yazılıyor → "Gün ve mekân", sağ üstte mürdüm **Yayınla** düğmesi). Yazı: **"Telefonunuzdan düzenleyin"** (sitedeki üst satır) | Kayıt gerçek hızda, harf harf yazım görünür; yazı satırı yukarıdan iner | Mürdüm "Yayınla" düğmesi büyüyerek bütün kareyi kaplar → son kart (renk taşır, flaş yok) | v11 yazı, v12 geçiş |
| 6 | 12–17 | 10,24–14,00 | Son kart (≥3,7 s) | Mürdüm #2b1526 zemin. `assets/logo/logo_img.svg` (S simgeli BKE Studio, krem/altın), Display: **"Tek tasarım. Tek ödeme."**, altın: **1.499 TL**, krem hap içinde **bkestudio.com/tr**, küçük UI satırı: **"Kendi isimlerinizle deneyin"** | Logo v12'de yerine oturur, başlık v13, fiyat v14, link v15; v16'dan sonra her şey durur (okuma süresi) | Kayıt 14,0 s'de kesilir, son 0,5 s müzik kısılır | v12 cümle başı |

Formatlar:
- 9x16 tek format. Telefon çerçevesi genişliğin ~%62'si, dikey ortada hafif aşağıda; yazılar üst %28'de, IG/TikTok güvenli alanının içinde (sağ 160 px ve alt 380 px boş kalır).

En uzun "yeni bir şey yok" aralığı: çekim 6 içinde v15–17 (≈2,2 s, bilinçli okuma payı); diğer her yerde ≤1,6 s.

## Onaydan önce kararlaştırılacaklar
1. **Fiyat:** yerel site (localhost:3100) fiyat bölümünde "Tasarım başına **374,25 TL**'den başlayan fiyatlarla" yazıyor; brief 1.499 TL diyor. Hangisi gösterilsin?
2. **Müzik:** birincil Strauss vals karışımı (romantik, akıcı). Yedek: Rossini "La Danza" (daha hızlı, 153 bpm, ızgarası hazır). Parçayı Muzaffer seçer.
3. **Efekt sesleri (SFX):** beceri bunları kodla sentezliyor. "Sentez müzik yok" kuralı yüzünden varsayılan: **SFX yok**, yalnız gerçek kayıt.
4. Yazılar sitenin kendi cümleleri; "ücretsiz" ya da başka bir iddia kullanılmadı.
