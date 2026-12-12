# Research log

Dated notes on what was tried and what it showed. Newest first. Keep entries short; the
numbers live in `RESULTS.md` and in the history of that file.

## 2026-12-12 - soundtracks: the source with what was made of it

**The need.** Two uses asked for the same thing. A game needs a pool of songs its editor
can take from; a composing or experiment project needs each source kept with its
renderings, as our own listening tests were (several versions of one tune, side by
side). Both are a folder with one folder for every piece.

**What was decided.** eigenchip makes the pool and does not set which song a scene
plays: that stays with CLIo's editor. Into a game it writes `music.json` only, and by
default only adds. The record of how a version was made (`soundtrack.json`) holds the
settings and a digest of the source, so "older than its source" can be said and a
version made again.

**Context without a schema.** Where a game plays a song is found by walking its files
for keys with "music" in them (`music`, `title_music`, `battle_music`), named by the
nearest name around. On CLIo 3.8.0's demo games this finds scenes, levels, stages,
sims, skirmishes, monsters, characters and the title; derelict's `powered` is found in
an item and a scene. A kind of place that names its music otherwise would be missed;
none is known.

**In the page.** The soundtrack lives in the engine's own file system; the page holds
a copy of every file, so an engine that was stopped and started anew is given it again,
and writes what changed into the real folder where the browser has
`showDirectoryPicker` (Chrome, Edge). Elsewhere: a folder is read through a file field,
and the whole is taken away as a zip. "Keep this version" stores the song as it sounds,
not one made anew from the source - for a recording the two would differ - and records
the settings and the muted voices so that it can be made again.

**The keyboard.** It was already read (notes, and in time); what was lost was touch.
A MIDI velocity v becomes the level round((v - 30) / 10), 1 to 9 - the inverse of what
the tune's `@` means - so 100 is the usual level 7 and nothing changes for notes
without touch. In the song the lead's levels are relative: the hardest note is full.

**Checked** in headless Chromium: begin in a folder, keep three versions of two
pieces, choose, play, open again, change the source (versions reported older), make
again, remove, engine restarted, a game looked at and given the pool, reload and
reopen; without the picker: zip, pool, reopened through the file field. A stand-in MIDI
device: stepped notes at velocities 40, 100, 127, 64 gave levels 1, 7, 9, 3 and a tune
`c4@1 e4 g4@9 c5@3`; recorded in time, three notes on the beat with their levels.

**Not done.** No real folder picker, MIDI keyboard or other browser was tried. A
version's settings are not put back into the page's controls when a piece is opened.
Nobody has listened to a soundtrack made this way as a whole.

## 2026-11-17 - why a voice came bars late, and CLIo 2.2.2

**Asked**: "why eigenchip app reacts with bars delay when a layer is turned on or off
during play?" Because a switch made the whole chip version anew: the page asked Python
for the song without the muted voices, the synthesizer rendered it - two and a half
seconds here for 37 seconds of an orchestral genre, more in the browser - and only then
was the sound swapped, at the same place. Meanwhile the old sound played on. The cure is not a faster
render but none at all: the synthesizer gives every track of a song as its own sound
(`render_tracks`, which adds up to `render_song` to the last bit of a float), the page
starts them together through Web Audio and gives each a volume. In a browser: the lead's
volume is at zero 80 ms after the click and the piece has not stopped.

**CLIo 2.2.2** (four patches, 0021 to 0024): overdrive; detune, filter, room; and for
the game's own composer - songs from a seed and a mood - a sound (`chip`, the default, or
`rich`: the same notes on strings, horn, trumpet, clarinet, plucked strings, a driven
guitar, by mood) and a form (`(A) A A B A B- A A+` for `long`), to be chosen by the
designer for a game, a scene or a dungeon floor so that it keeps one sound. Each rich
voice was set as loud as its chip counterpart by measuring it (three seeds a mood), so
what was balanced stays balanced; plucked voices are left quieter than that, since
matching the loudness of a pluck to a held note makes it far too sharp. Every existing
song of the demo games and of the composer renders exactly as before (21 compared).

## 2026-11-17 - Playhead in the page; the rest of the orchestra; long by arrangement

**The verdict by ear on 0.14.0**: "all last sounds wavs are much more pleasing and usable
as 'chip' game music and sometimes even sounding more advanced - the orchestral is on
good path." Asked: Playhead in (optional, on by default), more orchestral colours,
extension by arrangement; the chip sound kept as an option for CLIo projects that want it.

**Playhead in the page.** Only `src/analysis.js` of Playhead is needed for the tempo (it
stands by itself: `WL.analyse`, `WL.rhythmOf`), 110 kB, fetched when a tune is first
hummed. The recording is analysed in the page (0.1 to 0.6 s for 10 to 25 s of sound in
Node), the tempo taken when it lies between 40 and 220 and the pulse is clear (median
clarity 0.4 or more - Playhead's own threshold, without its ten-second rule, since a hum
is short), and handed to the hum reader, which still fits within a fifth of it. In a
browser, through a made-up microphone: a tune hummed at 138 with 90 set is written down
right (18 or 19 of 19 notes on their sixteenth, from run to run) with Playhead and as
nonsense at 76 without.

