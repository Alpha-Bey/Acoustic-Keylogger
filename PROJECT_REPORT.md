# SonicKey: Acoustic response of keyboard impacts

**Applied Physics project**  
**Research question:** How can the sound produced by a deliberate key impact be represented with measurable acoustic features, and how can those features be used to demonstrate classification?

## Abstract

SonicKey is an Applied Physics experiment in impact acoustics and digital signal analysis. A key press produces a short mechanical vibration that couples into the surrounding structure and air. A microphone records the resulting pressure variation as a sampled signal. SonicKey visualizes the waveform and frequency content, calculates period, wavelength, RMS amplitude, relative energy, sound level in dBFS, and spectral centroid, and demonstrates a nearest-frequency prediction on generated audio. A separate experiment mode supports calibration and blind testing on an actual keyboard. Synthetic prediction results are explicitly separated from physical measurements so that a reliable simulation cannot be mistaken for measured keyboard accuracy.

## Physics background

A brief impact excites a transient response rather than a sustained pure tone. The measured waveform is a superposition of frequency components whose amplitudes change as the sound decays. Digital sampling represents the microphone waveform as discrete values `x[n]` at sampling rate `f_s`. A windowed discrete Fourier transform estimates its frequency content:

`X[k] = Σ x[n] w[n] exp(−j 2πkn/N)`

The frequency spacing for an `N`-sample transform is `Δf = f_s/N`. For a component at frequency `f`, its period is `T = 1/f`. The approximate speed of sound in air at temperature `θ` is `v = 331.3 + 0.606θ` m/s, giving wavelength `λ = v/f`.

For a digital signal, `RMS = sqrt(Σx[n]²/N)`. SonicKey reports `20 log10(RMS/1 FS)` in dBFS, where FS means digital full scale. This is not a calibrated sound-pressure level. Similarly, `Σx[n]²/f_s` is a relative digital quantity in FS²·s, not energy in joules.

## Method and software

The browser simulation synthesizes decaying, noisy waveforms with assigned resonant frequencies. It generates five references for each of 106 labels and predicts the nearest class by absolute difference between dominant frequency and the class reference mean. The blind workflow hides the assigned label until the presenter reveals it. The analyzed waveform is also available through an audio player and as a 16 kHz mono PCM WAV download. The screen plots the exact signal used in the simulated prediction.

For the physical experiment, users choose keys present on their own keyboard and record at least five deliberate, isolated reference presses per class. A new recording is analyzed using spectral-band energies measured over four time windows. A feature-selected Random Forest produces the main prediction; the nearest-reference method provides a baseline. The experiment can record actual labels after prediction, then reports accuracy, macro-average recall, class coverage, a confusion matrix, and a 95% Wilson interval. Calibration recordings are not scored as test trials.

### Hosted browser calibration mode

The static cloud edition includes a parallel calibration workflow that runs fully in the browser. It offers laptop, full-size, quick-classroom, and custom layouts. It extracts 96 root-normalized band-energy features from a single microphone clip; after five references are available for every selected class, a balanced 61-tree forest selects features and a second balanced 101-tree forest predicts the class. The forest is frozen after the first blind recording so test results are not mixed with changing calibration. Users reveal the actual key after prediction; the page reports vote share as a model score, a confusion matrix, trial accuracy, a Wilson interval, and CSV export. This browser implementation is an educational counterpart to the Python/Streamlit experiment; its classifier training details are not claimed as an exact software reproduction of the Python feature-selection pipeline.

## Case study: Jurczak & Kołodziej (2021)

Jurczak and Kołodziej investigated whether short sounds from individual mechanical-keyboard operations could be classified from acoustic features. Their experiment recorded five keys—**A, M, P, Backspace, and Space**—and used 200 recordings in total, with 40 recordings per key. Each recording was represented by 30 signal features, including energy, zero-crossing rate, Mel-frequency cepstral coefficients (MFCCs), spectral centroid, spectral roll-off, spectral flux, and pitch.

### Evaluation and findings

