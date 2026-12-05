# PROJE: OPENCV İLE YÜZ TESPİTİ, HAREKET İZİ VE SAYAÇ UYGULAMASI
# 1. Kamerada (veya videoda) yüz tespit edip etrafına bounding box çizer.
# 2. Bounding box'ın merkez koordinatlarını sol üst köşeye yazdırır.
# 3. Son 60 merkez noktayı kaydedip birleştirerek yüzün hareketini görselleştirir.
# 4. Yüz ilk tespit edildiğinde sayaç başlatır, süreyi sağ üst köşeye yazdırır
#    ve yüz kamera açısından kaybolduğunda sayacı sıfırlar.

import cv2
import time

# OpenCV içinde hazır bulunan Haar Cascade yüz tespit dosyasını yüklüyoruz
faceCascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# 0 yazarak bilgisayar kamerasını açıyoruz (video için dosya adını yazabiliriz)
cap = cv2.VideoCapture(0)

# Son 60 merkez noktayı (x, y) şeklinde saklayacağımız liste
merkez_noktalari = []

# Yüz ilk tespit edildiği anın zamanını ve toplam süreyi tutacak değişkenler
baslangic_zamani = None
gecen_sure = 0.0

while True:
    # Kameradan yeni bir kare (frame) okuyoruz
    success, img = cap.read()
    if not success:
        break

    # Görüntünün genişliğini shape[1] ile alıyoruz (sağ üst yazı konumu için)
    genislik = img.shape[1]

    # Yüz tespiti için görüntüyü gri tona çeviriyoruz
    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Gri görüntü üzerinde yüzleri tespit ediyoruz
    faces = faceCascade.detectMultiScale(imgGray, 1.1, 5)

    if len(faces) > 0:
        # Birden fazla yüz varsa alanı (genişlik * yükseklik) en büyük yüzü seçiyoruz
        en_buyuk_alan = 0
        x, y, w, h = 0, 0, 0, 0
        for (fx, fy, fw, fh) in faces:
            alan = fw * fh
            if alan > en_buyuk_alan:
                en_buyuk_alan = alan
                x, y, w, h = fx, fy, fw, fh

        # Bounding box'ın merkez koordinatlarını hesaplıyoruz
        merkez_x = x + w // 2
        merkez_y = y + h // 2

        # Yüzün etrafına yeşil renkte bounding box (dikdörtgen) çiziyoruz
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Bounding box'ın merkezine kırmızı bir nokta koyuyoruz
        cv2.circle(img, (merkez_x, merkez_y), 5, (0, 0, 255), cv2.FILLED)

        # Yeni merkez noktasını listeye ekliyoruz; 60'ı geçerse en eski noktayı siliyoruz
        merkez_noktalari.append((merkez_x, merkez_y))
        if len(merkez_noktalari) > 60:
            merkez_noktalari.pop(0)

        # Son 60 merkez noktayı ardışık çizgilerle birleştirerek hareketi görselleştiriyoruz
        for i in range(1, len(merkez_noktalari)):
            cv2.line(img, merkez_noktalari[i - 1], merkez_noktalari[i], (255, 0, 0), 2)

        # Yüz ilk kez tespit edildiyse başlangıç zamanını kaydediyoruz
        if baslangic_zamani is None:
            baslangic_zamani = time.time()

        # Yüzün kaç saniyedir tespit edildiğini her karede güncelliyoruz
        gecen_sure = time.time() - baslangic_zamani

        merkez_metni = f"Merkez: ({merkez_x}, {merkez_y})"
    else:
        # Yüz kamera açısından kaybolduğunda sayacı ve hareket izini sıfırlıyoruz
        baslangic_zamani = None
        gecen_sure = 0.0
        merkez_noktalari.clear()

        merkez_metni = "Merkez: (-, -)"

    # Sol üst köşeye bounding box'ın merkez koordinatlarını yazdırıyoruz
    cv2.putText(img, merkez_metni, (15, 35), cv2.FONT_HERSHEY_COMPLEX, 0.7, (0, 255, 0), 2)

    # Sağ üst köşeye yüzün kaç saniyedir tespit edildiğini yazdırıyoruz
    sure_metni = f"Sure: {gecen_sure:.1f} sn"
    cv2.putText(img, sure_metni, (genislik - 210, 35), cv2.FONT_HERSHEY_COMPLEX, 0.7, (0, 255, 255), 2)

    # Görüntüyü ekranda gösteriyoruz
    cv2.imshow("Yuz Takip", img)

    # 'q' tuşuna basıldığında döngüden çıkıyoruz
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Kamerayı serbest bırakıp tüm pencereleri kapatıyoruz
cap.release()
cv2.destroyAllWindows()
