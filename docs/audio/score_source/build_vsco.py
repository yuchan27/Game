import glob, sys
from sfzbuild import build
V='../samples/vsco-2-ce/'; O='../sfz/'
S=V+'Strings/'; B=V+'Brass/'; W=V+'Woodwinds/'
def g(p): return glob.glob(V+p)
J=[('vlns',g('Strings/Violin Section/susVib/*.wav'),dict(rel=.45,loop=True)),
('vlas',g('Strings/Viola Section/susvib/*.wav'),dict(rel=.45,loop=True)),
('celli',g('Strings/Cello Section/susvib/*.wav'),dict(rel=.45,loop=True)),
('cbs',g('Strings/Solo Contrabass/SusVib/*.wav'),dict(rel=.5,loop=True)),
('violin',g('Strings/Solo Violin/Arco Vib/*.wav'),dict(rel=.35,loop=True)),
('vlns_trem',g('Strings/Violin Section/Trem/*.wav'),dict(rel=.4,loop=True)),
('vlas_trem',g('Strings/Viola Section/trem/*.wav'),dict(rel=.4,loop=True)),
('celli_trem',g('Strings/Cello Section/trem/*.wav'),dict(rel=.4,loop=True)),
('cbs_trem',g('Strings/Solo Contrabass/Trem/*.wav'),dict(rel=.4,loop=True)),
('celli_spic',g('Strings/Cello Section/spic/*.wav'),dict(rel=.5)),
('vlas_spic',g('Strings/Viola Section/spic/*.wav'),dict(rel=.5)),
('vlns_spic',g('Strings/Violin Section/Spic/*.wav'),dict(rel=.5)),
('cbs_spic',g('Strings/Solo Contrabass/Spic/*.wav'),dict(rel=.5)),
('celli_pizz',g('Strings/Cello Section/pizzT/*.wav'),dict(rel=.8)),
('cbs_pizz',g('Strings/Solo Contrabass/Pizz/*.wav'),dict(rel=.8)),
('horn',g('Brass/F Horn/sus/*.wav'),dict(rel=.3,loop=True)),
('horn_mute',g('Brass/F Horn/mute/*.wav'),dict(rel=.3,loop=True)),
('horn_stac',g('Brass/F Horn/stac/*.wav'),dict(rel=.4)),
('tbn',g('Brass/Tenor Trombone/sus/*.wav'),dict(rel=.3,loop=True)),
('tbn_stac',g('Brass/Tenor Trombone/stac/*.wav'),dict(rel=.4)),
('tuba',g('Brass/Tuba/sus/*.wav'),dict(rel=.3,loop=True)),
('tuba_stac',g('Brass/Tuba/stac/*.wav'),dict(rel=.4)),
('trumpet',g('Brass/Trumpet/sus/*.wav'),dict(rel=.25,loop=True)),
('bassoon',g('Woodwinds/Bassoon/vib/*.wav'),dict(rel=.25,loop=True)),
('clarinet',g('Woodwinds/Clarinet/susLong/*.wav'),dict(rel=.25,loop=True)),
('flute',g('Woodwinds/Flute/susvib/*.wav'),dict(rel=.25,loop=True)),
('oboe',g('Woodwinds/Oboe/Vib/*.wav'),dict(rel=.25,loop=True)),
('cello_solo',g('Strings/Solo Contrabass/SusNV/*v1*.wav'),dict(rel=.3,loop=True)),
('cb_nv',g('Strings/Solo Contrabass/SusNV/*.wav'),dict(rel=.3,loop=True)),
('timp',g('Percussion/Timpani/*.wav'),dict(rel=2.,pat=__import__('re').compile(r'^(Timpani\d)'))) if 0 else ('x',[],{}),
]
sel=sys.argv[1:]
for n,f,k in J:
    if f and (not sel or n in sel): build(n,f,O+n+'.sfz',**k)
