# Dry Well Knight score: sources and licences

All compositions, arrangements, performances, mixes and synthesised sounds were written for this
project in Python. No melody, MIDI file, loop or recording of another composer was used, and no
AI music service was used.

## Recorded instruments used in the delivered audio

| Library | Author | Licence | Source | Used for |
| --- | --- | --- | --- | --- |
| VSCO 2: Community Edition 1.1.0 | Versilian Studios (Sam Gossner), with Ivy Audio (Simon Dalzell) | CC0 1.0 (public-domain dedication) | https://github.com/sgossner/VSCO-2-CE | Violin, viola and cello sections; solo contrabass (also resampled up a fifth as the "solo cello"); solo violin (also lowered as a "viola"); horn, muted horn, trombone, tuba, trumpet; bassoon, clarinet; gongs; metal, chain, brick, glass and spoon hits |
| VCSL, Versilian Community Sample Library | Versilian Studios and contributors | CC0 1.0 (public-domain dedication) | https://github.com/sgossner/VCSL | Concert harp, folk harp, dan tranh zither, bowed and plucked psaltery, wine glasses, hand chimes, tubular bells, bowed vibraphone, tenor recorder, pipe organ, Renaissance organ, timpani, frame drums, bass drums, rope-tension snare, log drums, cymbals, anvil, brake drum |

CC0 allows commercial use, modification and redistribution without payment or credit. VSCO 2 CE's
readme politely asks for credit where possible. Suggested credit line:

> Orchestral samples: VSCO 2 Community Edition and VCSL by Versilian Studios / Sam Gossner and Ivy Audio / Simon Dalzell.

## Own synthesis (no third-party audio)

Wordless choir and all human or beast voices (additive and formant synthesis), double-course lute
(Karplus-Strong), drones, water drops, wind, fire, steam, metal resonances, whispers, whooshes,
debris, and every reverb impulse response.

## Considered and deliberately NOT used

| Library | Licence | Why it was left out |
| --- | --- | --- |
| Sonatina Symphonic Orchestra | CC Sampling Plus 1.0 | Its readme says the origin of some samples is unknown |
| GeneralUser GS | Its own licence, commercial music allowed | Its licence text says the origin of some samples is uncertain |
| Virtual Playing Orchestra | Mixed | Its site was not reachable from the build machine |

## Tools (not shipped inside the audio)

sfizz sampler through pysfizz (BSD-2-Clause), NumPy, SciPy and Numba (BSD), python-soundfile (BSD),
libsndfile (LGPL), pyloudnorm and mido (MIT), oggenc / libvorbis (GPL tool / BSD library).

## 繁體中文摘要

所有樂器取樣皆來自 CC0 公眾領域音源（VSCO 2 CE 與 VCSL），可用於商業遊戲，不需付費，也不強制署名。
合唱、魯特琴、環境聲與殘響皆為自行合成。來源不明的音源（Sonatina、GeneralUser GS）刻意未採用。
