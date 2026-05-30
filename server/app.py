from flask import Flask
from flask_cors import CORS
import pandas as pd
import cv2
import threading
import os
from datetime import datetime
from deepface import DeepFace # pyright: ignore[reportMissingImports]

app = Flask(__name__)
CORS(app)

database_path = "known_faces"
attendance_file = "attendance.csv"

camera_running = False
thread = None

if not os.path.exists(attendance_file):
    df = pd.DataFrame(columns=["Name", "Time"])
    df.to_csv(attendance_file, index=False)

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

marked_names = set()

def run_camera():
    global camera_running, marked_names

    cap = cv2.VideoCapture(0)

    while camera_running:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray, 1.1, 5, minSize=(50, 50)
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            try:
                face_roi = frame[y:y+h, x:x+w]

                result = DeepFace.find(
                    img_path=face_roi,
                    db_path=database_path,
                    enforce_detection=False,
                    silent=True
                )

                if len(result) > 0 and len(result[0]) > 0:

                    matched_path = result[0].iloc[0]["identity"]
                    name = os.path.splitext(os.path.basename(matched_path))[0]

                    cv2.putText(frame, name, (x, y-10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                                (0, 255, 0), 2)

                    if name not in marked_names:
                        time = datetime.now().strftime("%H:%M:%S")

                        df = pd.read_csv(attendance_file)
                        df.loc[len(df)] = [name, time]
                        df.to_csv(attendance_file, index=False)

                        marked_names.add(name)
                        print(name, "Marked")

            except Exception as e:
                print("Error:", e)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

@app.route("/start", methods=["POST"])
def start():
    global camera_running, thread

    if not camera_running:
        camera_running = True
        thread = threading.Thread(target=run_camera)
        thread.start()

    return {"status": "camera started"}


@app.route("/stop", methods=["POST"])
def stop():
    global camera_running
    camera_running = False
    return {"status": "camera stopped"}


@app.route("/attendance")
def attendance():
    df = pd.read_csv(attendance_file)
    return df.to_json(orient="records")


@app.route("/")
def home():
    return "Attendance System Running"


if __name__ == "__main__":
    app.run(port=5000, debug=True)