# Critique: 01-zarf (9x16)

Sound column: no SFX by owner's rule (real recording only). Scored on cuts landing on the measured
waltz bars and the -14 LUFS master.

## Round 1
| hook | read | motion | variety | brand | sync | min |
|  7   |  7   |   6    |    8    |   8   |  7   |  6  |

Worst three:
1. [beats 9.7-10.1] Whip: phones 1150 px apart, the middle of the frame is empty ivory for ~4 frames -> reads as two half-moves -> spacing 880 px so both phones share the frame, window 9.70-10.06.
2. [beats 1-5] The "breathe" push scales about the seal, so the phone's top climbs into "açılır." and the gold underline touches the bezel -> pivot the breathe at the phone's foot (PX, PY+SH).
3. [beats 5-8] Home plays at real speed: countdown and YANIT only appear at beat 8, the "RSVP" line has nothing to point at -> play home frames x1.5 (45 fps) so they are in by beat 7.
Also: [beat 12] first plum frame is empty -> "Kendi" starts at 11.9 so the downbeat frame shows it landing.

Checks failed: whip with empty middle.
Verdict: ANOTHER ROUND

## Round 2
| hook | read | motion | variety | brand | sync | min |
|  7   |  7   |   8    |    8    |   8   |  7   |  7  |

Worst three:
1. [beats -0.75-0] Frame 0 is the close-up envelope but no type yet; the line only starts ~0.2 s in -> the thumb has nothing to read on the first frames -> "Gerçek" starts at -0.86 so it is already rising on frame 0, rest staggered by 0.22.
2. [beats 8-10] "Misafirlerinizin gerçekten kullanacağı dört sayfa": the 21-char middle line shrinks the whole block to ~85 px, smallest type in the film -> 4 lines at max 100 px from y 192 (still clear of the phone at 620).
3. [sync] 8/11 hits within 20 ms; b5 home +27.9 ms, b1 tap +21.1 ms, b8 pages -20.2 ms (rubato waltz vs fitted grid) -> CUT.tap 1.026, CUT.home 5.035, CUT.pages 7.975.

Checks failed: none (whip now pans with both phones on screen; longest gap: signature hold beats 14.6-16.7, 1.7 s, intended).
Verdict: ANOTHER ROUND

## Round 3
| hook | read | motion | variety | brand | sync | min |
|  8   |  8   |   8    |    8    |   9   |  9   |  8  |

Evidence: frame 0 = real sealed envelope at 2x with "Gerçek" already rising; every line readable on phone_9x16_p1;
cuts land on bars (sync.py 11/11 within 20 ms, median 3.8 ms); new event every <=1.6 s until the signature;
colours #2b1526/#faf7f0/#d0ae6a, Archivo 800 + DM Sans, ğ/ç/ü/â render in the film's own faces; every screen is a real recording.
Worst three (remaining, minor):
1. [beats 8-10] 4th line "dört sayfa" sits ~10 px above the bezel -> max 96 px, top 184 (applied).
2. [beats 8-10] page pushes are 0.22 beat with heavy motion blur; pages read only once settled (~0.45 s each) -> acceptable at waltz pace; next cut could give each page a full bar.
3. [beats -0.75-0] frame 0 type sits over the zoomed screen's flowers; readable, but a cleaner hook would hold type until the phone clears.
Checks failed: none. End signature holds beats 14.6-16.7 (1.7 s), last frame = logo + bkestudio.com/tr.
Verdict: READY

Post-encode check (frame pulled from final.mp4 at 3.4 s): the breathe push pivoted on the phone's foot, so its top
climbed into "açılır." -> pivot moved to the phone's top edge (PX, PY); strip 3.0-5.6 s re-checked clean; re-rendered.
