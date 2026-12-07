import re, os, shutil
mf = 'android/app/src/main/AndroidManifest.xml'
s = open(mf, encoding='utf-8').read()
perms = '''<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM"/>
<uses-permission android:name="android.permission.USE_EXACT_ALARM"/>
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
<uses-permission android:name="android.permission.VIBRATE"/>
<uses-permission android:name="android.permission.INTERNET"/>
'''
recv = '''<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationReceiver"/>
<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationBootReceiver">
<intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/><action android:name="android.intent.action.MY_PACKAGE_REPLACED"/><action android:name="android.intent.action.QUICKBOOT_POWERON"/><action android:name="com.htc.intent.action.QUICKBOOT_POWERON"/></intent-filter>
</receiver>
'''
s = s.replace('<application', perms + '<application', 1).replace('</application>', recv + '</application>', 1)
s = re.sub(r'android:label="[^"]*"', 'android:label="تورک تقویمی و اذانی"', s, count=1)
open(mf, 'w', encoding='utf-8').write(s)
g = 'android/app/build.gradle'
b = open(g).read()
b = re.sub(r'compileOptions\s*\{', 'compileOptions {\n        coreLibraryDesugaringEnabled true', b, count=1)
b += "\ndependencies {\n    coreLibraryDesugaring 'com.android.tools:desugar_jdk_libs:2.0.4'\n}\n"
open(g, 'w').write(b)
os.makedirs('android/app/src/main/res/raw', exist_ok=True)
import subprocess, sys

def get_ffmpeg():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--break-system-packages', 'imageio-ffmpeg'])
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        print('ffmpeg bulunamadı:', e)
        return None

FF = get_ffmpeg()

