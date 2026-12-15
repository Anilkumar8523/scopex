"""ScopeX V3 | python -m streamlit run scopex_v3.py"""
import io
import time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

FS = 20000  # One second per buffer gives exactly 1 Hz FFT spacing.
COLORS = ["#55efbe", "#ffcf66", "#8cd5ff"]
MODES = ["Combined", "Separate", "Addition", "Subtraction", "FFT Spectrum", "X-Y"]


def synth(wave, amp, freq, phase, offset, noise, cutoff, seed):
    # All generator frequencies are whole Hz, so one second loops cleanly.
    u = ((np.arange(FS) * freq) % FS / FS + phase / 360) % 1
    if wave == "Sine":
        y = np.sin(2 * np.pi * u)
    elif wave == "Square":
        y = np.where(u < 0.5, 1., -1.)
    elif wave == "Triangle":
        y = 1 - 4 * abs(u - 0.5)
    else:
        y = 2 * u - 1
    y = amp * y + offset + np.random.default_rng(seed).normal(0, noise, FS)
    z = np.fft.rfft(y)
    if cutoff:
        z[cutoff + 1:] = 0
        y = np.fft.irfft(z, n=FS)
    mag = abs(z) / FS
    mag[1:-1] *= 2
    peak = int(np.argmax(mag[1:]) + 1)
    return y, mag, peak if mag[peak] > 1e-8 else None


def capture(data, start, ms):
    count = int(round(FS * ms * 10 / 1000))
    k = np.arange(count)
    return k * 1000 / FS, {i: d[0][(start+k) % FS] for i, d in data.items()}


def export_csv(t, samples, mode):
    cols = {"Time_ms": t}
    cols.update({f"CH{i+1}_V": y for i, y in samples.items()})
    if mode in MODES[2:4]:
        cols["Math_V"] = samples[0] + (1 if mode == "Addition" else -1)*samples[1]
    out = io.StringIO()
    np.savetxt(out, np.column_stack(list(cols.values())), fmt="%.9g",
               delimiter=",", header=",".join(cols), comments="")
    return out.getvalue()


def draw(data, t, samples, mode, ms, volts):
    split = mode == "Separate" and len(samples) == 2
    fig = Figure(figsize=(11, 5.3 if split else 4.2), facecolor="#091820")
    FigureCanvasAgg(fig)
    axes = fig.subplots(2 if split else 1, 1, squeeze=False).ravel()
    fig.subplots_adjust(left=.085, right=.975, top=.94, bottom=.14, hspace=.47)
    limit = 4 * volts
    clipped = False
    for ax in axes:
        ax.set_facecolor("#061219")
        ax.tick_params(colors="#9bb6c3", labelsize=8, length=0, pad=6)
        for s in ax.spines.values():
            s.set_color("#355462")
        ax.grid(color="#203b46", lw=.7)
        ax.axhline(0, color="#477184", lw=.8)
        ax.set_ylabel("Voltage (V)", color="#afc9d3", fontsize=9)
        if mode != "FFT Spectrum":
            ax.set_yticks(np.arange(-4,5)*volts)
            ax.set_ylim(-limit, limit)
        if mode not in MODES[4:]:
            ax.set_xticks(np.arange(11)*ms)
            ax.set_xlim(0, 10*ms)
            ax.set_xlabel("Time (ms)", color="#afc9d3", fontsize=9)
    if mode == "X-Y":
        ax.set_xticks(np.arange(-4,5)*volts)
        ax.set_xlim(-limit, limit)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("CH1 (V)", color=COLORS[0])
        ax.set_ylabel("CH2 (V)", color=COLORS[1])
        ax.plot(samples[0], samples[1], color=COLORS[2], lw=1)
        clipped = any(abs(y).max() > limit for y in samples.values())
    elif mode == "FFT Spectrum":
        ax.set_xlabel("Frequency (Hz)", color="#afc9d3")
        ax.set_ylabel("Peak amplitude (V)", color="#afc9d3")
        ax.set_xlim(-5, 1500)
        for i, (_, mag, _) in data.items():
            ax.plot(np.arange(1501), mag[:1501], color=COLORS[i], lw=1.2)
    else:
        if mode in MODES[2:4]:
            samples = {2: samples[0] + (1 if mode == "Addition" else -1)*samples[1]}
        for row, (i, y) in enumerate(samples.items()):
            ax = axes[row if split else 0]
            ax.plot(t, y, color=COLORS[i], lw=1.4)
            clipped |= bool(abs(y).max() > limit)
    png = io.BytesIO()
    fig.savefig(png, format="png", dpi=115)
    fig.clear()
    return png.getvalue(), clipped


