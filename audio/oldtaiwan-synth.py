# Original old-Taiwan style waltz: accordion (musette) melody over oom-pah-pah guitar.
import numpy as np, wave, sys
SR = 32000
BPM = 92
BEAT = 60 / BPM
BAR = 3 * BEAT
rng = np.random.default_rng(7)

NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def hz(n):
    name, octv = n[:-1], int(n[-1])
    return 440 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)

CH = {'D':['D3','F#3','A3','D4'], 'Bm':['B2','F#3','B3','D4'], 'G':['G2','D3','G3','B3'],
      'A':['A2','E3','A3','C#4'], 'Em':['E2','E3','G3','B3']}
chords = ('D D Bm Bm G G A A D D Bm Bm G A D D '
          'G G D D Em Em A A G G D Bm G A D D').split()
R = None
mel = [
 [('A4',1),('D5',1),('E5',1)], [('F#5',2),('E5',1)], [('D5',1),('B4',1),('D5',1)], [('F#4',3)],
 [('B4',2),('A4',1)], [('B4',1),('D5',1),('E5',1)], [('E5',2),('F#5',1)], [('E5',3)],
 [('A4',1),('D5',1),('E5',1)], [('F#5',2),('A5',1)], [('B5',1.5),('A5',.5),('F#5',1)], [('D5',3)],
 [('B4',1),('D5',1),('E5',1)], [('E5',1.5),('F#5',.5),('E5',1)], [('D5',3)], [('D5',2),(R,1)],
 [('B5',2),('A5',1)], [('B5',1),('A5',1),('F#5',1)], [('A5',2),('F#5',1)], [('E5',1),('D5',1),('E5',1)],
 [('E5',2),('B4',1)], [('D5',1),('E5',2)], [('F#5',1),('E5',1),('D5',1)], [('E5',3)],
 [('B5',2),('A5',1)], [('B5',1),('D6',1),('B5',1)], [('A5',2),('F#5',1)], [('F#5',1),('E5',1),('D5',1)],
 [('B4',1),('D5',1),('E5',1)], [('E5',1.5),('F#5',.5),('E5',1)], [('D5',3)], [('D5',2),(R,1)],
]
assert len(mel) == len(chords) == 32 and all(abs(sum(d for _,d in b)-3)<1e-9 for b in mel)

total = len(chords) * BAR
N = int(total * SR) + SR
out = np.zeros(N)

def add(sig, t, gain):
    i = int(t * SR); j = min(N, i + len(sig))
    out[i:j] += gain * sig[:j-i]

def accordion(f, dur):
    n = int((dur + 0.08) * SR); t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2*np.pi*5.2*t) * np.clip(t/0.35, 0, 1)
    s = np.zeros(n)
    for det in (1.0, 1.0045):           # musette tremolo: two reeds slightly apart
        ph = 2*np.pi*f*det*np.cumsum(vib)/SR
        for k, a in ((1,1),(2,.55),(3,.38),(4,.22),(5,.15),(6,.08),(7,.05)):
            s += a * np.sin(k*ph)
    env = np.minimum(1, t/0.05) * np.clip((dur + 0.08 - t)/0.12, 0, 1)
    env *= 1 + 0.06*np.sin(2*np.pi*1.3*t)  # bellows breathing
    return s * env / 3

def pluck(f, dur=1.6):
    n = int(dur * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p); y = np.empty(n)
    for i in range(n):
        y[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i+1) % p])
    return y * np.minimum(1, np.arange(n)/40)

cache = {}
def pl(n):
    if n not in cache: cache[n] = pluck(hz(n))
    return cache[n]

t = 0.0
for bi, (ch, bar) in enumerate(zip(chords, mel)):
    v = CH[ch]
    swing = 0.012
    add(pl(v[0]), t, 0.55)                                 # oom
    for b in (1, 2):                                       # pah-pah
        for k, n in enumerate(v[1:]):
            add(pl(n), t + b*BEAT + k*0.012 + swing, 0.20)
    tt = t
    for n, d in bar:
        if n: add(accordion(hz(n), d*BEAT*0.96), tt, 0.32)
        tt += d * BEAT
    t += BAR

# soft accordion chord pad under section B for warmth
t = 16 * BAR
for ch in chords[16:]:
    for n in CH[ch][1:3]:
        add(accordion(hz(n)*2, BAR*0.98), t, 0.05)
    t += BAR

out = out[:int(total*SR)]
# fold tail into start so the loop is seamless
# vintage: vinyl crackle + hiss
crack = np.zeros(len(out)); idx = rng.integers(0, len(out), int(total*9))
crack[idx] = rng.uniform(-1, 1, len(idx)) * rng.uniform(0.02, 0.12, len(idx))
out += crack + rng.normal(0, 0.004, len(out))
out /= np.max(np.abs(out)) * 1.12
pcm = (np.tanh(out*1.3)/np.tanh(1.3) * 0.85 * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('seconds', round(total, 1))
