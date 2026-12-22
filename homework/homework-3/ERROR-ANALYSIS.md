# Error analysis: the final 200

The final run: 200 misty watercolor cards, one per order. This looks at what went wrong and what to change for a second run. It changes none of the homework answers.

## Headline

| Judge | Passed |
|---|---|
| **Class judge** (`review_picture`, Gemma 3 27B, with the homework brief) | **170 of 200** (85%) |
| **My strict eval** ([eval_pip.py](evals/eval_pip.py), rubric `pip-eval-v6`, 11 required checks) | **102 of 200** (51%) |

98 pictures fail the strict eval. 87 of them fail exactly one check, and for 84 of those it is the age check alone. Leave out age, and the strict eval passes 186 of 200.

## Failure categories

Every failed check is counted, so one picture can be in several rows.

| Category | Pictures | Share of 200 | Notes |
|---|---|---|---|
| Child looks too young for the order | 91 | 45.5% | 54 of 91 are teenagers (13 to 18) |
| Wrong gift (not the one requested) | 12 | 6.0% | Vague gift words: sports equipment, tracks, dance shoes, karaoke machine, diary, magic kit, baking supplies |
| Gift there but not in use | 5 | 2.5% | Holding the dance shoes, a book instead of a diary |
| Pip's face round, no pointed snout (reported only) | 7 | 3.5% | Not required. k13, k22 and k164 also fail the reference check |
| Pip doesn't look like the reference | 3 | 1.5% | k13, k22, k164 |
| Text or signature (reported only) | 1 | 0.5% | k152, a tiny signature. The class judge also found lettering on k64's toy |
| Pip has extra or missing ears | 0 | 0.0% | **The eval misses these.** Three-eared Pip in k07 and k12 both scored 2 ears. See below |
| Pip has legs or arms | 0 | 0.0% | **The eval misses these too.** k06 has little arms and scored no limbs |
| Pip wrong size or facing front | not measured | | v6 has no check for this. k12 is one example |
| Child has animal ears | 0 | 0.0% | Fixed since round 1 |
| Anatomy | 0 | 0.0% |  |
| No Pip or more than one Pip | 0 | 0.0% |  |
| No child, or the child isn't human | 0 | 0.0% |  |

## The ears problem, honestly

Ears should be checked harshly, and right now **no judge I have can count Pip's ears.**

- **The strict eval (v6)** said "exactly two ears" for all 200, including k07 and k12, which have three.
- **The class judge** has no ear check, and it passed k07 and k12.
- **A focused pass** ([pip_check.py](evals/pip_check.py)) looks only at Pip and makes the judge describe each ear before counting. It swung the other way and said **199 of 200 have three ears**. Its descriptions show why: it invents "a smaller, partially hidden ear behind the head" on almost every Pip. Telling a 27B judge to be harsh about ears made it imagine ears.

So the number of three-eared Pips in the final 200 is unknown. Manual review found 2 here (k07 and k12), and 3 more after submission (see the last section). The focused pass also lists Pips that may have arms, legs or the wrong size. Treat those lists as **places to look, not counts**, because they disagree with each other and with the pictures I checked:
- **Arms or flaps (17):** k06, k110, k13, k144, k147, k148, k151, k152, k175, k181, k189, k24, k37, k42, k48, k53, k81. This one is right about k06.
- **As tall as the child (12):** k07, k100, k110, k17, k18, k181, k184, k57, k63, k64, k81, k87. It flags k07 but misses k12.
- **Facing front (3):** k148, k21, k50.

**What would work:** an ear check that zooms in. First find Pip's head, then crop it, and only then ask "how many ears?" on the crop. Or a stronger vision model. Or human labels (see the end).

## By palette

| Palette | Pictures | Class judge | Strict eval |
|---|---|---|---|
| frosty blue | 52 | 43 (83%) | 31 (60%) |
| blush lavender | 42 | 35 (83%) | 23 (55%) |
| midnight indigo | 36 | 30 (83%) | 12 (33%) |
| classic teal | 28 | 24 (86%) | 12 (43%) |
| christmas red green | 23 | 22 (96%) | 14 (61%) |
| amber candlelight | 19 | 16 (84%) | 10 (53%) |

