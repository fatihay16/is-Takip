# İş Takip V2 — geliştirme dalı

Bu dal, `is-takip-v1.1` dalının son hâlinden oluşturulmuştur. V1/V1.1 dallarına bu çalışma kapsamında yazma yapılmamıştır.

## V2 ilk paketi

- Yeni **Genel Bakış** sekmesi eklendi ve program bu sekmeyle açılacak şekilde ayarlandı.
- Toplam kayıt, açık işler, geciken işler, bu ay encümen, bu ay tahsil edilen harç ve parsel onayı bekleyen kayıtlar canlı veriden hesaplanır.
- Son eklenen 12 kayıt listelenir; çift tıklamayla ilgili kayda gidilir.
- Genel Bakış ekranından geciken işler, parsel onayı bekleyenler, bu ay encümen, Grafikler ve Fen Klasörü alanlarına hızlı geçiş sağlanır.
- Fen Klasörü kayıt adedi gösterilir.
- Yeni ekran mevcut SQLite tablolarını okur; veritabanı şeması veya mevcut kayıtlar değiştirilmez.
- EXE paketleme betiğine yeni modül eklendi.

## Sonraki V2 aşamaları

1. Parsel seçildiğinde açılan daha kapsamlı ve hızlı detay alanı.
2. TKGM koordinat verisinin mevcut formatını doğruladıktan sonra harita görünümü.
3. Akıllı/kayıtlı parsel filtreleri ve kullanıcı tercihleri.
4. Yarım ekran ve tam ekran düzeninde görsel kontrol ve iyileştirme.

## Test durumu

Bu commitler GitHub dalına işlendi; bu ortamda Windows masaüstü uygulaması çalıştırılamadığı için gerçek veritabanıyla açılış, görsel düzen ve TKGM uçtan uca testi yapılmış değildir. İlk deneme V1'in kullandığı canlı veritabanı yerine bir kopya üzerinde yapılmalıdır. V1/V1.1 dalı korunmalıdır.

## V2 ikinci paket — Parsel detay paneli

- Parsel Sorgu tablosunun sağına, seçili parseli anlık gösteren bir detay paneli eklendi.
- İl/ilçe/mahalle, ada/parsel, durum, alan, nitelik, son kontrol zamanı ve bağlı iş kayıtları tek ekranda gösterilir.
- Pasif parsellerde pasif işlem açıklaması, işlem türü/tarihi ve yeni parseller de gösterilir.
- Varsa devam parsellerinden oluşan hareket zinciri kısa özet olarak gösterilir.
- “Hareket zincirini ve ayrıntıları aç” düğmesi mevcut ayrıntılı hareket penceresini açar.
- “Parsel bilgisini kopyala” düğmesi seçili parselin konum ve numara bilgisini panoya kopyalar.
- Panel yalnızca kayıtlı veriyi okur; seçme veya paneli açma sırasında TKGM'ye yeni sorgu göndermez.
- Değişiklik yalnızca arayüz katmanındadır; SQLite tabloları, TKGM sorgu sayacı ve parsel_kontrol yazma akışı değiştirilmedi.


## V2 üçüncü paket — Akıllı parsel filtreleri

- Parsel Sorgu listesine hızlı filtreler eklendi: tüm parseller, sorgu bekleyenler, aktif, pasif, son 7 günde kontrol edilenler ve iş kaydına bağlı parseller.
- Mahalle, ada, parsel, nitelik, işlem bilgisi ve iş kayıt numarası alanlarında anlık metin araması eklendi.
- Filtre ve arama tercihleri yerel ayarlarda hatırlanır; temizle düğmesi tüm filtreleri kaldırır.
- Filtreleme yalnızca ekrandaki listeyi etkiler; veritabanındaki kayıtları silmez/değiştirmez ve TKGM isteği göndermez.
- Sağ detay paneli filtreleme sonrası da seçili satırın durumuna göre güncellenir.
- Son 7 gün filtresi, tarih alanını ISO ve bilinen Türkçe tarih biçimlerinde okuyabilir.

## Test durumu

Kod GitHub'a işlendi. Bu ortamda Windows/PySide6 masaüstü arayüzünü çalıştırıp görsel veya gerçek veritabanı testi yapamadım. Kullanıcı testinde ilk olarak filtrelerin doğru sonuç verdiği ve filtre temizlenince tüm kayıtların geri geldiği kontrol edilmelidir.


## V2 dördüncü paket — Parsel durum sayaçları

