"""
AI / Computer Vision service.

Responsibilities:
  * Detect faces and extract 128-d embeddings from raw image bytes
    (dlib ResNet model via the `face_recognition` library).
  * Compare a probe embedding against a gallery of stored embeddings
    using Euclidean distance (what `face_recognition` is calibrated for)
    and expose a normalized cosine-similarity-style confidence score.
  * Provide a lightweight, dependency-free liveness/quality heuristic
    (blur + face-size checks) to cut down on trivial photo-spoofing.

All CPU-bound calls (`face_recognition.*`) are synchronous; callers should
invoke them via `asyncio.to_thread` from async route handlers so the event
loop is never blocked.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Optional

import cv2
import face_recognition
import numpy as np
from PIL import Image

# Euclidean distance threshold below which two faces are considered a match.
# face_recognition's model is tuned so that ~0.6 is the standard cutoff;
# we use a slightly stricter 0.5 as requested for higher-precision attendance.
MATCH_DISTANCE_THRESHOLD = 0.5

# Minimum Laplacian variance to consider an image "sharp enough" (anti-blur /
# printed-photo heuristic). Very low variance usually means a flat, blurry,
# or low-detail image (e.g. a photo of a photo, or a screen glare).
MIN_SHARPNESS_VARIANCE = 40.0

# Minimum face bounding-box height, as a fraction of image height, required
# for a usable enrollment/verification frame.
MIN_FACE_SIZE_RATIO = 0.15


@dataclass
class FaceExtractionResult:
    success: bool
    embedding: Optional[list[float]] = None
    error: Optional[str] = None
    quality_warning: Optional[str] = None


def _bytes_to_bgr_array(image_bytes: bytes) -> np.ndarray:
    """Decode raw image bytes (jpg/png/webcam capture) into an OpenCV BGR array."""
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    rgb = np.array(image)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return bgr


def _sharpness_score(gray: np.ndarray) -> float:
    """Variance of the Laplacian — a simple, fast blur / spoof-quality proxy."""
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check_liveness_heuristic(image_bytes: bytes, face_box: tuple[int, int, int, int]) -> Optional[str]:
    """
    Lightweight, single-frame anti-spoof heuristic.

    Returns a human-readable warning string if the frame looks suspicious
    (too blurry, or the face is too small / far away to trust), else None.
    This is NOT a substitute for a dedicated liveness model — for stronger
    guarantees, require multi-frame validation (see `verify_multi_frame`)
    or challenge-response (blink / head-turn) at the frontend.
    """
    bgr = _bytes_to_bgr_array(image_bytes)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    if _sharpness_score(gray) < MIN_SHARPNESS_VARIANCE:
        return "Image appears too blurry or flat — possible low-quality capture or spoof attempt."

    top, right, bottom, left = face_box
    face_height = bottom - top
    if face_height / bgr.shape[0] < MIN_FACE_SIZE_RATIO:
        return "Face is too small in frame — move closer to the camera."

    return None


def extract_face_encoding(image_bytes: bytes, run_liveness_check: bool = True) -> FaceExtractionResult:
    """
    Detect the primary face in an image and return its 128-d embedding.

    If multiple faces are detected, the largest (closest) face is used.
    """
    try:
        bgr = _bytes_to_bgr_array(image_bytes)
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    except Exception as exc:  # noqa: BLE001
        return FaceExtractionResult(success=False, error=f"Could not decode image: {exc}")

    face_locations = face_recognition.face_locations(rgb, model="hog")
    if not face_locations:
        return FaceExtractionResult(success=False, error="No face detected in the frame.")

    # Pick the largest bounding box (closest / most prominent face)
    face_locations.sort(key=lambda box: (box[2] - box[0]) * (box[1] - box[3]), reverse=True)
    primary_box = face_locations[0]

    quality_warning = None
    if run_liveness_check:
        quality_warning = check_liveness_heuristic(image_bytes, primary_box)

    encodings = face_recognition.face_encodings(rgb, known_face_locations=[primary_box])
    if not encodings:
        return FaceExtractionResult(success=False, error="Face detected but embedding extraction failed.")

    return FaceExtractionResult(
        success=True,
        embedding=encodings[0].tolist(),
        quality_warning=quality_warning,
    )


def euclidean_distance(a: list[float], b: list[float]) -> float:
    return float(np.linalg.norm(np.array(a) - np.array(b)))


def distance_to_confidence(distance: float) -> float:
    """
    Map an Euclidean distance in [0, ~1.2] to an intuitive 0-100% confidence
    score, where 0 distance -> 100% and distance >= threshold*2 -> ~0%.
    """
    confidence = max(0.0, 1.0 - (distance / (MATCH_DISTANCE_THRESHOLD * 2)))
    return round(confidence * 100, 2)


@dataclass
class MatchResult:
    matched: bool
    student_id: Optional[str] = None
    distance: Optional[float] = None
    confidence_score: Optional[float] = None


def find_best_match(
    probe_embedding: list[float],
    gallery: list[tuple[str, list[float]]],
) -> MatchResult:
    """
    Compare a probe embedding against a gallery of (student_id, embedding)
    pairs and return the closest match if it's within the distance threshold.
    """
    if not gallery:
        return MatchResult(matched=False)

    best_student_id = None
    best_distance = float("inf")

    for student_id, known_embedding in gallery:
        dist = euclidean_distance(probe_embedding, known_embedding)
        if dist < best_distance:
            best_distance = dist
            best_student_id = student_id

    if best_distance <= MATCH_DISTANCE_THRESHOLD:
        return MatchResult(
            matched=True,
            student_id=best_student_id,
            distance=best_distance,
            confidence_score=distance_to_confidence(best_distance),
        )

    return MatchResult(matched=False, distance=best_distance)


def verify_multi_frame(embeddings: list[list[float]], max_variance: float = 0.35) -> bool:
    """
    Optional stronger liveness/consistency check: given several embeddings
    captured a few hundred ms apart from the *same* live subject, verify
    they're mutually consistent (guards against e.g. swapping a photo mid
    stream). Returns True if all pairwise distances are within `max_variance`.
    """
    if len(embeddings) < 2:
        return True
    for i in range(len(embeddings)):
        for j in range(i + 1, len(embeddings)):
            if euclidean_distance(embeddings[i], embeddings[j]) > max_variance:
                return False
    return True