**The rest of the orchestra**, with what the synthesizer has: a clarinet is a square wave
(odd partials only) made soft; an oboe a narrow pulse; a trumpet a saw wave whose filter
opens fast, a horn one whose filter opens slowly and not far; plucked strings and a harp
a bright sound whose filter closes at once; a choir a detuned section behind a filter
that rings around one vowel; an organ the `organ` wave in a large room; a bell a sine
that decays. Kettledrums are notes on the root of the chord, not hits.

**Long by arrangement.** A piece gets longer without new notes when its parts come back
differently: without the tune (an introduction), without bass and drums (a breakdown), a
tone higher (a lift). The parts are arranged whole first - the tune is still what the
chords are chosen from, also where it is silent - and then thinned and moved. So a form
can carry marks, and a long version of a plain form is made by rule. What the rule
cannot know is where a piece wants to breathe; it is a first draft of a form, to be
edited.

**The plain chip.** A genre is two things: how the voices are played (riff, pad, stab,
which bass) and what they sound like. The tick keeps the first and drops the second, and
with it everything CLIo has only from 2.3 on.

**Not listened to**: the four new genres, the five new sounds for the tune, any long form.

## 2026-11-17 - Playhead as a judge; an orchestra and a studio

**The verdict by ear on 0.13.0** (as far as it was given): the minor tune in *ambient*
"is nice"; in *soundscape* "the noise is maybe too rough". On the app: the lead "often
seems to be too harsh and maybe sometimes false (tested when humming, good for chiplike
sound)... usually better to turn it off in many cases".

**Can Playhead help, and can that be measured?** Playhead (`eigensoundlab/playhead`)
analyses a sound into tempo and beats, sections, and curves on fixed scales - among them
loudness (LUFS) and a harshness of timbre. It shares no code with eigenchip, so it can
judge what eigenchip makes. Three questions, each with a number:

1. *Does it hear what the ear heard?* The tune alone, in each sound - harshness of
   timbre: the square lead 0.120, strings 0.067, soft 0.026, flute 0.020. The ear said
   the lead is harsh; so does the meter, by a factor of five. The air alone: the
   soundscape's of 0.13 at -29.3 LUFS, the ambient's at -35.4, with the same harshness of
   timbre (0.04): the "rough" noise was the same noise 6 dB louder. The new wind is at
   -35.9. So the meter agrees with the ear both times the ear has spoken, and it says
   *why* differently each time (timbre; level). On whole mixes it hardly moves (0.02 to
   0.04): it is a meter for one voice at a time.
2. *Does the beat come through an arrangement?* Twelve arrangements of one tune with the
   tempo known: Playhead hears it exactly (within 0.5 %) and calls it reliable in eight
   (heroic, rock, metal, industrial, metal march, rock ballad, dark orchestral, acid
   techno), at half in *plain* (no drums; the bass moves by the half bar), at double in
   *doom* (unsure), and not at all in *ambient* and *neon noir* (unsure; there is no beat
   to hear, by intent). Its sections do not find A A B A in pieces this short.
3. *Does it help the hum reader?* The hum reader fits the tempo within a fifth of the one
   set (a wider search cannot tell a beat from half a beat). A synthetic voice at 60, 68,
   80, 92, 104, 116, 132 and 150 bpm with 100 set: right at 80 to 116 (19 of 19 notes),
   wrong outside (1 to 3 of 19). Started from the tempo Playhead hears - within 1 % at
   every one of the eight - it is right at all of them (19, 19, 19, 19, 19, 19, 19, 18).
   So: yes, measurably; one would no longer have to set a tempo before humming. Playhead
   is JavaScript and could run in the page beside the Python. Not built yet, and the
   voice was synthetic and steady.

