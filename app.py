from flask import Flask, Response, jsonify, request, render_template_string
from ultralytics import YOLO
import cv2
import threading
import time
import os

"""
YOLOv8 Flask Single File Project
--------------------------------
Features:
1. YOLOv8 object detection
2. Detects 80 COCO objects
3. USB camera / laptop webcam support
4. Flask backend
5. HTML + CSS + JavaScript inside this same file
6. Mobile responsive UI
7. Browser voice output for detected object names

Required files:
- app.py
- yolov8n.pt   optional, but recommended to keep in same folder

Install:
pip install flask ultralytics opencv-python numpy

Run:
python app.py

Open:
http://127.0.0.1:5000

Mobile:
Connect phone and laptop to same Wi-Fi.
Open:
http://YOUR-LAPTOP-IP:5000
"""

app = Flask(__name__)

# If yolov8n.pt is present in this folder, it will use that.
# If not present, ultralytics will download automatically on first run.
MODEL_PATH = os.path.join(os.path.dirname(__file__), "yolov8n.pt")
model = YOLO(MODEL_PATH)

camera_index = 1
cap = None
cap_lock = threading.Lock()

latest_detections = []
latest_fps = 0.0
latest_frame_time = time.time()

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>YOLOv8 Object Detection with Voice</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, Helvetica, sans-serif;
            background: #f3f6fb;
            color: #172033;
        }

        .topbar {
            background: linear-gradient(135deg, #0f172a, #1e3a8a);
            color: white;
            padding: 22px 30px;
            display: flex;
            justify-content: space-between;
            gap: 15px;
            align-items: center;
        }

        .topbar h1 {
            margin: 0;
            font-size: 28px;
        }

        .topbar p {
            margin: 6px 0 0;
            opacity: 0.9;
        }

        .status-pill {
            background: #22c55e;
            color: white;
            padding: 10px 18px;
            border-radius: 50px;
            font-weight: bold;
            white-space: nowrap;
        }

        .layout {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 22px;
            padding: 22px;
        }

        .camera-card,
        .info-card,
        .classes-card {
            background: white;
            border-radius: 18px;
            padding: 20px;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
        }

        .video-header {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            align-items: center;
            margin-bottom: 14px;
        }

        .video-header h2,
        .info-card h2,
        .classes-card h2 {
            margin: 0 0 6px;
        }

        .video-header p,
        .small-text {
            margin: 0;
            color: #64748b;
            line-height: 1.5;
        }

        .fps-box {
            background: #eff6ff;
            color: #1d4ed8;
            border: 1px solid #bfdbfe;
            border-radius: 12px;
            padding: 10px 14px;
            font-weight: bold;
            white-space: nowrap;
        }

        .video-box {
            width: 100%;
            background: #020617;
            border-radius: 16px;
            overflow: hidden;
            border: 3px solid #e2e8f0;
        }

        .video-box img {
            width: 100%;
            display: block;
            min-height: 300px;
            object-fit: contain;
        }

        .controls {
            margin-top: 16px;
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            align-items: end;
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 6px;
        }

        label {
            font-weight: bold;
            font-size: 14px;
        }

        select,
        button {
            border: none;
            border-radius: 12px;
            padding: 12px 16px;
            font-size: 15px;
        }

        select {
            background: #f8fafc;
            border: 1px solid #cbd5e1;
        }

        button {
            background: #2563eb;
            color: white;
            cursor: pointer;
            font-weight: bold;
        }

        button:hover {
            background: #1d4ed8;
        }

        .detection-list {
            margin-top: 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .detect-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 13px;
        }

        .detect-name {
            font-weight: bold;
            text-transform: capitalize;
        }

        .confidence {
            background: #dcfce7;
            color: #166534;
            padding: 6px 10px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: bold;
        }

        .empty {
            text-align: center;
            color: #64748b;
            padding: 25px;
            border: 1px dashed #cbd5e1;
            border-radius: 14px;
        }

        .voice-box {
            margin-top: 18px;
            padding: 14px;
            background: #fff7ed;
            border: 1px solid #fed7aa;
            border-radius: 14px;
        }

        .voice-box h3 {
            margin: 0 0 8px;
        }

        .voice-box p {
            margin: 0;
            color: #9a3412;
        }

        .note {
            margin-top: 18px;
            padding: 14px;
            border-radius: 14px;
            background: #f1f5f9;
            color: #334155;
            line-height: 1.6;
        }

        .note span {
            font-weight: bold;
            color: #1d4ed8;
            word-break: break-all;
        }

        .classes-card {
            margin: 0 22px 22px;
        }

        .class-grid {
            display: grid;
            grid-template-columns: repeat(8, 1fr);
            gap: 10px;
        }

        .class-chip {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 9px 10px;
            border-radius: 50px;
            text-align: center;
            font-size: 13px;
            text-transform: capitalize;
        }

        @media (max-width: 1000px) {
            .layout {
                grid-template-columns: 1fr;
            }

            .class-grid {
                grid-template-columns: repeat(4, 1fr);
            }
        }

        @media (max-width: 600px) {
            .topbar {
                flex-direction: column;
                align-items: flex-start;
                padding: 18px;
            }

            .topbar h1 {
                font-size: 23px;
            }

            .layout {
                padding: 14px;
                gap: 14px;
            }

            .camera-card,
            .info-card,
            .classes-card {
                padding: 15px;
                border-radius: 14px;
            }

            .video-header {
                flex-direction: column;
                align-items: flex-start;
            }

            .controls {
                flex-direction: column;
                align-items: stretch;
            }

            select,
            button {
                width: 100%;
            }

            .classes-card {
                margin: 0 14px 14px;
            }

            .class-grid {
                grid-template-columns: repeat(2, 1fr);
            }

            .video-box img {
                min-height: 220px;
            }
        }
    </style>
</head>
<body>

    <header class="topbar">
        <div>
            <h1>YOLOv8 Object Detection</h1>
            <p>USB Camera - 80 Objects - Real-Time Voice Alert</p>
        </div>
        <div class="status-pill">Running</div>
    </header>

    <main class="layout">
        <section class="camera-card">
            <div class="video-header">
                <div>
                    <h2>Live Camera Feed</h2>
                    <p>Detected objects are shown with bounding boxes.</p>
                </div>
                <div class="fps-box">
                    FPS: <span id="fpsValue">0</span>
                </div>
            </div>

            <div class="video-box">
                <img id="videoFeed" src="/video_feed" alt="YOLOv8 Video Feed">
            </div>

            <div class="controls">
                <div class="control-group">
                    <label for="cameraIndex">USB Camera Index</label>
                    <select id="cameraIndex">
                        <option value="0">Camera 0</option>
                        <option value="1">Camera 1</option>
                        <option value="2">Camera 2</option>
                        <option value="3">Camera 3</option>
                    </select>
                </div>

                <button onclick="changeCamera()">Change Camera</button>
                <button onclick="toggleVoice()" id="voiceBtn">Enable Voice</button>
                <button onclick="speakNow()">Speak Now</button>
            </div>
        </section>

        <aside class="info-card">
            <h2>Detected Objects</h2>
            <p class="small-text">
                YOLOv8 COCO model detects 80 common objects like person, car, bus,
                bottle, chair, laptop, cell phone, dog, cat and more.
            </p>

            <div id="detectionList" class="detection-list">
                <div class="empty">No object detected yet</div>
            </div>

            <div class="voice-box">
                <h3>Voice Status</h3>
                <p id="voiceStatus">Voice is OFF. Click Enable Voice.</p>
            </div>

            <div class="note">
                <b>Mobile Use:</b> Connect mobile and laptop to same Wi-Fi. Open:
                <br>
                <span>http://YOUR-LAPTOP-IP:5000</span>
            </div>
        </aside>
    </main>

    <section class="classes-card">
        <h2>80 COCO Objects Supported</h2>
        <div id="classGrid" class="class-grid"></div>
    </section>

    <script>
        const detectionList = document.getElementById("detectionList");
        const fpsValue = document.getElementById("fpsValue");
        const voiceStatus = document.getElementById("voiceStatus");
        const voiceBtn = document.getElementById("voiceBtn");
        const classGrid = document.getElementById("classGrid");

        let voiceEnabled = false;
        let lastSpeechText = "";
        let lastSpeechTime = 0;

        const cocoClasses = [
            "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
            "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
            "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
            "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
            "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
            "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
            "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
            "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
            "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
            "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
            "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
            "hair drier", "toothbrush"
        ];

        function loadClasses() {
            classGrid.innerHTML = "";
            cocoClasses.forEach(item => {
                const chip = document.createElement("div");
                chip.className = "class-chip";
                chip.innerText = item;
                classGrid.appendChild(chip);
            });
        }

        function toggleVoice() {
            voiceEnabled = !voiceEnabled;

            if (voiceEnabled) {
                voiceBtn.innerText = "Disable Voice";
                voiceStatus.innerText = "Voice is ON. I will speak detected objects.";
                speakText("Voice enabled. Object detection speech started.");
            } else {
                voiceBtn.innerText = "Enable Voice";
                voiceStatus.innerText = "Voice is OFF. Click Enable Voice.";
                window.speechSynthesis.cancel();
            }
        }

        function speakText(text) {
            if (!voiceEnabled) return;

            if (!("speechSynthesis" in window)) {
                voiceStatus.innerText = "Speech is not supported in this browser.";
                return;
            }

            window.speechSynthesis.cancel();

            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = "en-IN";
            utterance.rate = 0.95;
            utterance.pitch = 1.0;
            utterance.volume = 1.0;

            window.speechSynthesis.speak(utterance);
        }

        function getDetectionSentence(detections) {
            if (!detections || detections.length === 0) {
                return "";
            }

            const names = detections.map(item => item.label);

            if (names.length === 1) {
                return `I detected ${names[0]}`;
            }

            const last = names.pop();
            return `I detected ${names.join(", ")} and ${last}`;
        }

        function speakNow() {
            const items = [...document.querySelectorAll(".detect-name")].map(x => x.innerText);

            if (items.length === 0) {
                speakText("No object detected now.");
                return;
            }

            if (items.length === 1) {
                speakText(`I detected ${items[0]}`);
            } else {
                const last = items.pop();
                speakText(`I detected ${items.join(", ")} and ${last}`);
            }
        }

        async function fetchDetections() {
            try {
                const response = await fetch("/detections");
                const data = await response.json();

                fpsValue.innerText = data.fps || 0;

                const detections = data.detections || [];
                renderDetections(detections);

                const sentence = getDetectionSentence(detections);
                const now = Date.now();

                if (
                    voiceEnabled &&
                    sentence &&
                    sentence !== lastSpeechText &&
                    now - lastSpeechTime > 3000
                ) {
                    speakText(sentence);
                    lastSpeechText = sentence;
                    lastSpeechTime = now;
                }

            } catch (error) {
                console.error(error);
            }
        }

        function renderDetections(detections) {
            detectionList.innerHTML = "";

            if (!detections || detections.length === 0) {
                detectionList.innerHTML = `<div class="empty">No object detected yet</div>`;
                return;
            }

            detections.forEach(item => {
                const div = document.createElement("div");
                div.className = "detect-item";

                div.innerHTML = `
                    <span class="detect-name">${item.label}</span>
                    <span class="confidence">${Math.round(item.confidence * 100)}%</span>
                `;

                detectionList.appendChild(div);
            });
        }

        async function changeCamera() {
            const cameraIndex = document.getElementById("cameraIndex").value;

            try {
                const response = await fetch("/set_camera", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ camera_index: cameraIndex })
                });

                const data = await response.json();

                if (data.success) {
                    alert("Camera changed successfully. Page will refresh.");
                    location.reload();
                } else {
                    alert("Camera not found. Try another camera index.");
                }
            } catch (error) {
                alert("Camera change failed.");
                console.error(error);
            }
        }

        loadClasses();
        setInterval(fetchDetections, 1000);
        fetchDetections();
    </script>
