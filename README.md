# Gatt – Türk Takvimi ve Ezan

Şemsi (güneş), Kameri ve Miladi takvimi bir arada gösteren, ezan vakitleri ve günlük münasebetleri içeren Android uygulaması. Flutter ile yazılmıştır.

## Özellikler

- Şemsi, Kameri ve Miladi takvim
- Günlük münasebetler (tarihî, kültürel, dinî)
- Ezan sesi ve şehir listesi
- Uygulama içi güncelleme (GitHub Releases üzerinden)

## Dosya Yapısı

| Dosya / Klasör | Açıklama |
|---|---|
| `main.dart` | Uygulamanın ana kodu |
| `pubspec.yaml` | Paketler ve ayarlar |
| `assets/icon.png` | Uygulama ikonu |
| `azan.mp3` | Ezan sesi |
| `cities.txt` | Şehir listesi |
| `takvim.html` | Takvimin HTML taslağı |
| `patch.py` | Derleme sırasında dosyaları düzenleyen betik |
| `.github/workflows` | GitHub Actions ile APK derleme |

## APK Derleme

Her `main` dalına yapılan commit'te GitHub Actions otomatik olarak APK derler.

1. **Actions** sekmesine gir
2. Son çalışan işlemi aç
3. **Artifacts** bölümünden APK'yı indir

Hazır sürümler için **Releases** bölümüne bak.

## Güncelleme

1. `main.dart` (gerekirse `pubspec.yaml`) dosyasını düzenle
2. Commit et
3. Actions yeni APK'yı derlesin
4. Yeni sürümü Releases'e yükle

## Gereksinimler

- Android 5.0 ve üzeri