**An orchestra and a studio.** Strings are not one saw wave: a section is several players
never quite in tune (`detune`: two more oscillators a few cents off, beating slowly),
whose sound opens after the bow has bitten (`filter` moving up over the note), in a hall
(`room`). The same filter moving *down*, with resonance, on a bass in sixteenths is acid.
All three went into CLIo's synthesizer (patch 0022). The filter is a state-variable
low-pass, per note, its cutoff set every 32 samples; a note is rendered once and kept, so
the cost is small. The room is two passes of two echoes - eight arrive, none on a beat.
Filtered voices are far quieter than their volume says (a horn through a 1.5 kHz filter
has lost most of a saw wave's energy), so volumes were again set by measuring each voice
alone.

**Not listened to**: every new sound. **Not built**: slides and accents in the acid line
(they need notes with a level of their own in a voice), Playhead in the page, a tempo
control for converted pieces, extending a piece by arrangement (an intro with fewer
voices, a breakdown, a lift).

## 2026-11-17 - genres: guitars, pads and air

**The verdict by ear on 0.12.0**: all the samples "very good"; the Ode versions have "this
sharper chip sound", the minor tune in *mystery* and the arranged hum "very pleasing".
Asked for next: rock, metal ("doomlike industrial") and similar, and soundscapes.

**What a genre needs that a style did not have.** A style moved the same three things
(bass, arpeggio, drums). A genre changes what the chord voice *is*:

- a **guitar**: root, fifth, octave - no third, so the chord is neither major nor minor
  and nothing fights the tune - low down (from E2; from C2 in doom), struck in a riff.
  What makes it a guitar is distortion, and the synthesizer had none: two saw waves a
  fifth apart are an organ. A soft clipper over the *whole track* (so the two notes
  grind against each other) with a low-pass after it does it; it went into CLIo's
  synthesizer as `"drive"` (the peak stays, the rest comes up to it) and is offered to
  CLIo as a patch. Without it the same song is clean and, as a whole, about 6 dB quieter
  (the doom example: 0.18 against 0.09 RMS).
- a **pad**: the chord held for as long as it lasts, spread wide (root, fifth, the third
  an octave up), half a second or more of attack, a second or more of tail, echo.
- **air**: a noise track written like the bed the audio reader makes from a recording,
  swelling and fading over two bars. In a soundscape a pedal bass on the key note.

**Loudness.** Overdrive brings a track's level up towards its peak: with the volumes of
the styles the metal and doom mixes clipped (peak 1.0) and the guitar and bass buried
the tune. Volumes are now set by measuring each voice alone: tune about 0.12 RMS, guitar
and bass 0.09 to 0.11, drums 0.05 to 0.09; mixes peak below 0.9. This is arithmetic, not
listening.

**Modes.** A dark tune on e with an f in it is E phrygian; the key finder calls it A
minor (the same notes) and begins on C. Finding modes by where a tune leans would turn
Ode (most of it on e) into E phrygian, so modes are not found; they can be chosen. Then
the seven chords are the same, the mode's own chord is home, the chords a step either
side lead into it, and the mode's own colour chord is preferred (F under E phrygian):
`Em | F Em | Em | Em | Em Am | F Em | Em F | Em` for the test tune.

**Not listened to.** Every sound setting here is a first guess.

## 2026-11-17 - form, harmony that moves, moods, a hummed tune

**Harmony.** `expand` chose too few chords (Ode's first bars: C, C, C, C G): a change
cost the same everywhere and nothing asked for one. Now a change is cheap at a bar line
and staying costs a little there, successions have a direction (S to D to T), phrases
end in cadences, the first note of a half bar weighs more and passing notes less, and
the dominant forgives its seventh. Ode alone now gets `C F | G C | F G | C G`.

*What the corpus says*: a tune alone, expanded, against the piece it came from: harmony
0.72 to 0.74, bass recall 0.50 to 0.56 (average over the pieces that have a bass); whole
pieces through `expand` 0.85, unchanged. A sweep over five of the new constants (162
settings) had its twelve best between 0.742 and 0.746: with ten pieces, half of them
written here with one chord to the bar, the measure cannot choose between sensible
settings. They are set by
reasoning, not fitted. The one piece that got *worse* in the number is Ode (0.78 to
0.73): its corpus version has the plainest harmony, C and G by the bar, and the new one
is richer. Which is better is a question for the ear.

**Keys.** The relative minor is now found (crossing: A minor, long tune: D minor, groove:
E minor, also from the tune alone). The trap was a tune that leaves out a step: Ode has
no b and no b flat, so C major and F major hold it equally, and with its first part
ending on d it was taken for D minor. Three things together put it right: Krumhansl and
Kessler's key profiles instead of my own triad weights, less weight on the last note
(a part often ends on a half cadence), and a penalty for a key whose own tonic, third or
fifth never sounds (D minor without an a). A wrong key still spoils everything after it,
so the page lets the key be chosen.

**Humming.** The single-line transcriber follows a hummed line well when the voice sits
on the tempered pitches and badly when it does not: 30 cents flat, and every note flickers
between two semitones. So the voice's own tuning is measured first (autocorrelation pitch
per frame, the wave of a vibrato averaged out, the distance to the nearest note averaged
around the circle over three seconds) and the recording is bent to sit on the notes; this
follows a voice that sinks as it sings. A circular mean over raw frames fails on a wide
vibrato (the turning points of the wave are where the pitch spends its time, and beyond a
quarter tone they wrap to the other side) - hence the averaging over one wave first.
On a synthetic voice (partials under a formant, slides into the notes, vibrato, breaths,
jitter, noise) the tune comes back note for note when it is an octave low, 12 % slow or
fast, 30 cents flat, sinking by a semitone, wavering by 60 cents either way, whistled.
**Not tried: a real voice.** A real hum has less steady pitch within a note, consonants,
and rhythm that drifts; expect wrong notes, which is why it lands on the roll for mending.

**Not built**: count-in or a click while humming; undo on the roll; modulation,
secondary dominants; drums written for meters other than four-four.

## 2026-11-14 - the composer's base

**The verdict by ear on 0.9.0.** The orchestral piece: in the reduction, in the version
on Playhead's beat and in the tune with written parts alike, the base melody can be
heard and the whole is still chaotic - "a partial success". The Basic Pitch version was
"maybe best to identify the melody" (the numbers had said worse: they measure the whole
sound, not the tune). *Ode to Joy* expanded "sounds very good". Decision: leave the
conversion of dense recordings for later and build the composer's tool on `expand`.

**Built**: a tune as text, five styles, chords shown and replaceable, voices muted and
soloed (the song is rendered again with the muted instruments at volume 0; the page
keeps its place in the sound).

**A question left on the table by the author**: what makes music *recognisable* when it
is reduced - without false notes and mud? The work so far suggests an order: the tune's
outline first (all three methods found it, and it was heard in all of them), then the
bass roots and the chord per bar, then the rhythm of the accents, and only then inner
voices. A conversion that kept only what it is sure of, in that order, would be thinner
and truer. Playhead's sections, beats and builds are the natural frame for it: decide
per section what is certain, instead of note by note.

## 2026-11-14 - is a trained transcriber the answer? and an arranger that expands

**The verdict by ear on 0.8.0**: "not yet continuous enough, it still creates more like
cacophony, but it is a small progress."

**Basic Pitch on the two recordings.** Spotify's Basic Pitch (0.4.0, the ONNX model,
default thresholds) was put in place of the `nmf` reader, with everything after it
unchanged. Orchestral piece, harmony / bass / loudness / movement: 0.67 / 0.73 / 0.77 /
0.23 against 0.73 / 0.77 / 0.88 / 0.41 with our own reader; ambient piece 0.47 / 0.48 /
0.62 / 0.31 against 0.63 / 0.64 / 0.79 / 0.40. Its lead for the orchestral piece has the
same outline as ours (A#3 ... C4 D#4 ... A4 C5 A#4) with more stepwise detail, one far
leap, and more repeated notes (36 of 66 moves). So this model is not a shortcut here;
it does confirm the outline of the tune from an independent side. Basic Pitch is a
small, instrument-agnostic model; the published results put the large multi-instrument
models (MT3, YourMT3+) well above it on mixed music. Those were not tried: they are far
too large for the browser and need a GPU to be pleasant.

**Where the cacophony may come from.** If the lead has the right outline, what clashes
is most likely everything else: inner lines and arpeggios played from a transcription
that is least reliable exactly there.

**`expand`.** So an arranger that does not play those notes at all: the tune, and parts
written from the chords the notes are evidence for. On the orchestral piece it finds
B flat, and a bass G, E flat, B flat, F - the same roots the abandoned "bass by
prominence" had found from the sound. Sound against sound it scores far lower (0.54 /
0.44 / 0.70 / 0.20), as it must: it plays what was not played. Whether it is more
*musical* is for ears. On the corpus, see the changelog.

