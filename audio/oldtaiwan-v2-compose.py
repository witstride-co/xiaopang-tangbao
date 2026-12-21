# Original old-Taiwan style waltz, arranged for real-instrument samples (General MIDI).
import sys, random
import mido
random.seed(3)
TPB = 480
BPM = 84
NOTE = {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def m(n): return NOTE[n[:-1]] + 12 * (int(n[-1]) + 1)

CH = {'D':['D','F#','A'], 'Bm':['B','D','F#'], 'G':['G','B','D'], 'A':['A','C#','E'], 'Em':['E','G','B']}
ROOT = {'D':'D2','Bm':'B1','G':'G1','A':'A1','Em':'E2'}
FIFTH = {'D':'A1','Bm':'F#2','G':'D2','A':'E2','Em':'B1'}
GTR = {'D':['F#3','A3','D4'], 'Bm':['F#3','B3','D4'], 'G':['G3','B3','D4'], 'A':['E3','A3','C#4'], 'Em':['E3','G3','B3']}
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
# soft violin (erhu-like) long notes in section B: a chord tone under the melody
vln = ['D5','D5','A4','A4','G4','G4','C#5','C#5','D5','D5','A4','F#4','G4','C#5','A4','A4']

events = []  # (tick, order, msg)
def note(ch, pitch, start, dur, vel):
    s = max(0, int(start * TPB)); e = int((start + dur) * TPB)
    events.append((s, 1, mido.Message('note_on', channel=ch, note=pitch, velocity=max(1, min(127, vel)))))
    events.append((e, 0, mido.Message('note_off', channel=ch, note=pitch, velocity=0)))
def hum(): return random.uniform(-0.015, 0.015)

beat = 0.0
for i, (c, bar) in enumerate(zip(chords, mel)):
    sec_b = i >= 16
    # upright bass: root on 1, alternate to the fifth every other bar
    bn = ROOT[c] if i % 2 == 0 else FIFTH[c]
    note(2, m(bn), beat + hum(), 0.95, 92 + random.randint(-4, 4))
    # nylon guitar "pah-pah" on beats 2 and 3, lightly strummed
    for b in (1, 2):
        for k, n in enumerate(GTR[c]):
            note(1, m(n), beat + b + k * 0.03 + hum(), 0.55, (58 if b == 1 else 50) + random.randint(-4, 4))
    # accordion melody
    t = beat
    for n, d in bar:
        if n:
            note(0, m(n), t + hum(), d * 0.94, (78 if sec_b else 72) + random.randint(-5, 5))
        t += d
    if sec_b:
        note(3, m(vln[i - 16]), beat + 0.02, 2.9, 42)
    beat += 3

mid = mido.MidiFile(ticks_per_beat=TPB)
tr = mido.MidiTrack(); mid.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
tr.append(mido.MetaMessage('time_signature', numerator=3, denominator=4))
for ch, prog, vol, pan, rev in ((0, 21, 100, 70, 50), (1, 24, 92, 50, 40), (2, 32, 76, 64, 25), (3, 40, 70, 84, 70)):
    tr.append(mido.Message('program_change', channel=ch, program=prog))
    tr.append(mido.Message('control_change', channel=ch, control=7, value=vol))
    tr.append(mido.Message('control_change', channel=ch, control=10, value=pan))
    tr.append(mido.Message('control_change', channel=ch, control=91, value=rev))
tr.append(mido.Message('control_change', channel=0, control=1, value=18))   # a touch of accordion vibrato
events.sort(key=lambda x: (x[0], x[1]))
last = 0
for tick, _, msg in events:
    tr.append(msg.copy(time=tick - last)); last = tick
tr.append(mido.MetaMessage('end_of_track', time=max(0, int(beat * TPB) - last)))
mid.save(sys.argv[1])
print('seconds', round(beat * 60 / BPM, 1))
