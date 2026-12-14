import hashlib
from pathlib import Path
import streamlit.components.v1 as components
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
from acoustics import analyze, predict
from key_layout import LAPTOP_KEYS, ALL_KEYS
from research_model import train, infer, interval

st.set_page_config(page_title='SonicKey', page_icon='⚪', layout='wide')
st.markdown('''<style>.stApp{background:#000000;color:#f5f5f5} [data-testid="stMetric"]{background:#111111;padding:16px;border-radius:12px;border:1px solid #444444} [data-testid="stMetricValue"]{color:#ffffff} h1,h2,h3{color:#ffffff!important}</style>''',unsafe_allow_html=True)
st.title('SonicKey')
st.caption('Research benchmark: 97.5% reported in Jurczak & Kołodziej (2021). Project target: 97%. Neither is a measured result for this laptop.')
st.caption('Use only your own keyboard, deliberate single-key recordings and consenting participants.')
st.caption('APPLIED PHYSICS  /  ACOUSTIC KEY RECOGNITION  /  CONTROLLED SINGLE-IMPACT EXPERIMENT')
st.caption('Three workspaces: a synthetic signal model, microphone measurements, and a calibrated key experiment. Model-generated signals and physical recordings are reported separately.')
workspace=st.radio('Choose your demonstration', ['Instant simulation','Live microphone physics','Calibrated keyboard experiment'], horizontal=True, key='workspace')
if workspace == 'Instant simulation':
    st.info('Ready immediately: 106 synthetic key labels and 530 generated reference waveforms. Play and download each generated WAV, inspect its waveform and spectrum, then reveal the blind label. These are artificial sounds, not recordings of your laptop.')
    components.html((Path(__file__).parent/'simulation.html').read_text(encoding='utf-8'),height=2100,scrolling=True)
    st.stop()
if workspace == 'Live microphone physics':
    mode='physics'
    temp=st.slider('Air temperature (°C)',0,40,20,key='physics_temp')
    st.info('Record one deliberate key impact. No calibration is required. This mode measures sound and does not infer a physical key label.')
    audio=st.audio_input('Record a single impact',key='physics_audio',sample_rate=16000)
    if not audio: st.stop()
    try: m=analyze(audio.getvalue(),temp)
    except Exception as exc: st.warning(str(exc)); st.stop()