**The same thing for a composer.** A tune alone, expanded: *Ode to Joy* gets C and G
with a D minor before the cadence. That is the "from fewer voices to more" the author
asked about, in its plainest form.

## 2026-11-14 - the janky tune, and the bed

**The verdict by ear on 0.7.0**: "close - but the melody is too janky"; perhaps "an even
longer check and harmonizing after".

**What the jank was.** Listing the lead of the orchestral piece note by note showed three
things. (1) Of 68 moves, 27 were *the same pitch again*, most after a gap of a few
hundredths of a second: held notes that the transcriber had written in pieces (one A#4
in seven). (2) Ten far leaps, in four excursions of about two seconds each: while the
upper line rested, the chain went down two octaves to whatever was prominent there and
came back. (3) A few short notes outside the key (C#, B in a piece in B flat).

**What was done**, all in `eigenchip/audio/melody.py`, after a first line is drawn:
- key: the major scale holding most of the sound (0.85 or more, else none); notes outside
  it count half in the search;
- register: for each note, the weighted median pitch of the first line within eight
  seconds either side; beyond a fifth from it a note loses a tenth of its worth per
  semitone, down to a fifth. Run until the line stops changing (at most twice);
- blips under 0.1 s count nothing;
- `mend`: same-pitch neighbours within 0.3 s are joined unless `struck_again` - the
  cutter's notch test on the pitch's own short-window level.
Result on the piece: 52 notes, 3 far leaps, 19 repeats left (those the test hears as
struck again - they may be a real rhythm; the percussion under them makes it hard to
say). Corpus melody unchanged at 0.81: *Ode to Joy*'s repeated notes survive the mending.

**The cost, measured.** Sound against sound the orchestral piece went from 0.75 / 0.77 /
0.89 / 0.42 to 0.73 / 0.77 / 0.88 / 0.41. A lead that fills every rest with something
plays more of what sounds; a lead that rests is more of a tune. The numbers cannot
tell which is wanted.

**The bed.** In the ambient piece the lasting noise hovers around the level at which a
bed note is written, so the bed was 53 notes of one to six steps, each with a 30 ms
attack: it clicked. Evening the level out over eight steps either side gives 24 notes of
up to two bars; with a slow attack and release and a mild low-pass the movement likeness
rose from 0.31 to 0.40 (the centre of the sound follows the original better, 0.60 to
0.79), loudness unchanged.

**Not done: a level path.** A held note still cannot change level without being struck
again. `c4@2>9>4:16` - levels at even points along the note - would be a small, backward
compatible addition to CLIo's notation and would replace `_spans` altogether.

## 2026-11-14 - a lead line with a memory

**Why.** By the author's ear, on his orchestral recording: better than before, but the
main melody is not followed - "probably because the main orchestral melody is going
through longer time space". Looking at the lead line confirmed it: 80 notes between C#1
and D#6, a quarter of its moves leaps of more than a sixth. The lead was the top of a
"line" that the note-by-note sorting (`voices.py`) had assembled from five registers.

**Two test pieces first.** Nothing in the corpus had this texture. *Long tune*: a melody
in notes of three and four beats in the middle register, an eighth-note figure above it,
held chords, a bass. *Octaves*: a melody doubled an octave higher. Before any change the
whole chain kept 0.00 of either melody (0.50 of the second in any octave).

**Two ways tried.**
- *Frame by frame*: the strongest pitch per frame along a smooth path (the existing `mono`
  reader), with a state for silence and a pull towards a slowly moving register. Finds
  the long tune, but must always follow something: in the gaps of the tune it jumps to
  the figure and back (1.7 notes per melody note, 0.67 of its moves leaps). A preference
  for higher pitches repairs the dense chords and breaks the crossing piece; no setting
  did both.
- *Note by note, but all at once*: the best chain through the transcribed notes, by
  dynamic programming. A chain may rest, so it does not have to fill gaps. This is what
  was built.

**What decides.** Weighing a note by its length and the strength it was transcribed with
follows whatever sounds longest (the pad in *Crossing*). Weighing by *standing* - the
note's prominence in the sound against the most prominent note sounding with it, to the
third power - follows what is heard first. The dense chords then need "the top of a chord
leads" and *Crossing* needs the opposite; a reward for moving by step (a tune walks; a pad
and a broken chord do not) settles both. Over three tone colours: 0.92 of the melodies in
any octave, with 0.03 of moves being leaps. Plucked (decaying) tones remain weak: a long
plucked note fades and the figure really is louder.

