import io
import numpy as np
from scipy.io.wavfile import write
from acoustics import analyze, predict
from key_layout import ALL_KEYS, LAPTOP_KEYS
from research_model import train, infer, interval
rng=np.random.default_rng(42)
fs=16000
x=rng.normal(0,.0002,fs); t=np.arange(2000)/fs
x[6000:8000]+=.4*np.sin(2*np.pi*2400*t)*np.exp(-t*55)
b=io.BytesIO(); write(b,fs,(np.clip(x,-1,1)*32767).astype(np.int16)); m=analyze(b.getvalue())
assert abs(m['dom']-2400)<30
assert np.isclose(m['wavelength']*m['dom'],m['speed'])
assert m['n']==2880 and len(m['feature'])==96
assert len(ALL_KEYS)==len(set(ALL_KEYS)) and set('ABCDEFGHIJKLMNOPQRSTUVWXYZ').issubset(ALL_KEYS)
for labels in (('A','J','Space'), ALL_KEYS):
    # Artificial vectors verify that the model accepts every label. Not keyboard data.
    centers=rng.random((len(labels),96))
    refs={k:[c+rng.normal(0,.001,96) for _ in range(5)] for k,c in zip(labels,centers)}
    fitted=train(refs)
    assert set(fitted[1].classes_)==set(labels)
    for k,c in zip(labels,centers):
        best,scores,margin=infer(c,fitted)
        assert best in labels and len(scores)==len(labels) and np.isclose(sum(scores.values()),1)
        assert predict(c,refs)[0]==k
assert interval(39,40)[0]<.975<interval(39,40)[1]
print(f'PASS: waveform physics, {len(LAPTOP_KEYS)} laptop labels, {len(ALL_KEYS)} available physical labels, multiclass model interface, statistics.')
print('No real keyboard accuracy was measured.')
