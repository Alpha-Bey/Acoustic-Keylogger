# SonicKey — Acoustic response of keyboard impacts

Applied Physics experiment on transient sound from keyboard impacts. SonicKey generates a signal model, analyzes microphone recordings, and supports calibrated blind classification.

## Start the interactive project

Requires Python 3.10 or later.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
```

Open `http://localhost:8501`.

### Demo modes

1. **Signal model** — Generates synthetic audio for 106 labeled classes, compares the sample's dominant frequency with five synthetic references per class, shows the top three nearest simulated classes, plots the signal and spectrum, and lets you play or download the exact analyzed WAV. Use **Random blind sample** and then **Reveal actual key** for a short classroom demo.
2. **Microphone measurements** — Measures a deliberate single impact and displays waveform, spectrum, spectrogram, and numerical physics substitutions. This mode does not guess the key.
3. **Calibrated key experiment** — Collect five or more single-press reference recordings per selected physical key; then make fresh blind predictions and score them only after revealing the actual key. Results include the confusion matrix and a 95% Wilson interval.

When launched on your own computer as shown above, audio is processed by that local app session. It does not read keyboard events or infer typed text. Make recordings only with consent and use deliberate single-key presses.

## Presentation materials

- `PRESENTATION.html` — seven-slide browser deck. Open it full-screen and use the arrow keys or buttons to navigate.
- `PRESENTER_NOTES.md` — suggested five-minute talk track and demo sequence.
- `PROJECT_REPORT.md` — project question, physics, method, limitations, and conclusion.
- `SonicKey_Applied_Physics_Report.docx` — formatted report with the physical model, signal-processing method, implementation paths, worked synthetic example, case study, and limits on claims.
- `audio_examples/` — three short standalone synthetic WAV examples with a provenance manifest.

## Run without Streamlit

Open `index.html` via a local web server:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Then open `http://localhost:8000`. The standalone page supports simulated audio playback/download, browser microphone physics, and a four-stage calibrated experiment. Choose Laptop, Full-size + optional keys, Quick classroom trial, or Custom; collect at least five physical references per selected key; run fresh blind predictions; reveal actual labels and review accuracy, uncertainty, class coverage, the confusion matrix, and CSV results. Browser calibration references and trial data are held for the current page session. Microphone access generally requires localhost or HTTPS.

## Interpretation and limitations

The synthetic class signatures are deliberately separated so the prediction can be demonstrated reliably. They are educational signals, not physical keyboard recordings; their accuracy does not measure real-key recognition. Real acoustic signatures may overlap and vary with keyboard, room, microphone position, and touch. Report only accuracy measured on fresh physical blind trials, along with the sample count and class coverage. The literature figure below is context, not a SonicKey result or guarantee.

Digital full-scale amplitude (FS) is not calibrated sound pressure. dBFS is not dB SPL. The displayed relative energy in FS²·s is not joules. The wavelength calculation applies to the dominant airborne sound component, not the mechanical key travel.

## Physics and research reference

The sound-speed approximation used is `v = 331.3 + 0.606 θ` m/s for air temperature `θ` in °C; wavelength is `λ = v/f` and period is `T = 1/f`. The app extracts root-normalized energy over 24 frequency bands in four short time windows for its physical-recording feature vector. Its research model uses feature selection and a Random Forest; a nearest-reference distance is also shown as a baseline.

The [case study in `PROJECT_REPORT.md`](PROJECT_REPORT.md#case-study-jurczak-kołodziej-2021) summarizes Jurczak & Kołodziej (2021): a five-key mechanical-keyboard experiment, its feature and classifier methods, its test-set results, and the limits of comparing those results with SonicKey's synthetic demonstration. [DOI: 10.1109/CPEE54040.2021.9585286](https://doi.org/10.1109/CPEE54040.2021.9585286).