**Whole chain, corpus** (`nmf`, `roles-arp`): melody 0.58 → 0.81; bass and harmony
unchanged. Still lost: the round (*Frere Jacques*, 0.12 - which voice of a round is "the"
melody?) and the strict score of *Octaves* (the chain takes the upper octave; 0.83 in any
octave).

**The recordings.** The orchestral lead now runs G2..D5 with 14 % far leaps (26 % before).
Sound against sound the piece is about where it was (harmony 0.76 → 0.75, bass 0.81 →
0.77, loudness 0.89, movement 0.44 → 0.42). The small loss in bass has a plain cause: the
old lead, hopping through the registers, played some of the prominent low notes that one
bass voice cannot carry. With the tune kept above C3 instead of G2 the line is cleaner
still (7 % far leaps) and the bass likeness lower (0.72). Which floor is right is a
question for ears; G2 is the default.

**Tried and not kept: the bass chosen the same way.** The lowest note of each moment is
often not the bass one hears, so the same search was run among the low notes. On the
orchestral piece it found a convincing pedal line (G2, Eb2, Bb1, F2 held for bars) and
harmony and bass likeness rose (0.80, 0.87), but loudness and movement fell (long notes do
not move), the ambient piece got worse in every respect, and *Groove* lost bass (0.66 →
0.53). Prominence built from overtones hears the deepest tones poorly, and with the
notes' own strengths it was no steadier. Left out; the lowest-note bass stays.

**A side effect kept.** Those long bass notes showed that a held note could not follow the
loudness under it: one token says one ramp. Long notes are now cut where the loudness
leaves the straight line (`writers/clio.py`, `_spans`). What is really wanted is a hold
that changes level without striking again - a small addition to CLIo's notation, not
made yet.

## 2026-11-14 - two real recordings, and a way to judge them

**Set-up.** The author supplied two recordings of his own: an orchestral piece (57 s) and
an ambient one (38 s). They are not in the repository. Neither has known notes, so the
note scores cannot be computed, and "judged against what was heard" hides every mistake
of the transcriber. A sound-against-sound comparison was built instead
(`eigenchip/audio/compare.py`): per quarter second, the correlation of the twelve pitch
classes (harmony), of the pitch classes below E3 (bass), of the level (loudness), and of
attack strength and spectral centre (movement). Harmony is weighted by how much tone - not
noise - the original has at that moment; where the chip version is silent it counts as
no likeness. Numbers by `experiments/listen.py`.