else:
    if 'refs' not in st.session_state: st.session_state.refs={}
    if 'seen' not in st.session_state: st.session_state.seen=set()
    if 'trials' not in st.session_state: st.session_state.trials=[]
    if 'cycle' not in st.session_state: st.session_state.cycle=0
    if 'fitted' not in st.session_state: st.session_state.fitted=None
    with st.sidebar:
        st.header('Keyboard layout')
        if not st.session_state.refs:
            profile=st.radio('Physical layout',['Laptop','Full-size + optional keys','Quick classroom trial','Custom'],index=2)
            defaults={'Laptop':LAPTOP_KEYS,'Full-size + optional keys':ALL_KEYS,'Quick classroom trial':('A','J','Space'),'Custom':()}
            selected=st.multiselect('Select only keys physically present',ALL_KEYS,default=list(defaults[profile]),key=f'layout-{profile}')
            st.caption('Physical keys only: Shift+A is not a separate key. Omit power and other system-action keys.')
            if st.button('Confirm experiment layout',disabled=len(selected)<2,type='primary'):
                st.session_state.refs={k:[] for k in selected}; st.rerun()
        else:
            st.write(f'{len(st.session_state.refs)} active physical key classes')
        refs=st.session_state.refs
        KEYS=tuple(refs)
        st.header('Calibration library')
        if KEYS:
            completed=sum(len(refs[k])>=5 for k in KEYS)
            st.metric('Calibrated keys',f'{completed}/{len(KEYS)}')
            st.progress(sum(min(5,len(refs[k])) for k in KEYS)/(5*len(KEYS)))
            st.caption(f'Minimum reference recordings: {5*len(KEYS)} for this layout.')
            with st.expander('Samples per key'):
                st.dataframe(pd.DataFrame({'Physical key':KEYS,'References':[len(refs[k]) for k in KEYS]}),hide_index=True)
        temp=st.slider('Air temperature (°C)',0,40,20)
        st.caption('Calibration is stored in this browser session only.')
        if st.checkbox('Confirm reset (clears references and trials)'):
            if st.button('Reset experiment'):
                st.session_state.refs={}; st.session_state.seen=set(); st.session_state.trials=[]; st.session_state.fitted=None; st.session_state.cycle+=1; st.rerun()
    mode=st.radio('Experiment stage',['1 · Calibrate','2 · Blind prediction','3 · Results','4 · Case study'],horizontal=True)
    ready=bool(KEYS) and all(len(refs[k])>=5 for k in KEYS)
    if not KEYS and not mode.startswith('4'):
        st.info('Confirm your physical keyboard layout in the sidebar to begin.'); st.stop()
    if mode.startswith('4'):
        st.header('Case study: Jurczak & Kołodziej (2021)')
        st.markdown('The authors reported 97.5% on a controlled mechanical-keyboard test using Random Forest with feature selection. Their published confusion matrix shows 39 correct predictions out of 40. Their ten-trial average for that method was 97%. SonicKey uses a configurable physical-key experiment on your laptop. It is not an exact replication, and the paper does not establish 97% accuracy across a full laptop layout.')
        st.markdown('[Conference proceedings, pp. 40–43 of PDF](https://cpee2021.zcu.cz/wp-content/uploads/2021/09/CPEE___sborn_k_2021-2.pdf#page=40) · [DOI](https://doi.org/10.1109/CPEE54040.2021.9585286)')
        st.write('Compare fresh test recordings against the trained references. Report errors as well as successes. A high result on a small sample does not establish generalization to other devices.')
        st.stop()
    if mode.startswith('3'):
        st.header('Measured prediction accuracy')
        trials=st.session_state.trials
        if not trials: st.info('Complete blind predictions and reveal the true key afterward to measure accuracy.')
        else:
            df=pd.DataFrame(trials)
            accuracy=float(df.correct.mean()); n=len(df); correct=int(df.correct.sum()); lo,hi=interval(correct,n)
            a,b,c=st.columns(3)
            a.metric('Blind test accuracy',f'{accuracy*100:.1f}%',f'{correct}/{n} correct')
            b.metric('Research benchmark','97.5%')
            c.metric('Project target','97.0%')
            st.progress(accuracy)
            st.write(f'95% Wilson interval: {lo*100:.1f}% – {hi*100:.1f}%.')
            coverage=df.actual.nunique()
            st.metric('Test coverage',f'{coverage}/{len(KEYS)} keys')
            st.write('Macro-average recall across tested keys:',f'{df.groupby("actual").correct.mean().mean()*100:.1f}%')
            if n<100 or coverage<len(KEYS):
                st.warning('Preliminary result. Complete at least 100 fresh trials with every selected key represented before comparing the result to the target.')
            else:
                st.caption('Target evaluation: '+('at or above target on these trials' if accuracy>=.97 else 'below target on these trials')+'. This is an observed result, not a guarantee.')
            st.write('V4 baseline on the same blind trials:',f"{df.baseline_correct.mean()*100:.1f}%")
            st.caption('All scored trials are included. Calibration recordings are excluded from evaluation.')
            st.dataframe(df,hide_index=True)
            st.write('Confusion matrix (actual × predicted)')
            st.dataframe(pd.crosstab(df.actual,df.predicted).reindex(index=KEYS,columns=KEYS,fill_value=0))
            st.download_button('Export trial results (CSV)',df.to_csv(index=False),'sonickey_trials.csv','text/csv')
        st.stop()
    if mode.startswith('1'):
        if st.session_state.trials:
            st.warning('The model is frozen after scoring begins. Reset the experiment to change calibration without mixing model versions.'); st.stop()
        label=st.selectbox('Known calibration key',KEYS,format_func=lambda k:f'{k} ({len(refs[k])} samples)')
        st.info(f'Start recording, wait briefly, press {label} exactly once, wait briefly, then stop. Use a light touchpad tap to start/stop.')
    else:
        st.info('Record one isolated press of a selected, calibrated physical key. The prediction comes from the sound alone. No sentences, passwords, or ordinary typing.')
        if not ready:
            st.warning('First collect at least five references for every selected key.'); st.stop()
    if st.button('New recording / clear previous clip'):
        st.session_state.cycle+=1; st.rerun()
    record_label = label if mode.startswith('1') else 'blind'
    audio=st.audio_input('Record one key impact (around 1–2 seconds)',key=f'{mode}-{record_label}-{st.session_state.cycle}',sample_rate=16000)
    if not audio: st.stop()
    wav=audio.getvalue(); digest=hashlib.sha256(wav).hexdigest()
    try: m=analyze(wav,temp)
    except Exception as exc: st.warning(str(exc)); st.stop()
    if mode.startswith('1'):
        if digest in st.session_state.seen: st.success('This recording was already saved.')
        elif st.button(f'Save {label} reference',type='primary'):
            refs[label].append(m['feature']); st.session_state.fitted=None; st.session_state.seen.add(digest); st.session_state.cycle+=1; st.rerun()
    else:
        if digest in st.session_state.seen: st.warning('Use a new recording for blind testing, not a calibration sample.'); st.stop()
        if st.session_state.fitted is None:
            st.session_state.fitted=train(refs)
        best,scores,margin=infer(m['feature'],st.session_state.fitted)
        baseline,distances,_=predict(m['feature'],refs)
        st.subheader('Acoustic prediction')
        a,b,c=st.columns(3); a.metric('Predicted key',best); b.metric('Forest vote share',f'{scores[best]*100:.1f}%'); c.metric('Separation margin',f'{margin*100:.1f}%')
        st.caption('Random Forest prediction with feature selection. Vote share and separation margin are model scores, not measured accuracy or calibrated probabilities.')
        if margin<.12: st.warning('Low separation: the two closest classes sound similar. Prediction may be incorrect.')
        st.bar_chart(pd.DataFrame({'Forest vote share':scores}).sort_values('Forest vote share',ascending=False).head(10)); st.caption(f'V4 comparison: {baseline}. Selected features: {int(st.session_state.fitted[0].get_support().sum())} of {len(m["feature"])}.')
        with st.expander('Reveal actual key and score this trial'):
            actual=st.selectbox('Actual key (only for evaluation, after prediction)',KEYS,index=None,key=f'actual-{digest}')
            if st.button('Score blind trial',disabled=actual is None or any(t['id']==digest for t in st.session_state.trials)):
                st.session_state.trials.append(dict(id=digest,actual=actual,predicted=best,correct=actual==best,baseline=baseline,baseline_correct=actual==baseline,margin=margin,dominant_Hz=m['dom'],wavelength_m=m['wavelength'],rms_FS=m['rms']))
                st.success('Correct prediction' if actual==best else 'Incorrect prediction recorded')