- Parsel listesi üstüne Toplam, Aktif, Pasif, Bekleyen ve Listelenen sayaçları eklendi.
- Durum sayaçları arama metninden ve hızlı filtreden bağımsızdır; kapalı iş parsellerini gösterme seçeneğine göre temel kapsamı dikkate alır.
- Listelenen sayısı mevcut filtre ve arama sonucunu gösterir.
- Yalnızca ekrandaki özet bilgidir; veritabanına yazma veya TKGM isteği yoktur.
- Kod GitHub'a işlendi; masaüstü ortamında çalıştırma testi bu oturumda yapılamadı.


## V2 beşinci paket — Seçili parselleri panoya kopyalama

- Parsel Sorgu alt araç çubuğuna "Seçilileri kopyala" eklendi.
- Çoklu satır seçimi desteklenir.
- İl, ilçe, mahalle, ada, parsel, durum, alan, nitelik, işlem, yeni parseller ve son kontrol alanları sekme ayrımlı biçimde panoya alınır; Excel'e doğrudan yapıştırılabilir.
- Kopyalama yalnızca panoyu kullanır; veritabanına veya TKGM sorgu akışına dokunmaz.
- Kod GitHub'a işlendi; masaüstü ortamında çalıştırma testi bu oturumda yapılamadı.


## V2 altıncı paket — Parsel tablosu klavye kısayolları

- Tabloda seçili parseller Ctrl+C ile Excel'e yapıştırılabilir sekme ayrımlı biçimde panoya kopyalanır.
- Ctrl+Enter ile seçili parselin ayrıntı ve hareket zinciri penceresi açılır.
- Kısayollar yalnızca Parsel Sorgu tablosu odaktayken çalışır; başka ekranların kısayollarını etkilemez.
- Kod GitHub'a işlendi; Windows/PySide6 masaüstü çalıştırma testi bu oturumda yapılamadı.


## V2 yedinci paket — Parsel tablosunda sütuna göre sıralama

- Tablo başlıklarına tıklayarak ilgili sütuna göre artan/azalan sıralama yapılabilir.
- Ada, parsel ve alan sütunlarında değerler sayısal biçimde sıralanır; diğer sütunlarda metin sıralaması kullanılır.
- Sıralama yalnızca ekrandaki model sırasını değiştirir; veritabanındaki kayıtların sırası veya içeriği değişmez.
- Kod GitHub'a işlendi; masaüstü/PySide6 testini bu oturumda çalıştıramadım.


## V2 sekizinci paket — Parsel tablosu sütun görünürlüğü

- Tablo sütun başlıklarına sağ tıklayınca sütun görünürlüğü menüsü açılır.
- Kullanıcı istemediği sütunları gizleyebilir, ihtiyaç duyduklarını yeniden gösterebilir.
- "Tüm sütunları göster" komutu tüm sütunları geri getirir.
- Bu işlem yalnızca görünümü etkiler; kayıtlar ve sorgu akışı değişmez.
- Kod GitHub'a işlendi; Windows/PySide6 arayüz testi bu oturumda yapılamadı.


## V2 dokuzuncu paket — Sütun görünürlüğü tercihini hatırlama

- Parsel tablosunda sağ tıkla gizlenen sütunların listesi mevcut ayar tablosuna JSON olarak kaydedilir.
- Program yeniden açıldığında gizli sütunlar geri yüklenir.
- "Tüm sütunları göster" tercihi sıfırlar ve sonraki açılışta tüm sütunlar görünür.
- Mevcut veritabanı şeması değiştirilmedi; yalnızca var olan ayar tablosu kullanıldı.
- Kod GitHub'a işlendi; Windows/PySide6 çalıştırma testi bu oturumda yapılamadı.


## V2 onuncu paket — Aramaya hızlı erişim

- Ctrl+F, Parsel Sorgu arama alanına odaklanır ve mevcut metni seçer.
- Filtreyi temizle komutu, arama metninin kayıtlı tercihini de boşaltır; böylece eski arama sonraki açılışta geri gelmez.
- Kod GitHub'a işlendi; masaüstü arayüz testi bu oturumda yapılamadı.


## V2 on birinci paket — Excel aktarımında filtre kapsamı

- Excel'e aktar düğmesi artık tabloda o anda görünen satırları esas alır.
- Hızlı filtre, metin araması ve kapalı iş kayıtlarını gizleme tercihi Excel aktarımına da uygulanır.
- Parsel hareket zinciri sayfası da aynı seçili kayıt kümesinden üretilir; böylece ana sayfa ile zincir sayfasının kapsamı tutarlı kalır.
- Filtre sonucunda kayıt yoksa boş/yanıltıcı dosya oluşturmak yerine bilgi mesajı gösterilir.
- Veritabanına, kayıtların içeriğine ve TKGM sorgu akışına müdahale edilmez.
- Kod GitHub V2 dalına işlendi; Windows/PySide6 üzerinde gerçek Excel açma testi bu oturumda yapılamadı.


