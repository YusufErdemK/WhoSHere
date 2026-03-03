# WhoSHere

> Bu sefer README'yi Türkçe yazacağım.

Bu program ile bir odanın genişliğini ses frekansları kullanarak hesaplamaya çalışıyorum. Bu konularda bilgim yok ve AI araçlarını sıkça kullandım.

## Çalışma Mantığı

Sweep sesi (200Hz→4000Hz) hoparlörden yayılır, mikrofon cihaz tarafından kaydedilir. Bip sesiyle senkronizasyon sağlanır, ardından dekonvolüsyon ile Room Impulse Response hesaplanır. İlk yansımanın gecikmesinden oda boyutu tahmin edilir.

## Kurulum / Kullanım

### Cihazınına ADB indirin:

```bash
sudo apt install adb
```

Kontrol edebilirsiniz:

```bash
adb --version 
```

### Bir cihaza ihtiyacınız var:

> Analiz ve sweep oynatmak için bilgisayarınızı kullanacaksınız ancak mikrofon görevi görecek bir tablet, telefon veya bilgisayara ihtiyacınız olacak.

### Seçtiğiniz cihazda Hata Ayıklama modunu açın:

1. Ayarlar → Tablet Hakkında → Derleme numarasına 7 kez dokunun
2. Ayarlar → Geliştirici Seçenekleri → USB Hata Ayıklama → Aç

Bilgisayarınızda çalıştırın:
```bash
adb devices
```
Seçtiğiniz cihaza bir popup gelebilir, bilgisayara güven seçeneğini işaretleyin.

### Recorder Sitesini Yönlendirin
Cihazınızda recorder.html dosyasını görüntülemek için bilgisayarınızda bu komutları çalıştırın.

```bash
adb reverse tcp:8080 tcp:8080
```

Ardından:
```bash
cd ~/WhoSHere
python3 -m http.server 8080
```
Tabletinizin tarayıcısından buraya gidin:
```
http://localhost:8080/recorder.html
```

> Ses kaydediciyi başarılı bir şekilde görmeniz gerekli.

### Analiz Zamanı
Python kütüphanelerini indirin:

```bash
pip install numpy scipy sounddevice matplotlib --break-system-packages
```

sweeps/sweep_sync.wav dosyasını yüksek sesle oynatın ve aynı anda cihazınızdan ses kaydı alın.

> sweep_sync.wav dosyanız yoksa ```python3 sweepc.py``` komutunu çalıştırın.

Cihazınızdan kayıt aldığınız wav dosyasını bilgisayarınıza atın.

Analiz edin:

```bash
python3 analyze.py recordings/kayit_dosyan.wav
```

<p align=center><strong>Örnek çıktı:</p>

![egout](screenshots/output.png)