st.subheader('Measured physical properties')
for col,(label,value) in zip(st.columns(4),[('Dominant frequency',f"{m['dom']:.1f} Hz"),('Wavelength',f"{m['wavelength']*100:.2f} cm"),('RMS amplitude',f"{m['rms']:.5f} FS"),('Relative level',f"{m['level']:.1f} dBFS")]): col.metric(label,value)
for col,(label,value) in zip(st.columns(4),[('Peak amplitude',f"{m['peak']:.5f} FS"),('Relative energy',f"{m['energy']:.2e} FS²·s"),('Spectral centroid',f"{m['centroid']:.1f} Hz"),('Impact/noise ratio',f"{m['snr']:.1f} dB")]): col.metric(label,value)
plt.style.use('grayscale')
def plot(title,xlabel,ylabel):
    fig,ax=plt.subplots(figsize=(7,3),facecolor='#000000'); ax.set_facecolor('#000000'); ax.set(title=title,xlabel=xlabel,ylabel=ylabel); ax.grid(alpha=.15); return fig,ax
left,right=st.columns(2)
fig,ax=plot('Recorded clip and detected impact','Time (s)','Digital amplitude (FS)'); ax.plot(np.arange(len(m['full']))/m['fs'],m['full'],color='#ffffff',lw=.6); ax.axvspan(m['start']/m['fs'],(m['start']+m['n'])/m['fs'],alpha=.25,color='#ffffff'); fig.tight_layout(); left.pyplot(fig); plt.close(fig)
fig,ax=plot('Isolated impact waveform','Time (ms)','Digital amplitude (FS)'); ax.plot(np.arange(m['n'])/m['fs']*1000,m['event'],color='#ffffff',lw=.8); fig.tight_layout(); right.pyplot(fig); plt.close(fig)
left,right=st.columns(2)
fig,ax=plot('FFT magnitude spectrum','Frequency (Hz)','Magnitude (FS)'); ax.plot(m['f'],m['mag'],color='#ffffff'); ax.axvline(m['dom'],color='#bbbbbb',ls='--',label=f"Peak {m['dom']:.0f} Hz"); ax.legend(); fig.tight_layout(); left.pyplot(fig); plt.close(fig)
f,t,p=spectrogram(m['event'],m['fs'],nperseg=256,noverlap=192)
fig,ax=plot('Spectrogram','Time (ms)','Frequency (Hz)'); im=ax.pcolormesh(t*1000,f,10*np.log10(np.maximum(p,1e-15)),shading='auto',cmap='gray_r'); fig.colorbar(im,ax=ax,label='Relative power (dB)'); fig.tight_layout(); right.pyplot(fig); plt.close(fig)
if mode.startswith('2'):
    st.subheader('Reference acoustic signature comparison')
    fig,ax=plot('Normalized spectral band signatures (top five matches)','Spectral band index','Root-normalized energy'); ax.plot(m['feature'][:24],label='Unknown impact',lw=2,color='#ffffff');
    for k in sorted(scores,key=scores.get,reverse=True)[:5]: ax.plot(np.mean(refs[k],axis=0)[:24],label=f'{k} reference mean',alpha=.8)
    ax.legend(); fig.tight_layout(); st.pyplot(fig); plt.close(fig)
