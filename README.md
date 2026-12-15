# scopex
Virtual Digital Oscilloscope using Python
# 📈 ScopeX – Virtual Digital Oscilloscope

ScopeX is an interactive web-based virtual digital oscilloscope
developed using Python for electrical signal generation,
visualization and analysis.

It provides a software-based environment for students to
understand oscilloscope operations and Digital Signal
Processing (DSP) concepts without additional hardware.

## 🌐 Live Demo

[Launch ScopeX](https://scopex-ece-lab.streamlit.app)

## 🎯 Project Objectives

- Develop a software-based digital oscilloscope.
- Generate and visualize electrical waveforms.
- Perform time-domain and frequency-domain analysis.
- Demonstrate digital filtering and noise reduction.
- Provide an interactive learning platform for ECE students.

## 🚀 Features

- Dual-channel waveform generation
- Sine, square, triangular and sawtooth waves
- Adjustable amplitude, frequency and phase
- DC offset control
- Combined and separate waveform displays
- Signal addition and subtraction
- FFT spectrum analysis
- Gaussian noise generation
- Digital low-pass filtering
- Lissajous patterns (X-Y mode)
- Automatic RMS voltage measurement
- Peak-to-peak voltage measurement
- Dominant frequency detection
- Adjustable voltage and time divisions
- Animated waveform playback
- Start, pause and reset controls
- PNG and CSV file downloads

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Programming language |
| NumPy | Numerical calculations |
| Matplotlib | Waveform visualization |
| Streamlit | Web application development |
| GitHub | Source code management |
| Streamlit Cloud | Application hosting |

## ⚙️ Technical Specifications

| Parameter | Specification |
|-----------|---------------|
| Number of channels | 2 |
| Sampling frequency | 20 kHz |
| Sampling interval | 50 µs |
| Frequency range | 1–500 Hz |
| Peak amplitude range | 1–20 V |
| Phase range | 0–360 degrees |
| DC offset range | -10 to +10 V |
| FFT resolution | 1 Hz |
| Waveform types | 4 |
| Display modes | 6 |

## 📊 Display Modes

| Mode | Description |
|------|-------------|
| Combined | Displays both signals together |
| Separate | Displays individual channel graphs |
| Addition | Performs CH1 + CH2 |
| Subtraction | Performs CH1 - CH2 |
| FFT Spectrum | Displays frequency components |
| X-Y Mode | Generates Lissajous patterns |

## 📐 Mathematical Principles

### Sine Wave

V(t) = A sin(2πft + φ)

### Peak-to-Peak Voltage

Vpp = Vmax - Vmin

### RMS Voltage of a Sine Wave

Vrms = A / √2

### Time Period

T = 1 / f

### Sampling Interval

Ts = 1 / Fs

### FFT Frequency Resolution

Δf = Fs / N

## 💻 Installation and Execution

### Step 1: Clone the repository

```bash
git clone https://github.com/Anilkumar8523/scopex.git
```

### Step 2: Navigate to the project directory

```bash
cd scopex
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Run the application

```bash
python -m streamlit run scopex_v3.py
```

### Step 5: Open the application

Open the local URL displayed in your terminal.

## 📂 Project Files

| File | Description |
|------|-------------|
| scopex_v3.py | Main application source code |
| requirements.txt | Python dependencies |
| README.md | Project documentation |

## 🎓 Applications

- Electronics laboratory experiments
- Digital Signal Processing education
- Communication system analysis
- Electrical waveform simulation
- Frequency spectrum analysis
- Virtual laboratory demonstrations
- Engineering mini-projects

## ✅ Advantages

- No additional hardware required
- Interactive user interface
- Browser-based accessibility
- Low implementation cost
- Multiple signal analysis techniques
- Downloadable simulation results

## ⚠️ Limitations

- Supports simulated electrical signals only.
- Cannot directly measure physical circuit voltages.
- Animation performance depends on system and network speed.
- Uses an ideal digital low-pass filter.

## 🔮 Future Enhancements

- External hardware integration
- CSV signal importing
- AM and FM modulation analysis
- Advanced digital filter design
- Automatic triggering system
- Additional measurement tools

## 👨‍💻 Developer

**Pulaparthi Anilkumar**

Electronics and Communication Engineering (ECE)

B.Tech Mini Project – 2026

## 🌟 Acknowledgement

This project was developed to improve practical knowledge
of electronics, signal processing, Python programming and
web application development.

If you find this project useful, consider giving it a star!
