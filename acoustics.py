"""Single-impact acoustic measurements for a configurable, opt-in classroom experiment."""
import io
import math
import numpy as np
from scipy.io import wavfile
from scipy import signal

from key_layout import ALL_KEYS as KEYS
FS = 16000
BANDS = np.geomspace(120, 7600, 25)


def analyze(wav, temperature=20):
    fs, x = wavfile.read(io.BytesIO(wav))
    if np.issubdtype(x.dtype, np.unsignedinteger):
        mid = (np.iinfo(x.dtype).max + 1) / 2
        x = (x.astype(float) - mid) / mid
    elif np.issubdtype(x.dtype, np.signedinteger):
        x = x.astype(float) / abs(np.iinfo(x.dtype).min)
    else:
        x = x.astype(float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if not np.all(np.isfinite(x)) or len(x) < fs * .25:
        raise ValueError('Record at least a quarter second of valid audio.')
    if len(x) > fs * 8:
        raise ValueError('Keep each recording shorter than eight seconds.')
    g = math.gcd(int(fs), FS)
    x = signal.resample_poly(x, FS//g, int(fs)//g)
    x = x - np.mean(x)
    y = signal.sosfiltfilt(signal.butter(3, [120, 7600], btype='bandpass', fs=FS, output='sos'), x)
    env = np.sqrt(np.maximum(signal.fftconvolve(y*y, np.ones(80)/80, mode='same'), 0))
    # Reject start/stop artifacts at the very edges of a deliberate clip.
    guard = int(.12 * FS)
    if len(y) <= 2*guard:
        raise ValueError('Record a longer clip with a pause on either side of the impact.')
    anchor = int(np.argmax(env[guard:-guard])) + guard
    noise = float(np.median(env))
    snr = 20*np.log10(max(env[anchor], 1e-12)/max(noise, 1e-12))
    if env[anchor] < 1e-5 or snr < 7:
        raise ValueError('No clear isolated impact. Record again in a quiet room, pressing one key.')
    start = anchor - int(.025*FS)
    length = int(.18*FS)
    raw = np.pad(x, (max(0,-start), max(0,start+length-len(x))))[max(0,start):max(0,start)+length]
    event = np.pad(y, (max(0,-start), max(0,start+length-len(y))))[max(0,start):max(0,start)+length]
    # Power spectra for successive time windows describe resonance and decay.
    features = []
    for block in (event, event[:960], event[960:1920], event[1920:]):
        p = np.abs(np.fft.rfft(block*np.hanning(len(block)), n=4096))**2
        f = np.fft.rfftfreq(4096, 1/FS)
        band = np.array([p[(f>=lo)&(f<hi)].sum() for lo,hi in zip(BANDS[:-1],BANDS[1:])])
        features.extend(np.sqrt(band / max(band.sum(), 1e-20)))
    feat = np.array(features)
    n = len(event); w = np.hanning(n)
    f = np.fft.rfftfreq(n, 1/FS)
    mag = 2*np.abs(np.fft.rfft(event*w))/w.sum()
    power = mag**2
    dom = float(f[np.argmax(power[1:])+1]); centroid = float(np.dot(f,power)/max(power.sum(),1e-20))
    rms = float(np.sqrt(np.mean(raw**2))); peak = float(np.max(np.abs(raw)))
    speed = 331.3+.606*temperature
    return dict(feature=feat, raw=raw, event=event, full=x, start=start, anchor=anchor, fs=FS, original_fs=fs, f=f, mag=mag, dom=dom, centroid=centroid, rms=rms, peak=peak, speed=speed, wavelength=speed/dom, period=1/dom, energy=float(np.sum(raw**2)/FS), level=20*np.log10(max(rms,1e-12)), snr=snr, noise=noise, n=n, temperature=temperature)


def predict(feature, refs):
    keys = tuple(refs)
    if len(keys) < 2 or any(len(refs[k]) < 1 for k in keys):
        raise ValueError('Calibrate every test key first.')
    # Root-normalized spectral energies: lower Euclidean distance = closer match.
    # Average the three nearest examples per class to reduce sensitivity to outliers.
    distances = {}
    for key in keys:
        ds = np.sort(np.linalg.norm(np.asarray(refs[key])-feature, axis=1))
        distances[key] = float(np.mean(ds[:min(3,len(ds))]))
    ordered = sorted(distances, key=distances.get)
    margin = (distances[ordered[1]]-distances[ordered[0]]) / max(distances[ordered[1]],1e-12)
    return ordered[0], distances, float(margin)
