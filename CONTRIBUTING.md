# Katkıda bulunma

Windows x64 ve CPython 3.12 kullanın. PowerShell komutlarını depo kökünden çalıştırın. Proje ayrı bir uygulamadır. Geliştirme ve test için Codex kurulumu gerekmez.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes --only-binary=:all: -r requirements-build.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m navlun_overlay --self-test
.\.venv\Scripts\python.exe -m tools.build
```

`delivery/` klasöründe taşınabilir ZIP ve SHA-256 dosyası oluşur. Derleme geçici ve temiz bir klasörde yapılır. Çıktıları depoya eklemeyin. Rozet çizimi değişirse `.\.venv\Scripts\python.exe -m tools.preview` komutuyla örneği yenileyin.

## Kaynak rehberi

| Dosya | Sorumluluk |
| --- | --- |
| `navlun_overlay/app.py` | Bildirim menüsü ve pencere takibi |
| `navlun_overlay/win32.py` | Windows API çağrıları ve paket kimliği kontrolü |
| `navlun_overlay/status.py` | Sınırlı durum bölgesi ve yazı şekillerini karşılaştırma |
| `navlun_overlay/graphics.py` | DPI uyumlu rozet ve saydam çerçeve |
| `tools/build.py` | Windows paketi, sürüm bilgisi ve yetki denetimi |

## Değişiklik önerme

1. Değişikliğin amacını ve varsa gizlilik etkisini açıklayın. Örneklerde yapay veriler kullanın.
2. Yalnızca yayımlama hakkınız olan, MIT lisansına uygun içerik ekleyin. Başka bir uygulamanın dosyalarını, gerçek ekran görüntülerini, kullanıcı verilerini ve imzalama anahtarlarını eklemeyin.
3. Ekran okuma sınırını ve özgün düğmelerin kullanılabilirliğini koruyun. Yeni davranışı çevrimdışı testlerle doğrulayın.
4. Bağımlılık değişikliklerinde kaynak, lisans, tam sürüm ve Windows x64 wheel SHA-256 değerini doğrulayın. Temiz ortamda kurulum ile derlemeyi tekrarlayın.
5. Pull request açın. Yetkili ekip dışından gelen her değişikliği bir inceleyici onaylamalıdır. Kaynak kodu ve imzalamaya erişimi olan ekip üyeleri çok faktörlü doğrulama kullanır.

Güvenlik sorunlarını [özel olarak bildirin](SECURITY.md). Sürümler için [yayın süreci](docs/RELEASE.md) ve [Code signing policy](CODE_SIGNING.md) geçerlidir.
