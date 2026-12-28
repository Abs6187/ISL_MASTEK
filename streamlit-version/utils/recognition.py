"""Share read-only classifiers and keep hand tracking local to each stream."""
import pickle
from pathlib import Path

import cv2
import mediapipe as mp
import streamlit as st

MODELS = Path(__file__).resolve().parents[1] / "assets" / "models"


@st.cache_resource
def classifier(filename):
    with (MODELS / filename).open("rb") as source:
        return pickle.load(source)["model"]


@st.cache_resource
def advanced_classifier():
    import tensorflow as tf
    return tf.keras.models.load_model(MODELS / "sign_language_recognition.h5", compile=False)


def create_tracker():
    vision = mp.tasks.vision
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODELS / "hand_landmarker.task")),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    return vision.HandLandmarker.create_from_options(options)


def extract_features(image, hands):
    """Draw the skeleton and return relative x/y pairs in classifier order."""
    height, width = image.shape[:2]
    features = []
    for hand in hands:
        left = min(point.x for point in hand)
        top = min(point.y for point in hand)
        pixels = []
        for point in hand:
            features.extend((point.x - left, point.y - top))
            pixels.append((int(point.x * width), int(point.y * height)))
        for edge in mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS:
            cv2.line(image, pixels[edge.start], pixels[edge.end], (220, 220, 220), 2)
        for pixel in pixels:
            cv2.circle(image, pixel, 3, (0, 80, 255), -1)
    return features