## V2 on ikinci paket — Parsel hareket zaman çizelgesi

- Parsel detay penceresine ayrı bir "Zaman Çizelgesi" sekmesi eklendi.
- Kayıtlı hareketler tarih bilgisi varsa kronolojik sıralanır; tarih bulunmayan kayıtlar listenin sonuna alınır.
- Her hareket; parsel numarası, kayıtlı durum, tarih ve mevcut açıklamasıyla ayrı kartta gösterilir.
- Tarih alanı bulunmayan hareketlerde tarih uydurulmaz; "Tarih bilgisi kayıtta yok" ifadesi gösterilir.
- Kayıtlı hareket yoksa seçili parselin mevcut durumu ve eldeki açıklama gösterilir.
- Görünüm salt okunurdur; TKGM'ye yeni istek göndermez ve veritabanını değiştirmez.
- Kod GitHub V2 dalına işlendi; Windows/PySide6 üzerinde görsel ve gerçek veri testi bu oturumda yapılamadı.


## V2 on üçüncü paket — Zaman çizelgesinde açıklamadan tarih çözümleme

- TKGM hareket kayıtlarında tarih ayrı bir alanda bulunmuyorsa, açıklama metninin içindeki `20/10/2026 Tarihli ...` benzeri tarih de artık okunur.
- Nokta, eğik çizgi ve kısa çizgiyle yazılmış gün/ay/yıl biçimleri desteklenir.
- Tarih bulunmayan kayıtlar yine listenin sonuna alınır; tarih uydurulmaz.
- Yalnızca görüntüleme/sıralama davranışı değişti; veritabanı ve TKGM istek akışı etkilenmez.
- Kod GitHub V2 dalına işlendi. Gerçek TKGM kayıtlarıyla Windows/PySide6 görsel testi bu oturumda yapılamadı.


## V2 on beşinci paket — Zaman çizelgesinde hareket geçmişini koruma

- Zaman çizelgesi artık özet görünümündeki gibi aynı parsel numarası için tek bir son hareket kaydına indirgenmiyor; farklı açıklama/durum kayıtlarını da koruyor.
- Alt parsellerin TKGM verisindeki işlem tarihi, işlem türü ve açıklaması hareket kaydıyla birleştirilirken kaybolmuyor.
- Aynı parsel, durum ve açıklamaya sahip yinelenen kayıtlar tekilleştiriliyor.
- Mevcut özet/hareket tablosu birleştirme mantığı korunuyor; düzenleme yalnızca zaman çizelgesi verisini ve alt parsel hareket alanlarının korunmasını etkiliyor.
- Windows üzerinde gerçek TKGM verisiyle çalışma testi henüz yapılmadı.


## V2 on altıncı paket — Parsel zinciri bağlantı açıklaması

- Hareket Zinciri tablosuna "Bağlantı Bilgisi" sütunu eklendi.
- TKGM kaydında işlem türü bulunuyorsa alt parselin hangi işlem sonrası zincirde göründüğü açıklanır.
- İşlem türü yoksa pasif açıklamasından çıkarılmaya çalışılır; bu da mümkün değilse genel "TKGM alt parsel kaydı" ifadesi kullanılır.
- İşlem tarihi ve işlem türü ayrı sütunlarda korunur.
- Üst-alt parsel ilişkisi servis tarafından açıkça verilmediğinde kesin ebeveyn bağlantısı varmış gibi gösterilmez; sekmede bu sınırlama kullanıcıya açıklanır.
- Veritabanı şeması ve TKGM istek sayısı değiştirilmedi. Windows üzerinde görsel/çalışma testi yapılmadı.


## V2 on yedinci paket — Parsel zincirini durum gruplarına ayırma

- Hareket Zinciri sekmesinde alt parseller Aktif, Pasif ve Belirsiz başlıkları altında ayrı tablolar halinde gösterilir.
- Her grup başlığında kayıt adedi yer alır; üstte toplam ve durum sayaçları gösterilir.
- Bağlantı bilgisi, işlem tarihi ve işlem türü sütunları korunur.
- TKGM'nin açıkça sağlamadığı ebeveyn/çocuk bağlantısı kesinmiş gibi gösterilmez.
- Yalnızca pencere sunumu değişti; veritabanı şeması ve sorgu akışı değişmedi.
- Windows üzerinde görsel/çalışma testi yapılmadı.


