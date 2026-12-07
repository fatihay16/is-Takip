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
