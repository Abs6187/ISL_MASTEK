"""Exercise the bundled model files with the deployed Tasks API."""
import sys
from pathlib import Path
import string

import mediapipe as mp
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "streamlit-version"))
from utils.recognition import classifier, create_tracker, extract_features
from utils.sign_images import sign_image


@pytest.mark.parametrize("name,width", [("1", 42), ("2", 84), ("num", 42)])
def test_classifier(name, width):
    model = classifier(f"mlp_model_{name}.p")
    assert model.n_features_in_ == width
    result = model.predict(np.zeros((1, width)))
    assert result.shape == (1,)
    assert result[0] in model.classes_


def test_blank_video():
    frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.zeros((240, 320, 3), np.uint8))
    with create_tracker() as tracker:
        for timestamp in (0, 33):
            assert not tracker.detect_for_video(frame, timestamp).hand_landmarks


def test_landmark_order():
    from types import SimpleNamespace
    hand = [SimpleNamespace(x=i/32, y=(20-i)/32) for i in range(21)]
    image = np.zeros((100, 100, 3), np.uint8)
    features = extract_features(image, [hand, hand])
    assert len(features) == 84
    assert features[:2] == [0, 20/32]
    assert features[:42] == features[42:]
    assert image.any()


def test_sign_assets():
    for letter in string.ascii_lowercase + string.digits:
        assert Path(sign_image(letter)).is_file()
    assert sign_image("AB") is None


@pytest.mark.parametrize("letter,width", [("A", 84), ("5", 42)])
def test_reference_pose(letter, width):
    frame = mp.Image.create_from_file(sign_image(letter))
    with create_tracker() as tracker:
        hands = tracker.detect_for_video(frame, 0).hand_landmarks
    features = extract_features(frame.numpy_view().copy(), hands)
    assert len(features) == width
    model = classifier("mlp_model_num.p" if letter.isdigit() else "mlp_model_2.p")
    probabilities = model.predict_proba([features])
    assert np.isclose(probabilities.sum(), 1)