## V2 on sekizinci paket — Zincir gruplarında tema uyumlu görsel durumlar

- Aktif, Pasif ve Belirsiz grup kutuları ayrı renkli kenarlık ve başlıklarla belirginleştirildi.
- Açık temada yeşil/turuncu/sarı, koyu temada daha koyu ama okunaklı karşılıkları kullanılır.
- Sadece Hareket Zinciri sekmesinin grup görünümü değişti; parsel kayıtları, veritabanı ve TKGM sorguları etkilenmedi.
- Windows üzerinde tema/görsel test henüz yapılmadı.


## V2 on dokuzuncu paket — Hareket Zinciri satır renkleri

- Aktif, Pasif ve Belirsiz grupların tablo satırlarına da ayrı arka plan ve yazı renkleri verildi.
- Açık ve koyu temalar için ayrı, kontrastı yüksek renk çiftleri kullanılır.
- Renkler tablo hücrelerine doğrudan uygulandığından tema stil sayfasının arka planı ezmesi önlenmeye çalışılır.
- Yalnızca Hareket Zinciri sekmesinin görünümü değişti; veri ve TKGM sorgu akışı etkilenmedi.
- Windows üzerinde gerçek görsel test henüz yapılmadı.


## V2 yirminci paket — Zaman çizelgesinde işlem rozetleri ve koyu tema

- Zaman çizelgesi kartları açık/koyu temaya göre ayrı renklerle çizilir; koyu temada açık yazı ve koyu kart zemini kullanılır.
- İşlem türü kayıtta varsa veya açıklamadan güvenle çıkarılabiliyorsa "İŞLEM: ..." rozeti gösterilir.
- Kart açıklaması ve tarih metni kartın durum rengiyle uyumlu hale getirilir.
- Tarih sıralama mantığı korunur; kayıt tarihi yoksa tarih uydurulmaz.
- Yalnızca zaman çizelgesi görünümü değişti. Windows üzerinde gerçek tema testi henüz yapılmadı.


## V2 yirmi birinci paket — Zaman çizelgesi tarih aralığı filtresi

- Başlangıç ve bitiş tarihi alanları eklendi (GG/AA/YYYY; nokta ve ISO tarih biçimi de kabul edilir).
- Filtre uygulanınca yalnız seçilen tarih aralığındaki hareketler listelenir.
- Tarihi olmayan hareketler, tarih filtresi kullanıldığında dışarıda bırakılır; filtre boşsa tüm kayıtlar gösterilir.
- Başlangıç/bitiş sırası doğrulanır; hatalı tarih için uyarı verilir.
- Gösterilen/toplam hareket sayısı ve filtreyi temizleme düğmesi eklendi.
- Yeni TKGM sorgusu ve veritabanı yazımı yoktur. Windows üzerinde çalışma testi henüz yapılmadı.


## V2 yirmi ikinci paket — Hareket zinciri haritası

- Parsel Haritası sekmesi artık başlangıç parselinin yanı sıra kayıtlı hareket zincirindeki alt parsellerin geometrilerini de aynı çizim alanında gösterir.
- Başlangıç parseli ve alt parseller farklı renklerle çizilir; parsel numaraları şekillerin yanında etiketlenir.
- Yeni TKGM isteği gönderilmez; yalnızca mevcut kayıtlı geometri kullanılır.
- Önceki sürümde alt parsellerin geometri bilgisi kaydedilmediğinden, bu güncellemeden önce sorgulanmış zincir kayıtlarında geometri eksik olabilir. Güncellemeden sonra yeniden sorgulanan kayıtlar geometriyi saklar.
- Veritabanı şeması değiştirilmedi. Windows/PySide6 üzerinde gerçek veri ve görsel çalışma testi henüz yapılmadı.


## V2 yirmi üçüncü paket — Tek birleşik parsel hareket tablosu

- Zaman Çizelgesi sekmesi ve başlangıç/bitiş tarih filtreleri arayüzden kaldırıldı.
- Ayrı Hareket Tablosu ve Hareket Zinciri sekmeleri tek "Parsel Hareketleri" tablosunda birleştirildi.
- Tek tabloda ada/parsel, durum, alan, nitelik, işlem türü, işlem tarihi ve açıklama sütunları gösterilir.
- Aktif satırlar yeşil, pasif satırlar turuncu, belirsiz satırlar gri renkle ayırt edilir; koyu temada da okunaklı renk karşılıkları kullanılır.
- İş kaydından tahmin edilen ancak TKGM'de ayrıca sorgulanmamış parseller "Pasif*" olarak işaretlenir.
- Kök parselin kayıtlı alan/nitelik/işlem bilgileri ve zincir alt parsellerin mevcut verileri tek listede birleştirilir.
- Veritabanı şeması ve TKGM sorgu akışı değiştirilmedi. Windows/PySide6 üzerinde görsel ve gerçek veri testi henüz yapılmadı.


