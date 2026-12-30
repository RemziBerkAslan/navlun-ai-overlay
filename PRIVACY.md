# Gizlilik / Privacy policy

Navlun AI Overlay runs locally. It has no network client, telemetry, microphone input, account access, clipboard access or remote service. Status detection compares a small region of the visible desktop in memory. Use `--no-status` to turn it off and `--follow` to avoid launching the separately installed application.

## İşlenen veriler

- Katman, hedef pencereyi ayırt etmek için Windows’tan paket ailesini, yürütülebilir dosyanın adını, pencere başlığını, görünürlüğünü, konumunu ve ekran ölçeğini sorgular. Süreç belleğini okumaz.
- Durum algılama açıkken tanınan küçük durum kutusu içinden bir bölge okunur. Bu bölge %100 ölçekte en fazla 68 × 16 piksel, izin verilen en yüksek ölçekte 544 × 128 pikseldir. Sabit bir kutuda yaklaşık 150 ms aralıklarla, konum değiştiğinde ise yeniden kontrol edilir.
- Okuma, masaüstünün o anda görünen piksellerini içerir. Başka bir pencere aynı bölgeyi kapatırsa onun küçük bir bölümü de karşılaştırmaya girebilir. Görüntü dosyaya yazılmaz, ağ üzerinden gönderilmez ve uygulama tarafından arşivlenmez. Tanıma, üç sabit sözcüğün yazı şekillerini karşılaştırır.
- Uygulama mikrofona, hesap bilgilerine, sohbet geçmişine veya panoya erişmez. Telemetri, reklam, otomatik güncelleme ve kullanıcı kaydı yoktur.

## Denetimler

`--no-status` ile başlatınca durum alanı okunmaz. Bildirim menüsündeki **Türkçe durum algılama** ayarı geçerli oturum içindir. Görünüm gizliyken durum pikselleri okunmaz. **Yalnızca katmanı kapat** seçeneği izlemeyi bitirir.

Varsayılan başlatma ve **Skydive’ı aç** komutu, gerekirse Windows’tan ayrı uygulamayı açmasını ister. Bu çağrıda kullanıcı içeriği aktarılmaz. Otomatik açılışı önlemek için `--follow` kullanın.

## Ayrı hizmetler

Windows ve resmî uygulama kendi ayarlarına göre çalışır. Bunlar için [Microsoft gizlilik bildirimi](https://privacy.microsoft.com/privacystatement) ve [OpenAI gizlilik politikası](https://openai.com/policies/privacy-policy/) geçerlidir. İndirme ve hata bildirimleri için [GitHub gizlilik bildirimi](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) geçerlidir. Python ve Pillow bu uygulamada yerel çalışır. SignPath yalnızca sürüm hazırlama sürecinde kullanılabilir. Kullanıcının cihazında çağrılmaz.
