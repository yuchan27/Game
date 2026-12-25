# Rebuilding the score
Layout: `work/score/*.py` (run from here), `work/samples/vsco-2-ce`, `work/samples/vcsl` (git clones of the two CC0 libraries).
1. `pip install numpy scipy numba soundfile soxr pysfizz mido pyloudnorm matplotlib`; `oggenc` from vorbis-tools.
2. `python build_vsco.py && python build_vcsl.py && python build_timp.py` writes tuned, looped SFZ maps to `work/sfz`.
3. `python p_<piece>.py [stem]` renders one piece (MIDI, master, spectrogram). `p_amb.py 0..3`, `p_sfx.py 0..3`, `p_sting.py 0..2`.
4. `python clash.py` proof-reads harmony, `python deliver.py` encodes and writes `music.json`, `python qa.py` checks the delivered files.
Tracks are played by the sfizz sampler note by note; legato, expression, rubato, choir and reverb are in `perf.py`, `voice.py`, `dsp.py`.