</body>
</html>
"""


def open_camera(index=0):
    global cap, camera_index

    with cap_lock:
        camera_index = int(index)

        if cap is not None:
            cap.release()

        # CAP_DSHOW is useful for Windows USB camera.
        # On Linux/Mac fallback will work.
        cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

        if not cap.isOpened():
            cap = cv2.VideoCapture(camera_index)

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)

    return cap is not None and cap.isOpened()


def draw_detection_box(frame, box, label, confidence):
    x1, y1, x2, y2 = map(int, box)

    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    text = f"{label} {confidence:.2f}"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2

    (tw, th), _ = cv2.getTextSize(text, font, font_scale, thickness)

    y_text = max(y1 - 8, 20)
    cv2.rectangle(frame, (x1, y_text - th - 8), (x1 + tw + 8, y_text + 2), (0, 255, 0), -1)
    cv2.putText(frame, text, (x1 + 4, y_text - 4), font, font_scale, (0, 0, 0), thickness)


def generate_frames():
    global latest_detections, latest_fps, latest_frame_time

    if cap is None or not cap.isOpened():
        open_camera(camera_index)

    while True:
        with cap_lock:
            if cap is None or not cap.isOpened():
                time.sleep(0.5)
                continue

            success, frame = cap.read()

        if not success:
            time.sleep(0.1)
            continue

        detections = []

        # YOLOv8 detection
        # For low-end laptop, change imgsz=416.
        # For better accuracy, use imgsz=640.
        results = model.predict(frame, imgsz=640, conf=0.45, verbose=False)

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                label = model.names[class_id]
                xyxy = box.xyxy[0].tolist()

                detections.append({
                    "label": label,
                    "confidence": round(confidence, 2)
                })

                draw_detection_box(frame, xyxy, label, confidence)

        # Keep unique objects with highest confidence
        unique = {}
        for item in detections:
            label = item["label"]
            if label not in unique or item["confidence"] > unique[label]["confidence"]:
                unique[label] = item

        latest_detections = list(unique.values())

        now = time.time()
        dt = now - latest_frame_time
        if dt > 0:
            latest_fps = round(1.0 / dt, 1)
        latest_frame_time = now

        cv2.putText(
            frame,
            f"FPS: {latest_fps}",
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        ret, buffer = cv2.imencode(".jpg", frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/detections")
def detections():
    return jsonify({
        "detections": latest_detections,
        "fps": latest_fps,
        "camera_index": camera_index
    })


@app.route("/set_camera", methods=["POST"])
def set_camera():
    data = request.get_json(force=True)
    index = int(data.get("camera_index", 0))
    ok = open_camera(index)

    return jsonify({
        "success": ok,
        "camera_index": index,
        "message": "Camera changed successfully" if ok else "Camera not found"
    })


@app.route("/health")
def health():
    return jsonify({"status": "running"})


if __name__ == "__main__":
    print("Starting YOLOv8 Flask Object Detection...")
    print("Model:", MODEL_PATH)
    print("Open: http://127.0.0.1:5000")
    print("For mobile: http://YOUR-LAPTOP-IP:5000")

    open_camera(0)

    app.run(host="0.0.0.0", port=5000, debug=False)