# İnternetten ezan sesi indirme: ezanlar.txt içindeki "isim|bağlantı" satırları
# İndirilen dosya ana klasöre isim.mp3 olarak kaydedilir, aşağıdaki tarama onu müezzin olarak ekler
import urllib.request
MAX_MB = 12
if os.path.exists('ezanlar.txt'):
    for line in open('ezanlar.txt', encoding='utf-8').read().splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '|' not in line:
            continue
        name, url = [x.strip() for x in line.split('|', 1)]
        name = re.sub(r'[\\/:*?"<>|]', '', name)
        target = name + '.mp3'
        if not name or os.path.exists(target):
            continue
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(rq, timeout=60).read(MAX_MB * 1024 * 1024 + 1)
            if len(data) > MAX_MB * 1024 * 1024:
                raise ValueError('dosya %d MB üstünde' % MAX_MB)
            if len(data) < 20000 or not (data[:3] == b'ID3' or (data[0] == 0xFF and (data[1] & 0xE0) == 0xE0)):
                raise ValueError('geçerli bir mp3 değil')
            open(target, 'wb').write(data)
            print('INDIRILDI:', target, len(data) // 1024, 'KB')
        except Exception as e:
            print('INDIRILEMEDI:', name, e)

res_list = []
for f in sorted(os.listdir('.')):
    if f.lower().endswith('.mp3'):
        base = f[:-4]
        res = re.sub(r'[^a-z0-9_]', '_', base.lower())
        if not re.match(r'[a-z]', res):
            res = 'm_' + res
        shutil.copy(f, 'android/app/src/main/res/raw/' + res + '.mp3')
        for lv in (25, 50, 75, 150):
            out = 'android/app/src/main/res/raw/%s_v%d.mp3' % (res, lv)
            flt = 'volume=%s' % (lv / 100.0) + (',alimiter=limit=0.95' if lv > 100 else '')
            try:
                if not FF:
                    raise RuntimeError('ffmpeg yok')
                subprocess.run([FF, '-y', '-loglevel', 'error', '-i', f, '-filter:a', flt, out], check=True)
            except Exception as e:
                print('Ses seviyesi dosyası üretilemedi, orijinal kopyalandı:', e)
                shutil.copy(f, out)
        res_list.append(res + '|' + base)
open('muezzins.txt', 'w', encoding='utf-8').write('\n'.join(res_list) + '\n')
ps = open('pubspec.yaml', encoding='utf-8').read()
if 'muezzins.txt' not in ps:
    open('pubspec.yaml', 'w', encoding='utf-8').write(ps.replace('    - cities.txt', '    - cities.txt\n    - muezzins.txt'))
shutil.copy('main.dart', 'lib/main.dart')

# Release kodu küçültme (R8) bildirim eklentisini bozuyor: kapat ve kuralları ekle
b = open(g, encoding='utf-8').read()
b = re.sub(r'release\s*\{', "release {\n            minifyEnabled false\n            shrinkResources false\n            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'", b, count=1)
open(g, 'w', encoding='utf-8').write(b)
open('android/app/proguard-rules.pro', 'w').write('''-keep class com.dexterous.flutterlocalnotifications.** { *; }
-keepattributes Signature
-keepattributes *Annotation*
-keep class com.google.gson.reflect.TypeToken { *; }
-keep class * extends com.google.gson.reflect.TypeToken
''')

# Uygulama simgesi: icon.png varsa tüm boyutlara çevir
SIZES = [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]
if not os.path.exists('icon.png'):
    print('UYARI: icon.png reponun ana klasorunde bulunamadi, varsayilan Flutter simgesi kalacak')
else:
    for dname, sz in SIZES:
        os.makedirs('android/app/src/main/res/mipmap-%s' % dname, exist_ok=True)
    done = False
    try:
        try:
            from PIL import Image
        except ImportError:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--break-system-packages', 'pillow'])
            from PIL import Image
        im = Image.open('icon.png').convert('RGBA')
        for dname, sz in SIZES:
            im.resize((sz, sz), Image.LANCZOS).save('android/app/src/main/res/mipmap-%s/ic_launcher.png' % dname)
        done = True
    except Exception as e:
        print('Pillow ile simge uretilemedi:', e)
    if not done and FF:
        try:
            for dname, sz in SIZES:
                subprocess.run([FF, '-y', '-loglevel', 'error', '-i', 'icon.png', '-vf', 'scale=%d:%d' % (sz, sz),
                                'android/app/src/main/res/mipmap-%s/ic_launcher.png' % dname], check=True)
            done = True
        except Exception as e:
            print('ffmpeg ile simge uretilemedi:', e)
    # Android 8+ uyarlanabilir simge varsa PNG'nin onune gecer: kaldir
    ad = 'android/app/src/main/res/mipmap-anydpi-v26'
    if os.path.isdir(ad):
        shutil.rmtree(ad)
    print('SIMGE URETILDI' if done else 'UYARI: simge uretilemedi')

# Release derlemesinde kod küçültmeyi (R8) Flutter eklentisi de açabiliyor: derleme ayarı
# yüklendikten SONRA tekrar kapat ve koruma kurallarını ekle
b = open(g, encoding='utf-8').read()
b += """
afterEvaluate {
    android.buildTypes.release.minifyEnabled = false
    android.buildTypes.release.shrinkResources = false
    android.buildTypes.release.proguardFiles('proguard-rules.pro')
}
"""
open(g, 'w', encoding='utf-8').write(b)
print('----- build.gradle -----')
print(b)


# Kıble pusulası için gerekli paket
ps2 = open('pubspec.yaml', encoding='utf-8').read()
if 'flutter_compass' not in ps2:
    ps2 = ps2.replace('  shared_preferences: ^2.3.2', '  shared_preferences: ^2.3.2\n  flutter_compass: ^0.8.1')
    open('pubspec.yaml', 'w', encoding='utf-8').write(ps2)


# Sistem ayarlarını açmak için gerekli paket
ps3 = open('pubspec.yaml', encoding='utf-8').read()
if 'android_intent_plus' not in ps3:
    ps3 = ps3.replace('  shared_preferences: ^2.3.2', '  shared_preferences: ^2.3.2\n  android_intent_plus: ^5.1.0')
    open('pubspec.yaml', 'w', encoding='utf-8').write(ps3)
# Özel yazı tipleri: ana klasördeki .ttf/.otf dosyaları
os.makedirs('fonts', exist_ok=True)
fl = []
for f in sorted(os.listdir('.')):
    if f.lower().endswith(('.ttf', '.otf')):
        fam = os.path.splitext(f)[0]
        shutil.copy(f, 'fonts/' + f)
        fl.append((fam, f))
open('fonts.txt', 'w', encoding='utf-8').write('\n'.join(fam for fam, _ in fl) + '\n')
ps4 = open('pubspec.yaml', encoding='utf-8').read()
if 'fonts.txt' not in ps4:
    ps4 = ps4.replace('    - cities.txt', '    - cities.txt\n    - fonts.txt', 1)
if fl and '\n  fonts:' not in ps4:
    block = '  fonts:\n' + ''.join('    - family: "%s"\n      fonts:\n        - asset: fonts/%s\n' % (fam, f) for fam, f in fl)
    ps4 = ps4.replace('\nflutter:\n', '\nflutter:\n' + block, 1)
open('pubspec.yaml', 'w', encoding='utf-8').write(ps4)
