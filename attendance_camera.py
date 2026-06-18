"""
attendance_camera.py — Real-time face recognition + attendance logging
"""

import cv2
import pickle
import numpy as np
import os
import insightface
from insightface.app import FaceAnalysis
from datetime import datetime
from database import init_db, log_attendance, log_unknown
from email_alert import send_unknown_alert

EMBEDDINGS_FILE  = "face_embeddings.pkl"
THRESHOLD        = 0.5
SNAPSHOTS_DIR    = "snapshots"
UNKNOWN_COOLDOWN = 60

COLOR_KNOWN   = (0, 200, 80)
COLOR_UNKNOWN = (0, 60, 220)
COLOR_LOGGED  = (255, 165, 0)


def cosine_similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def load_embeddings():
    try:
        with open(EMBEDDINGS_FILE, "rb") as f:
            data = pickle.load(f)
        print(f"[INFO] Loaded {len(data['names'])} registered face(s).")
        return data["embeddings"], data["names"]
    except FileNotFoundError:
        print("[WARN] No embeddings found. Run register_faces.py first.")
        return [], []


def draw_label(frame, text, pos, color):
    x, y = pos
    (w, h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.65, 2)
    cv2.rectangle(frame, (x, y - h - 10), (x + w + 8, y + 4), (20, 20, 20), -1)
    cv2.putText(frame, text, (x + 4, y), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)


def open_camera():
    # Try different backends for Windows
    backends = [
        (0, cv2.CAP_DSHOW),
        (0, cv2.CAP_MSMF),
        (0, cv2.CAP_ANY),
        (1, cv2.CAP_DSHOW),
        (1, cv2.CAP_ANY),
    ]
    for index, backend in backends:
        cap = cv2.VideoCapture(index, backend)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                print(f"[INFO] Camera opened with index={index} backend={backend}")
                return cap
            cap.release()
    return None


def run():
    init_db()
    os.makedirs(SNAPSHOTS_DIR, exist_ok=True)

    known_embeddings, known_names = load_embeddings()

    app = FaceAnalysis(providers=["CPUExecutionProvider"])
    app.prepare(ctx_id=0, det_size=(640, 640))

    cap = open_camera()
    if cap is None:
        print("[ERROR] Cannot open webcam. Make sure no other app is using it.")
        return

    print("[INFO] Webcam started. Press Q to quit, S to screenshot.")

    last_unknown_alert = 0
    logged_today = set()

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            print("[WARN] Failed to grab frame, retrying...")
            continue

        faces = app.get(frame)

        for face in faces:
            bbox = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox

            name  = "Unknown"
            color = COLOR_UNKNOWN

            if known_embeddings:
                sims     = [cosine_similarity(face.normed_embedding, e)
                            for e in known_embeddings]
                best_idx = int(np.argmax(sims))

                if sims[best_idx] >= THRESHOLD:
                    name  = known_names[best_idx]
                    color = COLOR_KNOWN

                    newly_logged = log_attendance(name)
                    if newly_logged:
                        logged_today.add(name)
                        color = COLOR_LOGGED
                        print(f"[ATTENDANCE] {name} marked Present at "
                              f"{datetime.now().strftime('%H:%M:%S')}")

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            draw_label(frame, name, (x1, y2 + 20), color)

            if name == "Unknown":
                now_ts = datetime.now().timestamp()
                if now_ts - last_unknown_alert > UNKNOWN_COOLDOWN:
                    snap_path = os.path.join(
                        SNAPSHOTS_DIR,
                        f"unknown_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    )
                    cv2.imwrite(snap_path, frame)
                    log_unknown(snap_path)
                    send_unknown_alert(snap_path)
                    last_unknown_alert = now_ts

        info = f"Faces: {len(faces)}  |  Logged today: {len(logged_today)}"
        cv2.putText(frame, info, (10, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)

        cv2.imshow("Attendance System — OutriX AI Internship", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("s"):
            ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(SNAPSHOTS_DIR, f"screenshot_{ts}.jpg")
            cv2.imwrite(path, frame)
            print(f"[INFO] Screenshot saved → {path}")

    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Session ended.")


if __name__ == "__main__":
    run()
