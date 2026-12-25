"""Offline face detection, matching and local storage."""
import sqlite3
from datetime import datetime
import cv2
import numpy as np

LIMIT = 48  # Lower distance is stricter. This is not a probability.
SAMPLES = 20
VOTES = 5


class Detector:
    def __init__(self):
        self.model = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        if self.model.empty():
            raise RuntimeError("Missing OpenCV face detector. Reinstall dependencies.")

    def read(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        boxes = self.model.detectMultiScale(gray, 1.15, 6, minSize=(65, 65))
        if len(boxes) != 1:
            return None, "One person at a time" if len(boxes) else "Look at the camera"
        x, y, w, h = boxes[0]
        crop = gray[y:y+h, x:x+w]
        cv2.rectangle(frame, (x, y), (x+w, y+h), (170, 235, 50), 2)
        if w < 105:
            return None, "Move closer"
        if not 42 < crop.mean() < 223:
            return None, "Adjust the lighting"
        small = cv2.resize(crop, (128, 128), interpolation=cv2.INTER_AREA)
        if cv2.Laplacian(small, cv2.CV_64F).var() < 30:
            return None, "Hold still for a sharper image"
        return cv2.equalizeHist(small), "Face detected"


class Registry:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS faces(name TEXT, sample BLOB);
        CREATE TABLE IF NOT EXISTS events(stamp TEXT, name TEXT, result TEXT);
        """)
        self.train()

    def train(self):
        self.names, images, labels = [], [], []
        for name, blob in self.db.execute("SELECT name,sample FROM faces ORDER BY name"):
            if not self.names or self.names[-1] != name:
                self.names.append(name)
            images.append(np.frombuffer(blob, dtype=np.uint8).reshape(128, 128))
            labels.append(len(self.names)-1)
        self.model = cv2.face.LBPHFaceRecognizer_create()
        if images:
            self.model.train(images, np.array(labels, dtype=np.int32))

    def register(self, name, samples):
        name = name.strip()
        if not name or len(name)>40 or any(name.casefold()==n.casefold() for n in self.names):
            raise ValueError("Use a unique name of 1 to 40 characters.")
        if len(samples) != SAMPLES:
            raise ValueError("Incomplete registration")
        with self.db:
            self.db.executemany("INSERT INTO faces VALUES (?,?)",
                                [(name, s.tobytes()) for s in samples])
        self.train()

    def match(self, sample):
        if self.names:
            label, distance = self.model.predict(sample)
            if 0 <= label < len(self.names) and distance <= LIMIT:
                return self.names[label]
        return None

    def remove(self, name):
        with self.db:
            self.db.execute("DELETE FROM faces WHERE name=?", (name,))
            self.db.execute("DELETE FROM events WHERE name=?", (name,))
        self.train()

    def log(self, name):
        with self.db:
            self.db.execute("INSERT INTO events VALUES (?,?,?)",
                            (datetime.now().isoformat(' ', 'seconds'), name,
                             "Granted" if name else "Denied"))

    def history(self):
        return self.db.execute("SELECT * FROM events ORDER BY rowid DESC").fetchall()

    def clear(self):
        with self.db:
            self.db.execute("DELETE FROM events")


class Scan:
    def __init__(self):
        self.reset()

    def reset(self):
        self.count = 0
        self.last = None

    def vote(self, name):
        self.count = self.count + 1 if self.last == name else 1
        self.last = name
        return self.count >= VOTES
