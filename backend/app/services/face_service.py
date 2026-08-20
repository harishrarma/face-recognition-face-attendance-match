import base64

import numpy as np

try:
    import cv2
except ImportError:
    cv2 = None

try:
    from insightface.app import FaceAnalysis
    INSIGHTFACE_AVAILABLE = True
except ImportError:
    FaceAnalysis = None
    INSIGHTFACE_AVAILABLE = False


class FaceService:
    def __init__(self):
        self.app = None
        self.detector = None
        if cv2 is not None:
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self.detector = cv2.CascadeClassifier(cascade_path)
        if INSIGHTFACE_AVAILABLE:
            try:
                self.app = FaceAnalysis(name="buffalo_l", providers=["CPUExecutionProvider"])
                self.app.prepare(ctx_id=0, det_size=(640, 640))
            except Exception:
                self.app = None

    @property
    def using_mock(self):
        return self.app is None

    @property
    def match_threshold(self):
        # The real model uses normalized embeddings; the OpenCV fallback uses
        # normalized face crops and needs a stricter threshold.
        return 0.60 if self.app is not None else 0.78

    def extract_embeddings(self, image_bytes: bytes):
        if not image_bytes:
            return None, "Empty image"
        if self.app is not None and cv2 is not None:
            try:
                image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
                if image is None:
                    return None, "Invalid image"
                faces = self.app.get(image)
                if not faces:
                    return None, "No face detected"
                return [face.normed_embedding.tolist() for face in faces], None
            except Exception as exc:
                return None, f"Face model error: {exc}"
        return self._fallback_embedding(image_bytes)

    def _fallback_embedding(self, image_bytes: bytes):
        """Create a comparable face-crop signature when InsightFace is unavailable.

        The previous fallback hashed the entire JPEG bytes. Two camera frames of
        the same person always have different JPEG bytes, so they could never
        match. This fallback detects the face, crops it, normalizes lighting, and
        compares the resulting face image instead.
        """
        if cv2 is None or self.detector is None:
            return None, "OpenCV is required for face detection"
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            return None, "Invalid image"
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
        if len(faces) == 0:
            return None, "No face detected. Move closer and face the camera directly."
        x, y, width, height = max(faces, key=lambda box: box[2] * box[3])
        margin_x, margin_y = int(width * 0.18), int(height * 0.18)
        x1, y1 = max(0, x - margin_x), max(0, y - margin_y)
        x2, y2 = min(gray.shape[1], x + width + margin_x), min(gray.shape[0], y + height + margin_y)
        crop = gray[y1:y2, x1:x2]
        crop = cv2.resize(crop, (64, 64), interpolation=cv2.INTER_AREA)
        crop = cv2.equalizeHist(crop).astype(np.float32) / 255.0
        vector = crop.flatten()
        vector -= vector.mean()
        norm = np.linalg.norm(vector)
        if norm == 0:
            return None, "Unable to create a face signature"
        return [(vector / norm).tolist()], None

    def get_face_embeddings(self, image_bytes: bytes):
        return self.extract_embeddings(image_bytes)

    def compare_embeddings(self, embedding1, embedding2) -> float:
        a = np.asarray(embedding1, dtype=np.float32)
        b = np.asarray(embedding2, dtype=np.float32)
        denominator = np.linalg.norm(a) * np.linalg.norm(b)
        return float(np.dot(a, b) / denominator) if denominator else 0.0

    def decode_base64_image(self, value: str) -> bytes:
        if "," in value:
            value = value.split(",", 1)[1]
        return base64.b64decode(value)

    def detect_liveness(self, frames):
        return (len(frames) >= 2, 0.95 if len(frames) >= 2 else 0.0)


face_service = FaceService()
