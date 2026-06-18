"""
register_faces.py — Register known faces using InsightFace (ArcFace)
----------------------------------------------------------------------
Folder structure:
    known_faces/
        John/
            photo1.jpg
            photo2.jpg
        Alice/
            photo1.jpg

Saves embeddings to face_embeddings.pkl
"""

import os
import pickle
import numpy as np
import cv2
import insightface
from insightface.app import FaceAnalysis

KNOWN_FACES_DIR  = "known_faces"
EMBEDDINGS_FILE  = "face_embeddings.pkl"


def build_model():
    app = FaceAnalysis(providers=["CPUExecutionProvider"])
    app.prepare(ctx_id=0, det_size=(640, 640))
    return app


def register_faces():
    app = build_model()

    known_embeddings = []
    known_names      = []

    if not os.path.exists(KNOWN_FACES_DIR):
        os.makedirs(KNOWN_FACES_DIR)
        print(f"[INFO] Created '{KNOWN_FACES_DIR}/' — add person folders with photos inside.")
        return

    persons = [p for p in os.listdir(KNOWN_FACES_DIR)
               if os.path.isdir(os.path.join(KNOWN_FACES_DIR, p))]

    if not persons:
        print("[WARN] No person folders found. Add photos and re-run.")
        return

    for person in persons:
        folder = os.path.join(KNOWN_FACES_DIR, person)
        images = [f for f in os.listdir(folder)
                  if f.lower().endswith((".jpg", ".jpeg", ".png"))]

        print(f"\n[INFO] Registering: {person} ({len(images)} photo(s))")
        person_embeddings = []

        for img_file in images:
            img = cv2.imread(os.path.join(folder, img_file))
            if img is None:
                print(f"   ✘ Could not read {img_file}")
                continue

            faces = app.get(img)
            if faces:
                person_embeddings.append(faces[0].normed_embedding)
                print(f"   ✔ {img_file}")
            else:
                print(f"   ✘ No face found in {img_file} — skipped")

        if person_embeddings:
            avg_embedding = np.mean(person_embeddings, axis=0)
            known_embeddings.append(avg_embedding)
            known_names.append(person)

    with open(EMBEDDINGS_FILE, "wb") as f:
        pickle.dump({"embeddings": known_embeddings, "names": known_names}, f)

    print(f"\n[DONE] Registered {len(known_names)} person(s) → saved to '{EMBEDDINGS_FILE}'")


if __name__ == "__main__":
    register_faces()
