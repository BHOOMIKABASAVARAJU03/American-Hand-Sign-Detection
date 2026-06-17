
import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
import numpy as np
import math
from collections import deque
import time

from tensorflow.python.eager.def_function import OptionalXlaContext

prediction_buffer = deque(maxlen=7)
final_label = ""
last_time = 0
delay = 0.1

cap = cv2.VideoCapture(0)
detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5","Model/labels.txt")

offset = 20
imgSize = 300

folder = "Data/C"
counter = 0

lables = ["A","B","C","D","G","L","O","R","V","Y"]

while True:
    success, img = cap.read()
    if not success or img is None:
        continue
    imgOutput = img.copy()
    hands, img = detector.findHands(img)
    if hands:
        hand = hands[0]
        x, y, w, h =hand['bbox']

        imgWhite =np.ones((imgSize,imgSize,3),np.uint8)*255
        imgCrop = img[y-offset:y + h+offset, x-offset:x + w+offset]

        imgCropShape = imgCrop.shape


        aspectRatio = h/w

        if aspectRatio >1:
            k = imgSize/h
            wCal = math.ceil(k*w)
            imgResize = cv2.resize(imgCrop,(wCal, imgSize))
            imgResizeShape = imgResize.shape
            wGap = math.ceil((imgSize-wCal)/2)
            imgWhite[:, wGap:wCal+wGap] = imgResize
            current_time = time.time()
            if current_time - last_time > delay:
                prediction,index = classifier.getPrediction(imgWhite, draw=False)
                confidence = max(prediction)

                if confidence > 0.9:
                    prediction_buffer.append(index)
                else:
                    prediction_buffer.clear()

                last_time = current_time

            if len(prediction_buffer)>0:
                final_index = max(set(prediction_buffer),key = prediction_buffer.count)
                final_label = lables[final_index]


        else:
            k = imgSize / w
            hCal = math.ceil(k * h)
            imgResize = cv2.resize(imgCrop, (imgSize, hCal))
            imgResizeShape = imgResize.shape
            hGap = math.ceil((imgSize - hCal) / 2)
            imgWhite[hGap:hCal + hGap, :] = imgResize
            current_time = time.time()
            if current_time - last_time > delay:
                prediction, index = classifier.getPrediction(imgWhite, draw=False)
                confidence = max(prediction)

                if confidence > 0.7:
                    prediction_buffer.append(index)
                last_time = current_time

            if len(prediction_buffer) > 0:
                final_index = max(set(prediction_buffer), key=prediction_buffer.count)
                final_label = lables[final_index]

        cv2.rectangle(imgOutput, (x - offset, y - offset-50),
                      (x - offset+90, y - offset-50+50), (255, 0, 255), cv2.FILLED)

        cv2.putText(imgOutput, final_label,(x, y - 26), cv2.FONT_HERSHEY_COMPLEX,1,(255,255,255),2)
        cv2.rectangle(imgOutput, (x - offset, y - offset),
                      (x + w + offset, y + h + offset),(255, 0 ,255),4)


        cv2.imshow("ImageCrop", imgCrop)
        cv2.imshow("ImageWhite",imgWhite)

    cv2.imshow("Image", imgOutput)
    cv2.waitKey(1)