The authors describe a random 80/20 train–test split: 160 clips for training and 40 for testing. On the reported test set, Random Forest with feature selection classified **39 of 40 clips correctly (97.5%)**. The single error was a P recording classified as M. The per-key results in that test-set confusion matrix were:

| Actual key | Correct / test clips | Error |
|---|---:|---|
| A | 9 / 9 | — |
| Backspace | 4 / 4 | — |
| M | 12 / 12 | — |
| P | 8 / 9 | One P classified as M |
| Space | 6 / 6 | — |

The paper also reports mean accuracy across ten trials for several classifiers. Those averages are a separate result from the single 40-clip split above:

| Classifier | Mean accuracy across 10 trials |
|---|---:|
| Decision Tree | 89% |
| Random Forest | 95% |
| Random Forest with best feature selection | 97% |
| Neural network | 88% |
| Neural network with feature selection | 89% |

The experiment highlights that the recording setup matters: shifting the recorder between reference and evaluation recordings introduced errors. The authors also explored playback interference, under which the tested classifiers did not exceed 20% accuracy. This is a useful reminder that background sound and microphone placement can change the measured signature of a key press.

### Relevance to SonicKey

This paper is a relevant example of the same general Applied Physics pipeline used in SonicKey: record an impact sound, represent its transient signal with measurable features, and evaluate a classifier on labeled recordings. It also supports SonicKey's use of calibration recordings and blind trials, and its emphasis on reporting the test count and confusion matrix.

The numerical results are **not a SonicKey result**. The published experiment covered five keys, one mechanical-keyboard setup, and a 40-recording test split; SonicKey's generated demonstration uses synthetic signals and a different classification method. Its simulated prediction success therefore cannot be compared directly with the paper's measured accuracy or used to predict performance on another keyboard. A fair comparison would require new, labeled recordings and a blind evaluation under a documented keyboard, room, and microphone setup.

**Source:** Jurczak, M. & Kołodziej, M. (2021). “Analysis of the Sound for Recognition of Keyboard Operations.” *Conference on PhD Research in Microelectronics and Electronics (PRIME) / CPEE proceedings*. [DOI: 10.1109/CPEE54040.2021.9585286](https://doi.org/10.1109/CPEE54040.2021.9585286) · [Proceedings PDF](https://cpee2021.zcu.cz/wp-content/uploads/2021/09/CPEE___sborn_k_2021-2.pdf#page=40)

## Results that can be claimed

The simulation demonstrates a complete chain from generated transient audio to a ranked frequency-based class prediction. Its generated classes were designed to be separable, so success shows that the implemented calculation works on the model's own assumptions. It does not establish recognition accuracy for a real keyboard.

Physical performance is intentionally left to fresh blind trials on the presenting device. No real-key result is included in this package because no physical test session was conducted for this release. If a classroom test is run, report the number of trials, keys covered, correct predictions, confusion matrix, and interval; retain incorrect predictions in the result.

## Limitations

- Synthetic resonances are assigned parameters, not measured properties of physical keys.
- Real recordings can vary with keyboard construction, room acoustics, microphone response and position, press force, and background noise.
- A small number of trials gives a wide uncertainty interval and may not represent all keys.
- Microphone amplitude is not calibrated pressure, so absolute SPL and acoustic energy cannot be inferred.
- The cited literature benchmark concerns a controlled published study; it is not a guaranteed or directly comparable SonicKey result.

## Conclusion

SonicKey records and analyzes transient sound, displays its spectral structure, and compares measured features with reference recordings. The generated signal model supports a repeatable demonstration of the analysis method. Claims about physical-key classification require fresh blind recordings from the tested keyboard and recording setup.

## Reference

Jurczak, M. & Kołodziej, M. (2021). “Analysis of the Sound for Recognition of Keyboard Operations.” *Conference on PhD Research in Microelectronics and Electronics (PRIME)* / CPEE proceedings. [https://doi.org/10.1109/CPEE54040.2021.9585286](https://doi.org/10.1109/CPEE54040.2021.9585286)