**Does the comparison mean anything?** On the corpus, a piece played by the reference
synthesizer against its own chip version scores 0.76-0.99 on harmony (0.89 on average);
against the chip version of another piece 0.00-0.20 (0.09). Loudness and movement are near chance for a wrong
piece too, but they are also low for the right one when the piece has one level
throughout. Table in `RESULTS-audio.md`.

**What the recordings looked like to 0.5.0.** Energy mostly between 55 and 110 Hz. About
one attack a second. Tempo found with confidence 0.2 and notes that do not sit on its
grid. 365 notes heard in one, 40 in the other, with seven seconds of loud rumble at the
start of the ambient piece in which no note was found at all. No effects reported.

**What helped** (as 0.5.0 -> now; orchestral, then ambient):

1. *Following the loudness.* A level from 1 to 9 on every note, from the level of the
   sound at that step. Loudness 0.58 -> 0.83 and 0.68 -> 0.77 at three voices. This needed
   a level in the song notation, which CLIo 2.0 does not have.
2. *More voices.* Five instead of three: bass 0.70 -> 0.81, harmony 0.73 -> 0.76 on the
   orchestral piece. The ambient piece has no more than four lines to give.
3. *A noise track.* Noise is measured as the level of the quieter bins in each
   third-octave band: tones are a few tall bins, noise fills all of them. What lasts a
   third of a second counts, and stretches around drum hits do not. On the ambient piece
   9 % of the energy is such noise; a track on the noise wave that follows its level and
   brightness brings movement from 0.11 to 0.33 (the correlation of the spectral centre
   from 0.2 to 0.6). On the orchestral piece (5 %) it changes nothing and is not written.
4. *Softer note edges* for slow music: about two points of harmony.

**What did not.**

- *The slow reading (`pads`)* was worse than `nmf` on harmony for both recordings (0.67
  against 0.76, 0.61 against 0.64), although both are slow. It stays a choice, not a
  default for slow material.
- *A threshold that follows the music*, so that quiet passages are judged against
  themselves: on the ambient piece harmony 0.64 -> 0.68 and the centre correlation 0.61 ->
  0.88; on the orchestral piece harmony 0.76 -> 0.69 and bass 0.81 -> 0.70; on the corpus
  a point of precision lost. It finds real quiet notes and invents others. Left in as
  `cut_notes(quiet=...)`, off.
- *The effect detector* reported nothing on either recording. Whether there are risers
  in them that it missed cannot be told from here; by ear it is for the author to say.

**Where that leaves it.** Loudness, bass and movement are now mostly there. Harmony is
not: 0.76 and 0.64, against 0.89 on average when the notes are known. What the transcriber
hears in a dense, reverberant recording is the limit, not what the chip can play.

**Caveat.** Two recordings, both by one author, and the settings were chosen while
looking at them. The comparison itself is new and has only been checked against the
synthetic corpus.

## 2026-11-14 - a quality setting, cleaning, and the sounds that are not notes

**Set-up.** Three presets for the spectrogram (step 46 / 23 / 12 ms; 3 / 3 / 4 bins per
semitone; 10 / 16 / 16 rounds of template matching). A rule-based cleaner for note lists
with two strengths. A detector for four effects - riser, fall, swell, impact - tested on
effects made by the reference synthesizer, alone and over corpus pieces. Numbers in
`RESULTS-audio.md`.

**Findings.**

1. *Detail is cheap to give up and dear to buy.* Halving the time costs two points of F1
   (0.88 to 0.86); tripling it gains one (0.89), nearly all of it precision. More rounds of
   template matching beyond sixteen changed nothing. The limit is not resolution.
2. *What cleaning can and cannot do.* Without drums light cleaning changes nothing
   measurable; with drums it lifts precision from 0.60 to 0.64 for a point of recall.
   Strict cleaning reaches 0.71 but drops recall from 0.85 to 0.74. The hope that
   cleaning would let the line separator work on heard notes did not hold: melody kept
   is 0.72 uncleaned, 0.72 light, 0.70 strict. The damaging mistake is a held note cut
   in two, which no rule on the note list can tell from a real repetition.
3. *A sweep is found by reading the picture on a slant.* Along a slanted line a held note
   is only briefly present and a sliding pitch always is, so a low percentile along the
   slant keeps the slide and drops the notes. Two additions were needed before music
   stopped setting it off: subtracting the reading along the opposite slant (wide blobs
   in the bass read the same both ways), and checking that the loudest point really moves
   in every frame (a scale run stands still, then jumps). A first attempt, following the
   centre of gravity of everything that moves, failed on any music at all.
4. *Hiss needs its own rule.* A noise sweep has no line to follow. Its centre is tracked
   in a layer with spectral peaks and anything shorter than a third of a second removed.
   Over drums this is the weakest part: the hiss riser is missed or taken for a swell in
   three of the four scenes.
5. *A swell is a struck note seen in a mirror*: it grows for half a second and is gone in
   a tenth. An *impact* is told from a kick by a low tail that is still fading a second
   later, from a plucked bass note by how noise-like its first instant is, and from a
   drum-and-bass pattern only by coming alone - a rule that will fail on some music.