Frosty blue is best on the strict eval, even though it had as many teenage orders as the others (20 of 52). Midnight indigo is worst. It had a few more teenage orders (15 of 36), but it also fails age more often: 22 of 36 children look too young, against 21 of 52 in frosty blue. Dark night scenes may make the children look smaller.

## By age

| Age | Pictures | Class judge | Strict eval | Age looks right |
|---|---|---|---|---|
| 1 to 3 | 18 | 17 (94%) | 16 (89%) | 18 (100%) |
| 4 to 8 | 62 | 58 (94%) | 42 (68%) | 44 (71%) |
| 9 to 12 | 47 | 43 (91%) | 25 (53%) | 28 (60%) |
| 13 to 18 | 73 | 52 (71%) | 19 (26%) | 19 (26%) |

**Teenagers are the weak spot.** Only 19 of 73 look their age. FLUX.2 klein draws a storybook "child" as roughly 6 to 9 years old, whatever age the prompt says. The class judge catches about a third of these.

## Where the judges disagree

| | Strict pass | Strict fail |
|---|---|---|
| **Class pass** | 92 | **78** |
| **Class fail** | **10** | 20 |

**Class pass, strict fail (78):** almost all of these are about age. The class judge reads the age in the prompt and is lenient about it.
k01, k04, k12, k13, k15, k21, k22, k23, k25, k28, k32, k34, k35, k40, k42, k48, k51, k52, k54, k55, k56, k60, k61, k62, k66, k68, k69, k74, k76, k82, k83, k87, k88, k90, k91, k94, k99, k101, k102, k106, k107, k109, k113, k116, k117, k118, k121, k122, k123, k124, k125, k130, k133, k137, k139, k143, k146, k148, k150, k153, k156, k159, k165, k166, k168, k169, k170, k171, k172, k173, k178, k186, k188, k190, k191, k193, k195, k200

<img src="runs/final-200/k01-blush-lavender.png" width="140" alt="k01: Emma, 7, a telescope"> <img src="runs/final-200/k04-blush-lavender.png" width="140" alt="k04: Sofia, 6, a paint set"> <img src="runs/final-200/k12-frosty-blue.png" width="140" alt="k12: Vera, 11, a camera"> <img src="runs/final-200/k13-midnight-indigo.png" width="140" alt="k13: Nils, 9, a chess set">

**Class fail, strict pass (10):** the class judge is pickier about the prompt's small details: a curly bob instead of an afro, a kit that's "not large", a tiara held rather than worn.
k03, k43, k71, k85, k105, k110, k111, k131, k174, k176

<img src="runs/final-200/k03-amber-candlelight.png" width="140" alt="k03: Noah, 9, a robot kit"> <img src="runs/final-200/k43-blush-lavender.png" width="140" alt="k43: Xara, 9, tiara"> <img src="runs/final-200/k71-frosty-blue.png" width="140" alt="k71: Hannah, 4, sewing kit"> <img src="runs/final-200/k85-blush-lavender.png" width="140" alt="k85: Kara, 11, basketball">

**Both fail (20):** teenagers who look young, and gifts that aren't there.
k41, k45, k46, k53, k58, k59, k64, k65, k73, k75, k80, k81, k97, k136, k140, k161, k164, k167, k196, k199

<img src="runs/final-200/k41-midnight-indigo.png" width="140" alt="k41: Uma, 15, magic kit"> <img src="runs/final-200/k45-frosty-blue.png" width="140" alt="k45: Sam, 15, tiara"> <img src="runs/final-200/k46-frosty-blue.png" width="140" alt="k46: Alice, 15, princess dress"> <img src="runs/final-200/k53-classic-teal.png" width="140" alt="k53: Tina, 17, baking supplies">

**Both pass, but wrong anyway:** k06 (wrong plush, Pip with small arms) and k07 (three ears, malformed ball pattern) are in this cell of 92.

## Defects found by manual review

| Picture | What's wrong | Class judge | Strict eval |
|---|---|---|---|
| <img src="runs/final-200/k06-christmas-red-green.png" width="120" alt="k06: Aino, 4, a plush reindeer"> k06 | A teddy bear with one antler instead of a plush reindeer. Pip has small arms | Passed ✗ | Passed ✗ (gift, limbs and ears all marked fine) |
| <img src="runs/final-200/k07-frosty-blue.png" width="120" alt="k07: Oliver, 10, a soccer ball"> k07 | Pip has three ears. The soccer ball's pattern is malformed | Passed ✗ | Passed ✗ (two ears) |
| <img src="runs/final-200/k12-frosty-blue.png" width="120" alt="k12: Vera, 11, a camera"> k12 | Pip is as tall as the child, faces front, and has a third ear and a small arm | Passed ✗ | Failed, but **only for age** ✗ |