def animate(st, data, start, rate, mode, ms, volts):
    """Send one simulated buffer. A persistent browser canvas draws every frame."""
    import json
    split = mode == "Separate" and len(data) == 2
    height = 470 if split else 380
    series = {i: d[0] for i, d in data.items()}
    if mode in ("Addition", "Subtraction"):
        series = {2: series[0] + (1 if mode == "Addition" else -1)*series[1]}
    config = dict(start=start, rate=rate, fs=FS, ms=ms, v=volts, split=split,
                  xy=mode=="X-Y", colors=COLORS, height=height,
                  traces={i: np.round(y, 7).tolist() for i,y in series.items()})
    html = """<!doctype html><style>body{margin:0;background:#091820}canvas{display:block;width:100%}</style>
<canvas aria-label="Live voltage traces"></canvas>
<script>
const cfg=CONFIG, canvas=document.querySelector('canvas'), g=canvas.getContext('2d');
const epoch=performance.now(), H=cfg.height, N=Math.round(cfg.fs*cfg.ms/100);
let last=-100;
function frame(now){
  if(!canvas.isConnected)return;
  requestAnimationFrame(frame);
  if(now-last<32)return;
  last=now;
  const W=canvas.clientWidth, ratio=Math.min(devicePixelRatio||1,2);
  if(W<100)return;
  if(canvas.width!==Math.round(W*ratio)||canvas.height!==Math.round(H*ratio)){
    canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio);
    canvas.style.height=H+'px';g.setTransform(ratio,0,0,ratio,0,0);
  }
  const begin=(cfg.start+Math.floor((now-epoch)*cfg.fs*cfg.rate/1000))%cfg.fs;
  g.fillStyle='#091820';g.fillRect(0,0,W,H);
  const rows=cfg.split?2:1, cols=cfg.xy?8:10;
  for(let row=0;row<rows;row++){
    const w=cfg.xy?Math.min(W-68,H-68):W-68, h=cfg.xy?w:H/rows-62;
    const x=46+(W-68-w)/2, y=row*H/rows+18;
    g.fillStyle='#061219';g.fillRect(x,y,w,h);
    g.font='12px sans-serif';g.fillStyle='#aec8d4';g.textAlign='center';
    for(let j=0;j<=cols;j++){
      const X=x+w*j/cols;
      g.fillRect(X,y,0.35,h);
      if(W>480||j%2===0)g.fillText(cfg.xy?(j-4)*cfg.v:j*cfg.ms,X,y+h+17);
    }
    g.fillText(cfg.xy?'CH1 (V)':'Time (ms)',x+w/2,y+h+35);
    g.textAlign='right';
    g.fillText(cfg.xy?'CH2 (V)':'V',x-5,y-6);
    for(let j=0;j<=8;j++){
      const Y=y+h*j/8;
      g.fillRect(x,Y,w,j===4?1:0.35);
      g.fillText((4-j)*cfg.v,x-6,Y+4);
    }
    g.save();g.beginPath();g.rect(x,y,w,h);g.clip();
    for(const [key,a] of Object.entries(cfg.traces)){
      if((cfg.split&&Number(key)!==row)||(cfg.xy&&key==='0'))continue;
      g.strokeStyle=cfg.colors[cfg.xy?2:key];g.lineWidth=1.65;g.beginPath();
      for(let i=0;i<N;i++){
        const k=(begin+i)%cfg.fs;
        const X=x+w*(cfg.xy?0.5+cfg.traces[0][k]/(8*cfg.v):i/N);
        const Y=y+h*(0.5-a[k]/(8*cfg.v));
        if(i===0)g.moveTo(X,Y);else g.lineTo(X,Y);
      }
      g.stroke();
    }
    g.restore();
  }
}
requestAnimationFrame(frame);
</script>""".replace("CONFIG", json.dumps(config, separators=(",",":")))
    if hasattr(st,"iframe"):
        st.iframe(html, height=height)
    else:
        from streamlit.components.v1 import html as embed
        embed(html,height=height)
    if any(np.max(np.abs(y)) > 4*volts for y in series.values()):
        st.warning("Trace outside the screen. Increase Volts / div.")


