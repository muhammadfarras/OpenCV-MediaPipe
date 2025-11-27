import cv2
import mediapipe as mp
import time

cap = cv2.VideoCapture(0) ## Angka representasi dari webcam yang digunakan

## Create module media pipe hands
mp_hands = mp.solutions.hands

## membuat objek tangan
# Inisiator objke hands memlili 4 parameter
# 1. static image mode, 2. maksimal deteksi tangan, 3. tingkat konfiden deteksi,4 tingkat konfiden trakcing
hands = mp_hands.Hands()

## Sebuah method yang kita gunakan untuk menggambar tangan
mp_drawing = mp.solutions.drawing_utils

## Membuat FPS Rumus FPS adlaah 1(currentTime - previouse time)
waktu_sebelumnya = time.time()

while True:

    ## Balikan booealn dan img
    success, img = cap.read()

    ## Kita harus mengkonversi img kedalam rgb, karena objek hands hanya mengenal rgb, sedangkan opencv adalah  BGR, jadi kita samakan ke RGB
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Memanggil fungsi proses untuk memberikan frame
    ## Balikan dari method ini, dapat kita ekstraski untuk digunakan pada tujuan tertentu
    hasil = hands.process(imgRGB)

    jempol_menyatu = False
    # print(dir(hasil)) reutr value dari hasil adalah tupple, kita akan bermai pada mutli_hand_landmarks ketika mengkestraksi data
    if hasil.multi_hand_landmarks:

        ## mainan, posisi jempol satu dan yang lainnya
        p_jmpl_satu, p_jmpl_dua = (0,0),(1000,1000)


        # Pertama kali untuk ekstrasi, kita perlu menguji apakah dalam frame terdapat dua tangan atau tidak (kit amenggunakan defautl argumen, dimaan bisa mendeteksi 2 tangan maksimal)
        for tangan_ke, hand_landmark in enumerate(hasil.multi_hand_landmarks):

            ## Untuk ekstraksi petunjuk (landmark) dari setiap titik tangan (ada 20)
            ## kita dapat memanggil method landmark disetipa titik petujuk
            # dokumentasi https://mediapipe.readthedocs.io/en/latest/solutions/hands.html
            for id, landmark in enumerate(hand_landmark.landmark):
                # kita menggunakan enumerate untuk mengetahuui id berapa dan posisi tangan (x,y and z)
                # print(id, landmark)

                # setiap id memliki 3 landmark, xyz, nilai tersebut dalam bentuk desimal
                # menggunakan informasi tersebut ktta dapat menentukan lokasi tangan. Namun untuk menentukan lokasi petunjuk pada gambar, posisi ditentukan dengan memperkirakan pixel (bukan desimal)
                # Maka untuk mendapatkan lokasi landmark dalam bentuk pixel, kita perlu mengkjalikan x dan y denga heigh dan width dari image kita atau streaming. kita dapat menggunakan method shape pada image, nilai kembaliannya heigh, widht dan channle

                tinggi, lebar, canel = img.shape

                # nilia tengah (pixel) sumbu x dan y
                tengah_x =  int(landmark.x * lebar)
                tengah_y = int(landmark.y * tinggi)

                ## NIlai piexl diatas menggambarkan 21 petnjuk yg ada pada tangan, cuman, kita bisa memanfaatkan enumerate id untuk mengetahui titik mana nilai piel tersebut
                # contoh saya mau mengbil hanya posisi pixel jempol dari dokumentasi posisi jempok ada pada index 4
                if id == 4:
                    if (tangan_ke == 0):
                        p_jmpl_satu = (tengah_x,tengah_y)
                    if (tangan_ke == 1):
                        p_jmpl_dua = (tengah_x, tengah_y)
                    #print (tangan_ke,id,tengah_x,tengah_y)


            if len(hasil.multi_hand_landmarks) == 2:
                beda_pixel_x = abs(p_jmpl_satu[0] - p_jmpl_dua[0])
                beda_pixel_y = p_jmpl_satu[1] - p_jmpl_dua[1]

                print(f' pixel x 1 {p_jmpl_satu[0]}')
                print(f' pixel x 2 {p_jmpl_dua[0]}')
                print(f' beda pixel x {beda_pixel_x}')

                if beda_pixel_x <= 20:
                    jempol_menyatu = True

            else:
                jempol_menyatu = False
            mp_drawing.draw_landmarks(img,hand_landmark,mp_hands.HAND_CONNECTIONS)

    # Kalkulasi FPS
    waktu_sekarang = time.time()
    fps = int(1/(waktu_sekarang - waktu_sebelumnya))
    waktu_sebelumnya = waktu_sekarang

    ## flip biar kaya cermin
    img = cv2.flip(img, 1)

    ## Memasukan FPS kedalam image
    # cv2.putText(img,str(fps),(10,80),cv2.FONT_HERSHEY_TRIPLEX,2,(0,0,255),1)

    ## Pakah jempol menyatu
    if (jempol_menyatu):
        print(abs(img.shape[0]/2))
        cv2.putText(img, "Love Tania.....", (20, 240), cv2.FONT_ITALIC, 2, (0, 0, 255), 2)

    ## Display gambar
    cv2.imshow('Gambar Saya',img)

    ## Waitkey
    cv2.waitKey(1)