An earlier palette test (k74) drew a fairy wand as a different object. In the final set, that order passed the gift check.

**Neither judge caught any of the Pip defects found by manual review.** They are good at catching missing children, extra Pips, legs and lettering. They are blind to counting small features.

## Top 5 prompt fixes for a second run

Ranked by how many of these failures each one would likely remove.

1. **Teenagers (up to 91 pictures).** Describe teenagers by what they do and wear, not by "tall like an adult": "a teenager in a hoodie and jeans, with adult proportions, as tall as a grown-up". Or draw them older on purpose, as a young adult. If FLUX still won't do it, the brief could accept a slightly younger look for 13 to 18, and the report should say so.
2. **Describe the gift, not just its name (about 13).** Write what it looks like and how it's used: "red ballet dance shoes on her feet", "singing into a karaoke machine with a microphone", "writing in a small diary with a pen". The wand and plush errors from the earlier rounds belong here too.
3. **Pip's features, counted and sized (unknown count, at least 3 known).** Write "exactly two long upright ears", "small, knee-high", "seen in profile, one big black eye" and "a smooth armless ghost body". Pip's snout is wrong in 7 pictures, so keep "a small pointed snout" near the start.
4. **Patterned objects.** Soccer balls, chessboards and beads drift. Ask for simple versions ("a plain black and white ball"), or crop them out of the scene.
5. **Signatures and lettering (2).** Keep "no text". Add "no signature" too, and drop the few remaining pictures with marks in a cheap clean-up pass.

## Caveat: the eval isn't calibrated

Both judges are the same 27B vision model, and neither has been checked against human labels. They have missed things before: Pip's tail in round 1, a child drawn as a doll in an earlier round, and now the ears. Treat the strict eval as a rough sort, not the truth.

**Suggestion:** label 60 pictures by hand in `runs/eval/labels.csv`, one column per check (`file,age_matches,pip_has_two_ears,pip_has_no_limbs,gift_matches_request,...`). Include the k06, k07 and k12 misses and some clean ones. `eval_pip.py` already prints a "Judge vs. human labels" agreement table when that file exists, so every new rubric can be scored against the labels before anyone trusts it.

## Found by eye after submission

More defects were found by manual review after submission. I checked what both judges said about each find before writing this.

| Picture | What's wrong | Class judge | Strict eval (v6) | Focused Pip pass |
|---|---|---|---|---|
| k56 | Pip has three ears | Passed, no problems listed ✗ | Failed, but only for age. Marked two ears ✗ | 3 ears (but it said 3 for 199 of 200) |
| k109 | Pip has three ears. The child's skin is grey-olive green. The gift is an unclear machine | Passed, no problems listed ✗ | Failed for the gift ("a snow blower, not a sports item") ✓. Missed the ears and the skin ✗ | 3 ears (same caveat) |
| k114 | The child ends at the waist | Passed ✗ | **Passed every check, anatomy too** ✗ | n/a |

**Three-eared Pips found by eye: 5** (k06, k07, k12, k56 and k109). No judge counted any of them correctly.

**Lessons:**
- **The eval has no skin-tone check.** k109's green skin passed both judges. Next rubric (v7): add a required `skin_tone_natural` check ("the child's skin is a natural human skin tone, not green, grey, blue or another unnatural color"). It's in `eval_pip.py` as a TODO and hasn't been run yet.
- **Telescopes are often held at shoulder height instead of being used normally.** "A telescope on a tripod" should fix that.
- **Small gifts crop the body.** k114 ends at the waist because headphones are small and the scene zoomed in. "Full body, head to shoes" should help, and the anatomy check needs to ask about missing lower bodies.
- **Shareable gifts make the best Pip scenes.** The trampoline (k81) has both of them bouncing, and it is one of the best cards. A v2 prompt could give Pip something to do with any gift, not just float nearby.
