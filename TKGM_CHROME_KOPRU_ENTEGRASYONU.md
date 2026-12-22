# TKGM Chrome köprüsü – geliştirme dalı

Bu dal, İş Takip içindeki mevcut Parsel Sorgu modülünü koruyarak TKGM parsel detay sorgularını Chrome'da açık ve oturum açılmış TKGM sekmesi üzerinden yürütmek için hazırlanmıştır.

## Akış
1. İş Takip, açık iş kayıtlarını `parsel_sorgu_modulu.App(..., kaynak=..., takip_db=..., sonuc_geri_cagir=...)` ile Parsel Sorgu penceresine aktarır.
2. Parsel Sorgu, mahalle/ada/parsel detay isteğini `tkgm_kopru.TkgmKopru` üzerinden `127.0.0.1:8765` yerel servisine gönderir.
3. Chrome eklentisi yerel servisten işi alır; TKGM sekmesindeki kimlik doğrulama oturumuyla API sorgusunu yapar.
4. Eklenti yanıtı yerel servise döndürür; Parsel Sorgu modülü mevcut kayıt/analiz akışını sürdürür ve İş Takip'teki `parsel_kontrol` verisini günceller.

## Geliştirme dalı
`feature/parsel-sorgu-chrome-bridge`

`main` dalına bu geliştirme sırasında dokunulmaz. Testler tamamlanıp kullanıcı onayı alındıktan sonra PR/merge yapılır.

## Chrome eklentisi
`tkgm_chrome_eklenti` klasörünü Chrome > Uzantıları yönet > Geliştirici modu > Paketlenmemiş öğe yükle yoluyla yükleyin. TKGM Parsel Sorgu sayfasında oturum açık olmalıdır.

## Not
Köprü `tkgm_kopru` modülü içe aktarıldığında yerel HTTP servisini başlatır. Uygulama ve eklenti aynı Windows oturumunda çalışmalıdır. Servis portu `8765`'tir.