def main():
    import streamlit as st
    st.set_page_config(page_title="ScopeX V3", layout="wide", initial_sidebar_state="expanded")
    st.markdown("""<style>
    .stApp{background:#08141c;color:#e0edf2}
    [data-testid="stSidebar"]{background:#11232e;color:#e0edf2}
    .block-container{padding-top:3.8rem;max-width:1320px}
    .stApp h1,.stApp h2,.stApp h3,.stApp label,.stApp small{color:#d7e7ef}
    
    .sx-row{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;
        background:#102732;padding:16px;border-left:4px solid var(--channel);
        border-radius:9px;margin-bottom:12px}
    .sx-label{font:600 15px/1.45 sans-serif;color:var(--channel)}
    .sx-value{font:600 clamp(18px,1.65vw,26px)/1.5 sans-serif;color:#fff;
        font-variant-numeric:tabular-nums}
    @media(max-width:1100px){.sx-row{grid-template-columns:repeat(3,minmax(0,1fr))}}
    @media(max-width:760px){.sx-row{grid-template-columns:repeat(2,minmax(0,1fr));padding:10px}}
    @media(max-width:360px){.sx-row{grid-template-columns:1fr}}

    .stApp button[kind="secondary"],.stApp [data-testid="stDownloadButton"] button{background:#1b3946;color:white}
    </style>""", unsafe_allow_html=True)
    state = st.session_state

    def reset():
        for k in list(state.keys()):
            del state[k]
        state.running = False
        state.position = 0

    if "running" not in state:
        reset()

    def position():
        if not state.running:
            return state.position
        return (state.position + int((time.monotonic()-state.epoch)*FS*state.rate)) % FS

    def start():
        state.epoch = time.monotonic()
        state.running = True

    def pause():
        state.position = position()
        state.running = False

    st.markdown("**SCOPEX &nbsp; / &nbsp; V3** &nbsp; · &nbsp; DIGITAL OSCILLOSCOPE", unsafe_allow_html=True)
    a,b,c,d = st.columns([2,1,1,1])
    a.markdown("🟢 **Running**" if state.running else "⏸ **Paused**")
    b.button("Start", on_click=start, disabled=state.running, width="stretch")
    c.button("Pause", on_click=pause, disabled=not state.running, width="stretch")
    d.button("Reset", on_click=reset, width="stretch")
    mode = st.radio("Display mode", MODES, horizontal=True, key="mode")
    with st.sidebar:
        st.subheader("Display")
        ms = st.select_slider("Time / div (ms)", [0.5,1,2,5,10,20,50,100], value=10, key="ms")
        volts = st.select_slider("Volts / div", [0.25,0.5,1,2,5,10,20], value=2, key="volts")
        st.selectbox("Playback speed", [0.001,0.01,0.1,1.0],
                     format_func=lambda x: f"{x:g}×", key="rate", disabled=state.running)
        st.caption("Pause to change speed. Slow playback makes fast signals visible.")
        data = {}
        for i in range(2):
            tag = f"CH{i+1}"
            on = st.checkbox("Enable "+tag, True, key=tag)
            with st.expander(tag+" controls", expanded=i==0):
                wave = st.selectbox("Waveform", ["Sine","Square","Triangle","Sawtooth"], index=i, key=tag+"wave")
                amp = st.slider("Peak (V)", 1,20,[5,3][i], key=tag+"amp")
                freq = st.slider("Frequency (Hz)", 1,500,[50,100][i], key=tag+"freq")
                phase = st.slider("Phase (°)", 0,360,0, key=tag+"phase")
                offset = st.slider("DC offset (V)", -10.,10.,0.,0.5, key=tag+"dc")
                noise = st.slider("Noise RMS (V)", 0.,3.,0.,0.1, key=tag+"noise")
                filtered = st.checkbox("Low-pass filter", key=tag+"filter")
                cutoff = st.slider("Cutoff (Hz)", 1,3000,200, key=tag+"cut") if filtered else 0
            if on:
                data[i] = synth(wave,amp,freq,phase,offset,noise,cutoff,i+42)
    if not data or (len(data)<2 and mode in ["Addition","Subtraction","X-Y"]):
        st.warning("Enable both channels for this mode." if data else "Enable at least one channel.")
        return
    if mode == "Combined" and len(data)==2 and np.allclose(data[0][0],data[1][0]):
        st.info("The signals overlap exactly. Select Separate to view each trace.")
    labels = ["CH1","CH2"]
    if mode == "Addition":
        legend = "CH1 + CH2"
    elif mode == "Subtraction":
        legend = "CH1 − CH2"
    elif mode == "X-Y":
        legend = "CH1 horizontal · CH2 vertical"
    else:
        legend = " &nbsp; ".join(f'<span style="color:{COLORS[i]}">● {labels[i]}</span>' for i in data)
    scale = "0–1500 Hz · 1 Hz bins" if mode=="FFT Spectrum" else f"{ms*10:g} ms capture · {volts:g} V/div"
    st.markdown(f"{legend} &nbsp; · &nbsp; {scale}", unsafe_allow_html=True)

    def display():
        if state.running and mode != "FFT Spectrum":
            animate(st, data, position(), state.rate, mode, ms, volts)
            st.caption("Pause to export a capture. If the trace is off screen, increase Volts / div.")
            return
        t, samples = capture(data,position(),ms)
        png, clipped = draw(data,t,samples,mode,ms,volts)
        st.image(png, width="stretch")
        if clipped:
            st.warning("Trace outside the screen. Increase Volts / div.")
        if state.running:
            st.caption("Pause to save the displayed capture.")
        else:
            left,right = st.columns(2)
            left.download_button("Save graph · PNG",png,"scopex.png","image/png")
            right.download_button("Save samples · CSV",export_csv(t,samples,mode),"scopex.csv","text/csv")
    display()
    st.markdown('<div style="color:#ffffff;font-size:20px;font-weight:600;margin:12px 0">Measurements <span style="color:#c2d9e5;font-size:15px"> · 1 second at 20 kHz</span></div>',unsafe_allow_html=True)
    for i,(y,mag,peak) in data.items():
        readings = [
            (labels[i]+" · FFT peak", f"{peak} Hz" if peak else "—"),
            ("Peak to peak", f"{np.ptp(y):.2f} V"),
            ("Total RMS", f"{np.sqrt(np.mean(y*y)):.3f} V"),
            ("DC mean", f"{np.mean(y):.2f} V"),
            ("Peak period", f"{1000/peak:.2f} ms" if peak else "—")]
        cells = "".join(
            f'<div><div class="sx-label">{label}</div><div class="sx-value">{value}</div></div>'
            for label, value in readings
        )
        st.markdown(f'<div class="sx-row" style="--channel:{COLORS[i]}">{cells}</div>',
                    unsafe_allow_html=True)
    with st.expander("Lab notes and demo settings"):
        st.write("Start advances the simulated time window. Pause freezes time while controls stay editable. Reset restores the original signals. The FFT uses a full second, so its magnitude stays steady during playback.")
        st.write("For a circle, select X-Y and set both channels to 5 V sine waves at 50 Hz. Set CH2 phase to 90°. For cancellation, match both phases and choose Subtraction.")
        st.write("Try 1 V noise on CH1 and a 150 Hz low-pass cutoff. The ideal FFT filter removes bins above cutoff, including higher harmonics. Noise repeats each second. Sharp waveforms can show aliasing.")
        st.write("FFT peak means strongest non-DC bin, which can be noise or a harmonic. CSV saves visible time samples after filtering. FFT graph shows only the first 1500 Hz. This simulator has no physical voltage input.")


if __name__ == "__main__":
    main()
