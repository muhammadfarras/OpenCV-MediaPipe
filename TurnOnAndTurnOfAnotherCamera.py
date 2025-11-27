import mediapipe as mp
import cv2
import threading
import time
import requests

def MainOpenCV():
    """
        What this code do ?

        Turn On and turn off (change from gray to RGB) another webcam using augmented button

        Created by Muhammad Farras Ma'ruf
    """

    controlling_cv = cv2.VideoCapture(0)
    controlled_cv = cv2.VideoCapture(1)

    ## Create the model
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=4)
    mp_drawing = mp.solutions.drawing_utils

    ## flagging make reqest
    is_the_gate_open = False

    while True:

        (scs_1,img_1) = controlling_cv.read()
        (scs_2, img_2) = controlled_cv.read()
        # kondisi pertama controlled monitor adala graysacel
        # img_2 = cv2.cvtColor(img_2, cv2.COLOR_BGR2GRAY)

        # flipe the camera
        img_1 = cv2.flip(img_1,1)
        tinggi, lebar, channel = img_1.shape


        img_2 = cv2.flip(img_2,1)

        # membuat button kanan atas
        margin_button = 50
        button_size = 30
        hitting_location = (img_1.shape[1]-50,margin_button)
        hitting_location_close = (img_1.shape[1] - hitting_location[0], margin_button)



        # ekstraksi informasi
        imgRGB = cv2.cvtColor(img_1,cv2.COLOR_BGR2RGB)

        # process the image
        result = hands.process(imgRGB)

        # Check apakah ada tangan masuk
        if landmark_hands := result.multi_hand_landmarks:

            for which_hand, hand in enumerate(landmark_hands):

                for which_index, which_landmark in enumerate(hand.landmark):

                    posisi_lebar_landmark, posisi_tinggi_landmark = int(which_landmark.x * lebar), int(
                        which_landmark.y * tinggi)

                    if which_index == 8:
                        img_1 = cv2.circle(img_1, (posisi_lebar_landmark, posisi_tinggi_landmark), 2, (0, 255, 0),
                                           cv2.FILLED)

                        # hitting logic
                        margin_hittin = (abs(posisi_lebar_landmark - hitting_location[0]), abs(posisi_tinggi_landmark - hitting_location[1]))

                        margin_hittin_close = (abs(posisi_lebar_landmark - hitting_location_close[0]), abs(posisi_tinggi_landmark - hitting_location_close[1]))

                        print(f"Finger {(posisi_lebar_landmark, posisi_tinggi_landmark)}")
                        print(f"position hitting {hitting_location}")
                        print(f"delta hittin {margin_hittin}")

                        # Hitting logi akan jalan jika pintu ata lampu mati
                        if sum(margin_hittin) <= 40 and not is_the_gate_open:

                            ## immedietly set is the gate open to true
                            is_the_gate_open = True

                            ## Kirim request
                            trigger_open_gate_async(request_open_the_gate)
                            print(f"BUtton kepencet")

                        elif sum(margin_hittin_close) <= 40 and is_the_gate_open:
                            ## immedietly set is the gate open to true
                            is_the_gate_open = False

                            ## Kirim request
                            trigger_open_gate_async(request_close_the_gate)
                            print(f"BUtton kepencet")



                mp_drawing.draw_landmarks(img_1, hand, mp_hands.HAND_CONNECTIONS)

        # Flagging apakah pintu kebuk, hilangkan button jika kebukan
        if not is_the_gate_open:
            img_1 = cv2.circle(img_1, hitting_location, button_size, (255, 0, 0), cv2.FILLED)
        else:
            img_1 = cv2.circle(img_1, hitting_location_close, button_size, (0, 0, 255), cv2.FILLED)
            cv2.putText(img_1, "Lampu peringatan menyala", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 3)



        cv2.imshow("controlling monitors", img_1)
        cv2.imshow("controlled monitors", img_2)


        cv2.waitKey(1)


def request_open_the_gate():
    url = "http://192.168.0.152/open_gate"
    resp = requests.post(url, json={"text": "open the gate"})
    print(resp.text)

def request_close_the_gate():
    url = "http://192.168.0.152/close_gate"
    resp = requests.post(url, json={"text": "close the gate"})
    print(resp.text)

def trigger_open_gate_async(function):
    thread = threading.Thread(target=function)
    thread.daemon = True  # background thread, won't block exit
    thread.start()

if __name__ == '__main__':
    MainOpenCV()