6. *Results.* Alone, 8 of 8. Over the drone 6, over two tunes with drums 5 and 7, with 3
   wrong reports in all. Nothing reported in 30 renderings of the plain corpus. A tonal
   sweep is reported within about two semitones of where it really is at the reported
   times; the quiet first tenths of a second of a riser are usually cut off.
7. *Effects are worth finding for the notes' sake.* Uncleaned, the eight effects pull note
   precision down to 0.40 / 0.37 / 0.32 on the three scenes. Removing short notes along
   the detected paths (and their second and third partials) gives 0.74 / 0.54 / 0.63.
   With the true positions in place of the detected ones it is 0.74 / 0.54 / 0.65, so the
   detector is not what limits the repair. What remains is the debris of hisses and
   impacts, which the rules catch poorly even when told where to look. Getting the path
   right mattered: a riser reported a third of a second too long was three semitones off
   at its end, and the notes there stayed in.
8. *Cost.* Read at full resolution with eight slants, the sweep search took twice as long
   as everything else together. Twenty looks a second, six slants, and the second
   smallest of nine readings instead of a sorted percentile brought it to a fifth of that
   with the same detections.

**Caveats.** Thresholds were tuned on the same synthetic effects that are reported, so
these are fitted figures, not a test. Real risers are layered, filtered and reverberant.
Sweeps below about 100 Hz are invisible to the slant reading by construction. The CLIo
rendering is a staircase: recognisable, not faithful.

## 2026-11-13 - deep tones, drums, lines, and a melody rule

**Set-up.** The linear spectrogram was replaced by one spaced in pitch (three bins per
semitone, A0 to 5.5 kHz), with a second, 0.74 s window blended in below 55-80 Hz. A slow
reading of the same activations (`pads`), a rule-of-thumb drum detector, and a greedy
line separator were added. A tenth piece, *Deep drone*, tests sustained sound and
sub-bass. Numbers in `RESULTS-audio.md` and `RESULTS.md`.

**What the tables show.**

- *Low notes need time.* At 30-40 Hz a semitone is about 2 Hz wide; a 186 ms window
  cannot separate that, whatever is done afterwards. With the long window the three
  sub-bass notes of the drone piece are found and nothing is invented; without it four or
  five wrong neighbours appear. The long window is kept below 80 Hz only: when it also
  covered the bass register, fast bass lines smeared into their neighbours.
- *Pooling into pitch bins changes what a template must look like.* Low partials are
  wide in this picture and high ones narrow. Templates have to follow that (bumps as wide
  as a spectral peak really is there), but sums of evidence must not: a wide bump gathers
  more, and `peaks` and `mono` drifted an octave down until every bump was given the same
  area. Getting this wrong cost more accuracy than anything else in this round.
- *A phantom bass has no fundamental.* With the range extended downwards, chords were
  increasingly "explained" by one very low note whose overtones are the chord. Scaling
  each activation by the energy at its own fundamental removes most of these.
- *`pads` is a different reading, not a better one.* On the swelling pad it scores 0.90
  where `nmf` scores 0.24, because `nmf` cuts a slow attack into pieces; on every ordinary
  piece it scores near zero, because it ignores anything shorter than 0.4 s.
- *Drums are easy to find and hard to remove.* Flat, quickly fading bursts are drums with
  almost no false alarms on three tone colours, but 18-33% of hits are missed (a hi-hat
  under a snare, for one, is reported as the snare alone). A plucked attack is itself
  a short burst of noise; only a strict flatness threshold keeps plucked notes from
  being heard as snares. Knowing where the kicks are lets the note cutter demand longer
  low notes there, which recovers part of the precision drums cost (0.45 to 0.58 on the
  worst piece).
- *The melody problem of the first entry is solved for clean notes.* A tune moves mostly
  by step, a broken chord only by leap. With that, and with activity weighted up so that
  a pad's top note is not mistaken for a tune, `roles` passes both `crossing` and
  `twinkle`. The round still fails, as it should: it has no single melody.
- *Lines: yes on notes, not yet on sound.* With true channels the lead keeps 0.88 of the
  melody, with none 0.77, with lines found again 0.85. From audio, finding lines changes
  0.73 to 0.72. The separator is fed fragments and ghosts, and a greedy rule cannot
  recover from them. This was expected to be the big win of the round and is not.
- *The new analysis is about two points less accurate on the old pieces* (`nmf`, `band`)
  and several times cheaper. That trade was taken for the browser.

**What the tables cannot show.**

- Soundscapes. *Deep drone* is a soundscape only in the sense of being slow and low. It
  has no pitch glides, no noise sweeps, no evolving timbre - the things that made the
  owner's first real test piece hard. Nothing here follows a riser.
- Real drums. The detector was fitted to three synthetic sounds.
- Whether the lines are musically right; only whether successive notes stay together.

**Next.**

1. Clean the transcription before separating lines (merge fragments, drop ghosts), then
   measure lines from audio again.
