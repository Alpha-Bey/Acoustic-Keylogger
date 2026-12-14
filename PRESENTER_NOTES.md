# Presenter notes — SonicKey v8 (about 5 minutes)

## Before class

- Start the app with the command in `README.md` and open Instant simulation.
- Check the speakers and use a moderate volume; the simulated clips are intentionally brief.
- Have `PRESENTATION.html` ready in full-screen mode. `→` advances and `←` goes back.
- If showing the live experiment, get consent and record only deliberate single presses.

## Talk track

**Slide 1 — Question (30 sec).** “Can a sound carry information about the object that made it? I studied a key press as a short mechanical impact and built an interactive tool to follow the sound from vibration through prediction.”

**Slide 2 — Physics chain (45 sec).** “The impact excites vibrations. Those vibrations radiate sound, the microphone samples pressure variation, and a Fourier transform shows the frequency components. The signal is transient, so we also look at how it changes with time.”

**Slide 3 — Measured quantities (45 sec).** Point to the equations for `T = 1/f`, `λ = v/f`, and RMS. “These calculations use the microphone's digital signal. dBFS and relative energy are digital measurements, not calibrated sound pressure or joules.”

**Slide 4 — Simulation (45 sec).** “The demo creates a synthetic decaying resonance, analyzes it, and finds the nearest assigned frequency among 106 classes. These classes are deliberately distinct for teaching. This is a software demonstration, not a real-key accuracy result.”

**Slide 5 — Live demo (60 sec).** Click **Random blind sample**. Let the audience hear it using the player. Point to waveform and FFT. Ask for a guess, then reveal the actual label. Optionally download the WAV. “The audio and plot belong to this same generated sample.”

**Slide 6 — Real experiment (45 sec).** “For actual evidence, choose a keyboard layout, calibrate each physical key with five isolated presses, then move through blind prediction and results. Reveal the actual key only after prediction. We keep errors, show the confusion matrix, class coverage, and an uncertainty interval. Different devices and rooms can change the sound.”

**Slide 7 — Conclusion (30 sec).** “The project demonstrates applied acoustics and signal processing in an audible, inspectable form. The simulation makes a repeatable classroom demo; a physical accuracy claim requires fresh blind trials on the actual keyboard.”

## Likely questions

- **Does the simulation prove keys can be recognized?** It proves only that the frequency comparison works on synthetic classes designed with separated resonances. Real-key recognition requires physical data and blind evaluation.
- **What does wavelength mean here?** It is the wavelength in air of the dominant sound frequency, calculated from an approximate temperature-dependent sound speed.
- **Why does the app show dBFS?** The microphone samples are not pressure-calibrated. dBFS describes their level relative to digital full scale.
- **What would improve the experiment?** Record multiple devices and room conditions, balance trials across classes, use held-out sessions, and report confidence intervals and confusion patterns.
