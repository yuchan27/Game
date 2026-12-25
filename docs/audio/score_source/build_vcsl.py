import glob, sys
from sfzbuild import build
V='../samples/vcsl/'; O='../sfz/'
C=V+'Chordophones/'; I=V+'Idiophones/Struck Idiophones/'; M=V+'Membranophones/Struck Membranophones/'; A=V+'Aerophones/Edge-blown Aerophones/'
def g(*p): return [f for q in p for f in glob.glob(q)]
J=[('folkharp',g(C+'Composite Chordophones/Folk Harp/*.wav'),dict(rel=1.2)),
('harp',g(C+'Composite Chordophones/Concert Harp/*.wav'),dict(rel=1.5)),
('strumstick',g(C+'Composite Chordophones/Strumstick/Finger/*Main*.wav'),dict(rel=.35)),
('dantranh',g(C+'Zithers/Dan Tranh/Normal/*.wav'),dict(rel=.6)),
('psalt_bow',g(C+'Zithers/Psalt*/LongBow/*.wav'),dict(rel=.6,loop=True)),
('psalt_pluck',g(C+'Zithers/Psalt*/Pluck/*.wav'),dict(rel=1.)),
('glasses',g(V+'Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/*.wav'),dict(rel=1.6,loop=True)),
('tubular',g(I+'Tubular Bells 1/*.wav'),dict(rel=4.,tune=False,octave=12)),
('tubular2',g(I+'Tubular Bells 2/*.wav'),dict(rel=4.,tune=False,octave=0)),
('chimes',g(I+'Hand Chimes/*main*.wav'),dict(rel=2.)),
('vibes_bow',g(I+'Vibraphone/Bowed/*Main*.wav'),dict(rel=2.)),
('vibes_soft',g(I+'Vibraphone/Soft Mallets/*Main*.wav'),dict(rel=2.)),
('organ_quiet',g(A+'Pipe Organ/Quiet/*.wav'),dict(rel=.35,loop=True)),
('organ_loud',g(A+'Pipe Organ/Loud/*.wav'),dict(rel=.4,loop=True)),
('organ_ped',g(A+'Pipe Organ/Quiet Pedal/*.wav'),dict(rel=.4,loop=True)),
('organ_pedL',g(A+'Pipe Organ/Loud Pedal/*.wav'),dict(rel=.4,loop=True)),
('ren8',g(A+"Renaissance Organ/8'/*.wav"),dict(rel=.3,loop=True)),
('ren4',g(A+"Renaissance Organ/4'/*.wav"),dict(rel=.3,loop=True)),
('rec_tenor',g(A+'Baroque Tenor Recorder/SusVib/*.wav'),dict(rel=.2,loop=True)),
('rec_bass',g(A+'Baroque Bass Recorder/SusVib/*.wav'),dict(rel=.2,loop=True)),
]
import os
sel=sys.argv[1:]
for n,f,k in J:
    if not sel or n in sel: build(n,f,O+n+".sfz",**k)