2. A description for what is not notes: pitch contours for glides, a noise level over
   time. This needs a target that can play it; CLIo songs cannot slide.
3. Real audio with known notes (BabySlakh, MusicNet), as planned.
4. Hi-hat under snare; remove drums from the sound instead of working around them.

## 2026-11-13 - audio: three transcription baselines

**Set-up.** The corpus played by a small additive synthesizer in four tone colours
(`sine`, `square`, `pluck`, and `band`, where each channel gets its own), transcribed by
`mono`, `peaks` and `nmf`, and compared with the notes that were played (right pitch,
onset within 50 ms). Numbers in `RESULTS-audio.md`.

**What the table shows.**

- *Fixed templates go a long way on clean audio.* `nmf` is ahead in every tone colour.
  `peaks` loses mainly on the pieces with thick chords; a likely cause, not yet checked,
  is that cancelling one note's overtones removes parts of the other notes with it.
- *Pure sines are the hardest colour for summing methods, not the easiest.* With no
  overtones, nothing separates a tone from the octave below it except the missing
  fundamental. Weighting each candidate by the energy at its own fundamental helped
  `mono` and `peaks` a great deal; sines remain their worst colour.
- *Which pitch and when are two different measurements.* A 186 ms window resolves low
  notes but smears time; onsets are taken from a 46 ms analysis instead. Repeated notes
  are invisible in the long window: they are found as a notch in the pitch's own level
  at an onset. This only works because the test notes are let go before the next begins
  (90% of their length). Perfect legato repeats would be merged.
- *Drums are the largest single problem.* On the piece hit hardest, the invented notes
  are of two kinds: short low notes where the kick is (a kick *is* a short low tone), and
  faint notes scattered through the rest. Median-filter separation is applied before
  transcription and removes neither.
- *Lossy compression is harmless* at the bit rates tried, down to 32 kbit/s MP3.
- *Tempo doubling* on the Prelude: even sixteenths have no accent to say where the beat
  is. The fit of tempo to transcribed onsets fixes small errors, not this one.
- *The chain loses the roles, not the notes.* `nmf` transcriptions contain nearly all of
  the melody, yet the arrangers put only about two thirds of it in the lead voice: with
  everything on one channel, `roles` has nothing to choose between and falls back on
  pitch height. `mono`, which hears only the most prominent line, keeps more melody than
  either multi-pitch method - and no bass at all.

**What the table cannot show.**

- Anything about recordings. The synthesizer is dry, in tune and exactly on time; real
  instruments have vibrato, reverberation, soft attacks and overtones that drift. These
  scores are a ceiling.
- Durations beyond the frame measure; note-offs are not scored separately.
- Whether a mistake matters musically: a wrong octave in the bass and a wrong note in the
  tune count the same.

**Next.**

1. Voice separation on the piano roll, so that arrangers get lines instead of one heap.
   This is now the weakest link of the audio chain.
2. Drums: detect and remove kicks before pitch analysis; transcribe kick, snare and hat
   into the drum track instead of ignoring them.
3. A harder test bed: detuned, reverberant, layered renderings, then recordings with
   aligned MIDI.
4. A trained transcription model as an optional reader, on the same table.

## 2026-11-13 - baseline: three arrangers, nine pieces

**Set-up.** `skyline`, `roles`, `roles-arp` at three voices on a sixteenth-note grid,
scored against the quantised source.

**What the table shows.**

- *Neither lead detector is safe.* `skyline` loses the melody completely when a pad sits
  above it (`crossing`). `roles` gets that right but loses the melody completely on
  `twinkle`, where it mistakes the Alberti bass for the tune: a broken chord is
  monophonic, busy and always moving, which is exactly what the heuristic rewards.
- *Arpeggiated chords keep the most.* `roles-arp` retains at least as much of the
  original pitch content as a third melodic line on every piece, and clearly more
  wherever the harmony is thicker than three voices. The cost is in rhythm (the
  accompaniment's own rhythm is replaced by the arpeggio) and in precision (a chord held
  for half a bar sounds notes longer than the source did); both are most visible on
  `waltz` and `frere_jacques`.
- *Three notes per chord is a ceiling.* On `dense_chords` even `roles-arp` keeps under
  two thirds of the pitch content.
- *A round has no single melody.* On `frere_jacques` every method fails the melody
  measure; the measure itself is questionable there.

**What the table cannot show.**

- Damage done by the grid. Scores compare against the *quantised* source, so `triplets`
  scores perfectly although its rhythm has been bent. The quantisation error is reported
  beside each piece but is not part of any score.
- Whether any of it sounds good. Nothing here has been judged by ear.

**Next.**

1. A lead detector that passes both `crossing` and `twinkle` (penalise cyclic,
   low-entropy figures; reward stepwise motion and phrase structure).
2. A measure that compares against the unquantised source.
3. Chord voices of four notes, and chord windows that follow the harmonic rhythm
   instead of a fixed half bar.
