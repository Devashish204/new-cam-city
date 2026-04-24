import serial
import time
import requests
from tkinter import *
import cv2
import time
from cvzone.PoseModule import PoseDetector
import serial.tools.list_ports


api_url = "http://localhost:8080/data"

def send_data_to_server(data):
    # Send HTTP POST request
    try:
        response = requests.post(api_url, json=data)
        if response.status_code == 200:
            print("POST request sent successfully")
        else:
            print("Error sending POST request:", response.text)
    except Exception as e:
        print("Exception occurred:", e)

def find_arduino_port():
    ports = serial.tools.list_ports.comports()
    for port, desc, hwid in sorted(ports):
        if "arduino" in desc.lower() or "usbserial" in hwid.lower():
            return port
    return None


# Open serial connection to Arduino
arduino_port = find_arduino_port()

if arduino_port:
    print(f"Arduino detected on port: {arduino_port}")
    arduino = serial.Serial(arduino_port, 9600, timeout=1)
    time.sleep(2)  # Wait for Arduino to initialize
else:
    print("Arduino not found. Please make sure it is connected.")


cap = cv2.VideoCapture(1)
detector = PoseDetector(0)

no_motion_timer = 0  # Initialize timer for tracking duration of no bounding boxes
no_motion_duration_threshold = (
    5 * 30  # Threshold duration for no bounding boxes (in seconds)
)


last_activity = ""

while True:
    success, img = cap.read()
    img = detector.findPose(img)
    lmList, bboxs = detector.findPosition(img, bboxWithHands=True)

    # print(f"no_motion_timer is {no_motion_timer}")
    # print(f"Last activity is {last_activity}")

    if bboxs:
        no_motion_timer = 0
        if last_activity == "NOT_DETECTED" or last_activity == "":
            print(f"Acticity delected and last activity was {last_activity}")
            value = str(1)
            arduino.write(value.encode())
            print("Data sent to Arduino:", value)

            ######## SEND DATA TO DATABASE USING WEB APPLICATION 
            data = {
                "deviceId": "1",
                "dataType": "ELECTRICITY_SAVER",
                "data": {"value": "TURN_ON"},
            }
            send_data_to_server(data)

            last_activity = "DETECTED"
            print(f"Now last activity is {last_activity}")

            # time.sleep((no_motion_duration_threshold / 30))
    else:
        no_motion_timer += 1
        if no_motion_timer >= no_motion_duration_threshold and (
            last_activity == "DETECTED" or last_activity == ""
        ):
            print(
                f"Time lapsed activity not delected and last activity was {last_activity}"
            )
            value = str(0)
            arduino.write(value.encode())
            print("Data sent to Arduino:", value)

            ######## SEND DATA TO DATABASE USING WEB APPLICATION 
            data = {
                "deviceId": "1",
                "dataType": "ELECTRICITY_SAVER",
                "data": {"value": "TURN_OFF"},
            }
            send_data_to_server(data)

            last_activity = "NOT_DETECTED"
            print(f"Now last activity is {last_activity}")
            

    cv2.imshow("Image", img)
    cv2.waitKey(1)