st.subheader('Physics: formulas and measured substitutions')
for title,formula,sub in [
    ('Digital sampling and FFT',r'X_k=\sum_{n=0}^{N-1}x_nw_ne^{-j2\pi kn/N},\quad f_k=kf_s/N',f"N = {m['n']}, sample rate = {m['fs']} Hz, bin spacing = {m['fs']/m['n']:.3f} Hz, dominant frequency = {m['dom']:.2f} Hz."),
    ('Period of dominant component',r'T=1/f',f"1 / {m['dom']:.2f} = {m['period']:.7f} s"),
    ('Speed and wavelength in air',r'v=331.3+0.606T_{air},\quad\lambda=v/f',f"331.3 + 0.606 × {temp} = {m['speed']:.2f} m/s; {m['speed']:.2f} / {m['dom']:.2f} = {m['wavelength']:.5f} m"),
    ('RMS amplitude',r'A_{RMS}=\sqrt{\frac{1}{N}\sum x_n^2}',f"sqrt({np.sum(m['raw']**2):.6f} / {m['n']}) = {m['rms']:.6f} FS"),
    ('Relative digital energy',r'E=\frac{1}{f_s}\sum x_n^2',f"{np.sum(m['raw']**2):.6f} / {m['fs']} = {m['energy']:.8f} FS²·s"),
    ('Relative level',r'L=20\log_{10}(A_{RMS}/1)',f"20 log10({m['rms']:.6f}) = {m['level']:.2f} dBFS"),
    ('Spectral centroid',r'C=\frac{\sum f_k |X_k|^2}{\sum |X_k|^2}',f"Power-weighted average frequency = {m['centroid']:.2f} Hz"),
    ('Acoustic fingerprint',r'P_i=\sum_{k\in B_i}|X_k|^2,\quad q_i=\sqrt{P_i/\sum_jP_j}', 'The app compares 24 frequency bands across four time windows, capturing resonance and decay while reducing sensitivity to absolute loudness.'),
    ('Recognition rule',r'\hat{c}=\arg\max_c V_c', 'Random Forest votes on the selected acoustic features. The label with the most votes is shown. The original nearest-reference model is displayed as a baseline, not as the main prediction.')]:
    if mode == 'physics' and title in ('Acoustic fingerprint','Recognition rule'): continue
    with st.expander(title,expanded=True): st.latex(formula); st.write(sub)
st.caption('FS = digital full scale. Relative energy is not joules; dBFS is not calibrated sound pressure. Wavelength refers to the dominant airborne sound component. No background recording, keyboard event reading, or typed-text reconstruction is used.')