## V2 yirmi dördüncü paket — Mahalle başlığı ve belirgin durum renkleri

- Parsel hareket penceresinin başlığına kayıtlı mahalle adı eklendi: "Mahalle Mahallesi - 167 ada 8 parsel hareket listesi" biçiminde.
- Üst başlık bandında da aynı mahalle/parsel bilgisi gösterilir.
- Birleşik Parsel Hareketleri tablosunda aktif ve pasif satır renkleri, zaman çizelgesindeki kart tasarımına yakın daha doygun ve belirgin tonlarla güçlendirildi.
- Durum ve parsel numarası kalın yazılır; durum metni biraz daha büyük gösterilir.
- Değişiklik yalnızca V2 dalındadır. Windows/PySide6 üzerinde görsel test henüz yapılmadı.


## V2 yirmi beşinci paket — Fen Klasörü ve Pasif Parsellerden tam detay

- Fen Klasörü'ndeki çift tık/Hareket listesi ve Pasif Parseller listesindeki detay açma işlemi, ilgili iş kaydıyla eşleşen yerel TKGM parsel kaydını bulursa tam Parsel Detay penceresini açar.
- Böylece Özet, Parsel Haritası, birleşik Parsel Hareketleri ve Grafik sekmeleri Fen Klasörü ve Pasif Parseller üzerinden de görüntülenebilir.
- Eşleştirme önce iş numarası-parsel bağlantısı üzerinden yapılır; gerekirse mahalle ve ada/parsel ile yerel kayıt aranır.
- Yalnızca daha önce kaydedilmiş parsel veritabanı okunur; detay açarken yeni TKGM isteği gönderilmez ve veritabanına yazma yapılmaz.
- Eşleşen tam TKGM kaydı bulunamazsa mevcut Fen zincir özeti açılmaya devam eder.
- Grafik, kayıtlı zincir düğümleri/kenarları üzerinden arayüzde çizilir; grafik görüntüsü veritabanına kaydedilmez.
- Windows/PySide6 gerçek veri testi henüz yapılmadı.


## V2 yirmi altıncı paket — 15 gündür kontrol edilmeyenler filtresi

- Parsel Sorgu hızlı filtrelerine "15 gündür kontrol edilmeyenler" seçeneği eklendi.
- Son kontrol tarihi bugünden 15 günden daha eski olan kayıtlar listelenir; tam 15 günlük kayıtlar da kapsanır.
- Son kontrol tarihi bulunmayan kayıtlar bu filtreye dahil edilmez; bu seçenek yalnızca daha önce sorgulanmış ama uzun süredir yeniden kontrol edilmemiş parselleri hedefler.
- Filtre mevcut arama, kapalı kayıtları gösterme tercihi ve Excel'e aktarma kapsamıyla birlikte çalışır.
- Filtre tercihi diğer hızlı filtreler gibi yerel ayarlarda saklanır. Veritabanı ve TKGM sorgu akışı değişmedi.


## V2 yirmi sekizinci paket — Fen Klasörü katmanlı parsel haritası

- Kayıtlı Parseller Haritası düğmesi TKGM Parsel Sorgu penceresinden kaldırılarak Fen Klasörü araç çubuğuna taşındı.
- Haritada sol tarafta Mahallelere göre / Fen işlerine göre katman seçimi eklendi.
- Mahalle seçimi yalnızca o mahalledeki kayıtlı geometrileri gösterir. Fen işi seçimi, işin eski ve yeni parsel listesiyle eşleşen kayıtlı geometrileri gösterir.
- Fare tekerleğiyle yakınlaştırma/uzaklaştırma, sol tuşla haritayı sürükleme ve + / − düğmeleri eklendi. Katmanın tamamını göster komutu görünümü yeniden sığdırır.
- Parsel seçildiğinde ayrıntıları sağ panelde gösterilir ve harita seçilen konuma yaklaşır.
- Yalnızca yerel parsel_kayitlari.db geometrileri kullanılır; yeni TKGM isteği ve veritabanı şeması değişikliği yoktur.
- Koordinatı/geometrisi daha önce kaydedilmemiş eski parseller haritada çizilemez; kayıtları silinmez veya değiştirilmez.
- Kod GitHub V2 dalına işlendi. Windows/PySide6 gerçek verisiyle çalışma ve görsel test henüz yapılmadı.
