# Navlun AI Overlay

Windows’ta Skydive penceresinin yanında Türkçe durum gösteren bağımsız bir masaüstü uygulaması. Küçük rozet tıklamaları alttaki pencereye geçirir. Geniş görünümde giriş alanı saydam kalır.

![Navlun AI rozetinin Dinliyor, Düşünüyor ve Konuşuyor durumları](docs/preview.png)

**Independent Windows companion.** The overlay shows Turkish captions next to the original controls. Only the overlay is distributed. The first build is unsigned. This project is unaffiliated with OpenAI.

[Code signing policy](CODE_SIGNING.md) · [Gizlilik / Privacy](PRIVACY.md) · [MIT lisansı](LICENSE) · [Katkıda bulun](CONTRIBUTING.md)

## Nasıl çalışır?

| Skydive | Rozet |
| --- | --- |
| Listening | Dinliyor |
| Thinking | Düşünüyor |
| Speaking | Konuşuyor |
| Belirsiz veya farklı bir durum | Yalnızca Navlun AI logosu |

Uygulama Windows’un paket kimliğini ve pencere başlığını kontrol eder. Tanıdığı küçük durum alanındaki pikselleri yerel olarak karşılaştırır. Bu işlem varsayılan olarak açıktır. Kapatmak için `--no-status` kullanın. [İşlenen bölge ve sınırlar](PRIVACY.md) belgelenmiştir.

Özgün simge, İngilizce metin ve düğmeler görünür kalır. Rozet bir tahmindir. Mikrofonun ya da bir işlemin durumunu doğrulamak için özgün göstergelere bakın. Arayüz, yazı tipi, dil veya ölçek değişiklikleri tanımayı etkileyebilir.

## Windows’ta kullanım

Windows 11 x64, standart Segoe yazı tipleri ve Skydive özelliği etkin resmî Codex Windows uygulaması gerekir. Overlay herhangi bir hesap, yönetici yetkisi veya UIAccess izni istemez.

### Taşınabilir paket

[GitHub Releases](https://github.com/RemziBerkAslan/navlun-ai-overlay/releases) sayfasında yayımlanmış bir sürüm varsa Windows x64 ZIP dosyasını ve aynı adlı `.sha256` dosyasını indirin. İlk sürüm imzasızdır. [Code signing policy](CODE_SIGNING.md)

İndirme klasöründe PowerShell ile dosya özetini karşılaştırın. Sürüm değiştiğinde dosya adını güncelleyin.

```powershell
$file = 'NavlunAIOverlay-0.1.0-windows-x64-unsigned.zip'
$expected = ((Get-Content -LiteralPath "$file.sha256" -Raw) -split '\s+')[0]
(Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -eq $expected
```

Sonuç `True` olmalıdır. Bu kontrol dosya bütünlüğünü sınar. Yayıncının kimliğini doğrulamaz. Windows çalıştırmayı engellerse güvenlik korumalarını açık tutun.

1. ZIP’in **tamamını** boş bir klasöre çıkarın. `_internal` klasörünü EXE ile birlikte tutun.
2. `NavlunAIOverlay.exe` dosyasını çalıştırın. Skydive açık değilse Windows’tan kayıtlı uygulamayı açması istenir.
3. Skydive’ı kendiniz açmak isterseniz `.\NavlunAIOverlay.exe --follow` komutunu kullanın. Rozet yalnızca desteklenen pencere görünürken belirir.
4. Bildirim alanındaki Navlun AI simgesine sağ tıklayarak görünümü gizleyin, durum algılamayı değiştirin veya **Yalnızca katmanı kapat** seçeneğini kullanın.

### Kaynak koddan

Depo kökünde Windows x64 için Python 3.12 ile çalıştırın.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -m navlun_overlay --self-test
.\.venv\Scripts\pythonw.exe -m navlun_overlay --follow
```

| Seçenek | Etkisi |
| --- | --- |
| `--follow` | Skydive’ı başlatmadan pencereyi bekler. |
| `--no-status` | Durum piksellerini okumayı kapatır. Menüden tekrar açabilirsiniz. |
| `--self-test` | Pencere açmadan, ekrandan veri okumadan çizimi sınar ve çıkar. |

İlk iki seçenek birlikte kullanılabilir. Uygulama otomatik başlangıç kaydı oluşturmaz. Ayarlar yeniden başlatıldığında sıfırlanır.

## Kaldırma

Bildirim alanından **Yalnızca katmanı kapat** seçeneğini kullanın. Çıkardığınız taşınabilir klasörü silin. Kaynaktan çalıştırdıysanız projeyi ve içindeki `.venv` klasörünü kaldırabilirsiniz. Codex kurulumunda değişiklik gerekmez.

## Geliştirme

[Test ve derleme](CONTRIBUTING.md) · [Yayın süreci](docs/RELEASE.md) · [Güvenlik](SECURITY.md) · [Üçüncü taraflar](THIRD_PARTY.md) · [Değişiklikler](CHANGELOG.md)

Projenin kendi kaynak kodu, belgeleri ve görselleri MIT lisanslıdır. Ürün adları ilgili sahiplerine aittir. Bu bağımsız proje OpenAI ile bağlantılı değildir.
