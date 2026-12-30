# GitHub yayını ve SignPath başvurusu

Bu dosya bir hazırlık rehberidir. GitHub’a veri göndermez. İlk sürümün imzalama ayarları kapalı tutulur.

## 1. Depoyu yayımlamadan önce

- [ ] Hedefi `RemziBerkAslan/navlun-ai-overlay` olarak doğrulayın. Farklı bir hesap kullanılacaksa README, güvenlik ve imzalama politikaları, yayın notları, CODEOWNERS ve iş akışındaki depo denetimini birlikte güncelleyin.
- [ ] Kodun ve iki Navlun AI görselinin MIT lisansıyla kamuya sunulmasına yetkiniz olduğunu doğrulayın. Marka sahipliğini ve üçüncü taraf lisanslarını kontrol edin.
- [ ] GitHub hesabında MFA’yı etkinleştirin. `git ls-files` ile yalnızca projeye ait dosyaları doğrulayın. Üst dizini GitHub’a göndermeyin.
- [ ] GitHub’da ek README, lisans ve .gitignore oluşturmadan boş, herkese açık bir depo oluşturun. Önerilen açıklama *Independent Windows overlay with local Turkish status captions for Skydive.*
- [ ] Yalnızca bu projenin kökünde, paylaşım kararı verildikten sonra aşağıdaki komutları çalıştırın.

```powershell
git remote add origin https://github.com/RemziBerkAslan/navlun-ai-overlay.git
git push -u origin main
```

- [ ] Ana dalı ve `v*` etiketlerini koruyun. İş akışlarında varsayılan izinleri salt okunur tutun. Dış katkıları birleşmeden önce inceleyin. GitHub özel güvenlik bildirimlerini etkinleştirin.

## 2. İlk yayın

1. GitHub Actions içindeki **Windows / Test and package** sonucunu inceleyin. Sürüm numarasını `navlun_overlay/__init__.py` içinde tutun. Etiket, `v` önekiyle bu sürüme eşit olmalıdır.
2. Değişiklik kaydını yayın tarihiyle güncelleyin. İncelenmiş ve testleri geçmiş `main` commit’inden `v0.1.0` etiketini oluşturup gönderin. İmzalamayı kapalı tutun.
3. Etiketin kendi Actions çalışmasından `portable-unsigned` çıktısını indirin. Dış arşivi açın. İçteki Windows ZIP dosyası ve `.zip.sha256` dosyası yayın ekleridir. Yerel derlemeyi, yalnız EXE dosyasını veya bir pull request çıktısını kullanmayın.
4. ZIP özetini karşılaştırın. Temiz bir Windows ortamında çıkardığınız paketi `--self-test` ile sınayın. İşlevleri, varsayılan yerel durum okumasını, kapatma seçeneğini, kaldırma adımlarını ve imzasız olduğunu yayın sayfasında açıklayın.
5. [Yayın metnini](RELEASE_NOTES.md) kullanıp sürüm etiketini ve her iki dosyayı doğrulayın. [Code signing policy](../CODE_SIGNING.md) bağlantısını indirme sayfasında koruyun. Yayını elle onaylayın.

## 3. Foundation başvurusu

- [ ] [Güncel şartları](https://signpath.org/terms) yeniden okuyun. Başvuru için hedef biçimde yayımlanmış sürüm, aktif bakım ve doğrulanabilir proje itibarı gerekir. Açık kaynak olmak kabul garantisi vermez.
- [ ] [Başvuruda](https://signpath.org/apply) herkese açık depo, indirme sayfası, kaynak etiketi, GitHub iş akışı, imzalama politikası, gizlilik ve ekip rolleri için gerçek bağlantıları sunun. Doğrulanabilen kullanım ve bakım geçmişini ekleyin.
- [ ] Uygulamayı doğru anlatın. Önerilen kısa açıklama aşağıdadır.

> Navlun AI Overlay is an independent, standard-user Windows desktop companion that displays Turkish status captions beside a separately installed Skydive window. It compares a small visible label region locally, offers a switch to disable pixel access, and leaves the original controls visible. The overlay requests no elevation or UIAccess. We seek Authenticode signing only for our own project executable built from reviewed tags on GitHub-hosted runners.

## 4. Yalnızca kabulden sonra

1. GitHub ve SignPath ekip üyelerinin MFA ve yetkilerini doğrulayın. SignPath’te her imzalama isteği için insan onayı gerektiren bir politika tanımlayın. Göndericiye yalnızca istek oluşturma yetkisi verin.
2. [SignPath GitHub bağlantısını](https://docs.signpath.io/trusted-build-systems/github) kurun. GitHub.com güvenilir derleme sistemini projeye bağlayın. Uygulamaya yalnız bu depoya erişim verin. Kaynak denetimlerini doğru depo, iş akışı ve korumalı sürüm etiketleriyle sınırlandırın.
3. [Artifact configuration](../signpath/artifact-configuration.xml) dosyasını SignPath’e tanımlayın. [Resmî örneklerle](https://docs.signpath.io/artifact-configuration/examples) ve hizmetin doğrulayıcısıyla kontrol edin. Girdi, kökünde yalnızca `NavlunAIOverlay.exe` bulunan GitHub ZIP çıktısıdır. Ürün adı, şirket, dosya adı ve dört parçalı sürüm denetlenir. Kütüphaneler imzaya gönderilmez.
4. GitHub’da yalnızca korumalı `v*` etiketlerine açık, onay gerektiren `code-signing` ortamını oluşturun. Aşağıdaki değerleri gerçek proje ayarlarından girin.

| Tür | Ad | Değer |
| --- | --- | --- |
| Ortam sırrı | `SIGNPATH_API_TOKEN` | Yalnızca istek gönderme yetkili token |
| Ortam değişkeni | `SIGNPATH_ORGANIZATION_ID` | Kuruluş kimliği |
| Ortam değişkeni | `SIGNPATH_PROJECT_SLUG` | Proje kısa adı |
| Ortam değişkeni | `SIGNPATH_SIGNING_POLICY_SLUG` | Manuel onay politikasının kısa adı |
| Ortam değişkeni | `SIGNPATH_ARTIFACT_CONFIGURATION_SLUG` | EXE yapılandırmasının kısa adı |
| Ortam değişkeni | `SIGNPATH_PUBLISHER` | Onaylı sertifikanın tam Subject değeri |
| Depo değişkeni | `SIGNPATH_ENABLED` | Tüm ayarlar hazır olduğunda `true` |

5. İlk imzalı sürümden önce README ve politikadaki güncel durumu düzeltin. Başarılı imzalı sürümün yayın metnine politikadaki SignPath atfını ekleyin. Kaynağı, derlemeyi ve sürümü her seferinde kontrol edip isteği SignPath’te elle onaylayın.
6. `portable-signed` çıktısında EXE’nin geçerli Authenticode imzasını, yayıncısını ve ZIP özetini doğrulayın. Yalnız bu EXE imzalıdır. ZIP ve diğer bileşenlerin aynı imzayı taşıdığını belirtmeyin. GitHub Release’i elle yayımlayın. Eski imzasız dosyaları sessizce değiştirmeyin.

İmza alınamazsa süreci durdurun ve imzalı sürüm yayımlamayın. `SIGNPATH_ENABLED` değişkenini kaldırmak yeni istekleri kapatır. Hiçbir anahtarı, sertifikayı veya erişim belirtecini depoya yazmayın.
