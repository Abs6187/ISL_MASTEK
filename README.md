# ISL Studio · Indian Sign Language practice

[Open the translator](https://isl-mastek.streamlit.app/) · [Play the web game](https://isl-mastek.onrender.com/) · [Watch the project demo](https://youtu.be/TAf5Z4fR3uI) · [View the walkthrough](docs/walkthrough.mp4)

Practice fingerspelling and numbers in both directions. Look up a gesture from a letter or digit, or show a sign to your camera for a prediction and spoken feedback. The models recognize individual characters. They cannot interpret continuous signing or sentence grammar.

| [Open the translator](https://isl-mastek.streamlit.app/) | [Play the web game](https://isl-mastek.onrender.com/) | [Watch the project demo](https://youtu.be/TAf5Z4fR3uI) | [View the walkthrough](docs/walkthrough.mp4) |
| :---: | :---: | :---: | :---: |
| [![ISL Studio translator preview](docs/screenshots/home.jpg)](https://isl-mastek.streamlit.app/) | [![Signify web game preview](docs/screenshots/game.jpg)](https://isl-mastek.onrender.com/) | [![Project demo video preview](docs/screenshots/demo.jpg)](https://youtu.be/TAf5Z4fR3uI) | [![UI walkthrough preview](docs/walkthrough.gif)](docs/walkthrough.mp4) |

## Try it in a minute

1. Open [Text to sign](https://isl-mastek.streamlit.app/Text_to_Sign_Translation). Enter **A** and select **Generate Sign**. Repeat with **5**. No camera is needed.
2. Select a pronunciation language and choose **Play pronunciation**. Audio requires an internet connection.
3. Open [Camera test](https://isl-mastek.streamlit.app/Camera_Test), select **Start**, and allow camera access. Stop the test before switching pages.
4. Choose [Recognize letters](https://isl-mastek.streamlit.app/Sign_Alphabet_Recognition) or [Recognize numbers](https://isl-mastek.streamlit.app/Sign_Number_Recognition). Keep your hands fully visible against a plain background. Hold a pose steady while the model estimates the character.

## Demos and screenshots

The [original YouTube demo](https://youtu.be/TAf5Z4fR3uI) introduces the project. The [silent screenshot walkthrough](docs/walkthrough.mp4) (animated preview above via [walkthrough.gif](docs/walkthrough.gif)) shows the updated interface, two lookups, speech controls, camera setup, and web game.

| Look up the letter A | Look up the digit 5 |
| --- | --- |
| ![Two hands forming A](docs/screenshots/letter.jpg) | ![Hand sign for 5](docs/screenshots/digit.jpg) |
| [Speech to sign](https://isl-mastek.streamlit.app/Speech_to_Sign_Translation) | [Camera recognition](https://isl-mastek.streamlit.app/Sign_Alphabet_Recognition) |
| ![Speech and manual input](docs/screenshots/speech.jpg) | ![Camera controls before starting](docs/screenshots/camera.jpg) |

## Run locally

Use Python 3.13 in a clean environment. From the repository root, run

```bash
python -m venv .venv
# macOS or Linux
source .venv/bin/activate
# Windows PowerShell users should use .\.venv\Scripts\Activate.ps1 instead
python -m pip install -r requirements.txt
python -m pip check
python -m streamlit run streamlit-version/Home.py
```

Open [localhost:8501](http://localhost:8501). To start the [Flask game](web_game_version/) in another terminal, activate the same environment and run `python web_game_version/server.py`. Visit [localhost:5000](http://127.0.0.1:5000/). The game exposes `GET /healthz` and `POST /predict`, which accepts an image data URL in the JSON field `image` and an optional `category` of `general` or `math`.

## Deployment and troubleshooting

- **Streamlit Community Cloud** — select `main`, `streamlit-version/Home.py` and Python 3.13. Use the root [requirements](requirements.txt) and [Linux packages](packages.txt). Reboot after changing the environment. If startup fails, inspect the first installation or import error in the app logs.
- **Models** — [MediaPipe Tasks](streamlit-version/utils/recognition.py) tracks 21 landmarks per hand. The [bundled classifiers](streamlit-version/assets/models/) use 42 or 84 coordinates. Keep scikit-learn at 1.6.0 to match the saved models. Standard mode does not require TensorFlow.
- **Headless Linux** — the camera and microphone belong to the browser. Avoid installing server-side PortAudio or PyAudio for this app. On hosts without a running PulseAudio server, PortAudio can fail during MediaPipe import.
- **Camera** — use HTTPS or localhost and close other apps using the camera. WebRTC sends frames to the app server for processing. Restricted networks may need a TURN relay.
- **Speech** — try Chrome or Edge and allow microphone access. Say “letter A” and confirm the detected letter in the input. If speech recognition is unavailable, enter the letter manually. Browser speech services and Google text-to-speech may process audio or text remotely.
- **Tests** — run `python -m pip install pytest` followed by `python -m pytest -q`. See [CI runs](https://github.com/Abs6187/ISL_MASTEK/actions) or [report a problem](https://github.com/Abs6187/ISL_MASTEK/issues/new).

## Project resources

[Source](https://github.com/Abs6187/ISL_MASTEK) · [Presentation](ISL_Deep_Learning_Translation.pptx) · [Project document](HII_ABHAYGUPTA_real.docx) · [Sign images](streamlit-version/assets/images/) · [Game dependencies](web_game_version/requirements-webgame.txt)

## Credits

This project was created for **Mastek DeepBlue Season 11** ([https://deepblue.co.in/](https://deepblue.co.in/)) to address the problem statement: **"Bridging Communication Gaps for the Hearing-Impaired in India"**.

**Team:** HII_1  
**Mentor:** Sucheta Ranade

### Team Members
*   **Abhay Gupta** - [LinkedIn](https://in.linkedin.com/in/abhay-gupta-197b17264)
*   **Bhumika Patel** - [LinkedIn](https://www.linkedin.com/in/bhumika-patel-ml/)
*   **Kripanshu Gupta** - [LinkedIn](https://in.linkedin.com/in/kripanshu-gupta-a66349261)
*   **Dipanshu Patel** - [LinkedIn](https://www.linkedin.com/in/dipanshu-patel-080513243/)
