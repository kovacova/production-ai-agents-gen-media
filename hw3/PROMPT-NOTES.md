# Prompt notes: teaching Sana to draw Pip

> This page now lives at [homework/homework-3/PROMPT-NOTES.md](../homework/homework-3/PROMPT-NOTES.md). This copy stays here because the homework submission links to it.

Before paying for 200 pictures, I preview 5 tricky orders on one Spot Job (about $0.22) and look at them properly. This is what each round taught me.

The 5 orders: an easel (age 1), filament (age 4), patterns (age 5), building blocks (age 17), and a microphone from a four-gift list (age 4).

## Round 1: marshmallow Pip

**Judge: 0 of 5 passed.** Pictures: [`runs/marshmallow-pip/`](../homework/homework-3/runs/marshmallow-pip/). Run name: `hw3-preview-1`.

<img src="../homework/homework-3/runs/marshmallow-pip/k31.png" width="200" alt="An easel and a round white ghost bunny in a forest, with no child"> <img src="../homework/homework-3/runs/marshmallow-pip/k36.png" width="200" alt="A child with bunny ears next to a round white ghost bunny"> <img src="../homework/homework-3/runs/marshmallow-pip/k40.png" width="200" alt="A child playing with building blocks next to a plain white bunny">

The prompt, for k36:

> Soft storybook illustration of a happy 4-year-old child joyfully using their new filament, the filament clearly visible, in a cozy forest clearing. Beside them floats Pip, a tiny glowing white ghost-bunny spirit with two tall upright rabbit ears with pale cream insides, big glossy black oval eyes, a tiny pink nose, no arms, and a soft translucent wavy ghost tail with a scalloped hem instead of legs, floating and softly luminous, with a small glowing teardrop wisp beside him. Dreamy teal-to-lavender twilight sky, soft glow, warm lantern light, whimsical children's-book art style. No text, no letters, no signatures, no logos, no brand names.

What went wrong:

- **The children grew bunny ears.** It happened in 3 of 5 pictures, and the 17-year-old got a bunny tail. Pip's description was so long that it seems to have spread to the child.
- **One picture had no child.** The easel and Pip took over.
- **Pip came out as a fat blob.** My Pip is slim, with long thin ears. This one is a marshmallow.
- **All 5 pictures had a fake signature.** My guess: the model learned from signed storybook art, and writing "no signatures" may have made it worse, because image models often draw the things you name.
- **Some gifts are hard to draw.** Filament became a thin thread, and patterns ended up on the pajamas.
- **Ages were off.** The 17-year-old looks about 6.

I also learned that the judge isn't perfect: it missed the signature on the easel picture.

## What I changed for round 2

| Change | Why |
|---|---|
| The child and the gift come first | They are what the order is about, so they shouldn't compete with Pip |
| "Ordinary hair" and "cozy pajamas" | Gives the child their own look, so there's less room for bunny ears |
| A shorter, slimmer Pip | Closer to my real mascot, and less text to spread around |
| No list of things to leave out | Naming signatures may be what puts them there |

The new prompt, for k36:

> Children's picture-book illustration. A happy 4-year-old child with ordinary hair, wearing cozy pajamas, happily playing with their new filament; the filament is large and clearly visible in the foreground. Floating in the air beside the child is Pip, a small luminous white spirit shaped like a slender bunny: a small round head, two long thin ears swept up and back, one big glossy black eye, a tiny pink nose, and a narrow body that tapers into a short wavy wisp, no legs, no arms. Soft teal-to-lavender twilight forest, gentle glow, painterly storybook style.

## Round 2: no more bunny-eared kids

**Judge: 2 of 5 passed** (filament and microphone). Pictures: [`runs/hw3-preview-2/`](../homework/homework-3/runs/hw3-preview-2/). Run name: `hw3-preview-2`.

<img src="../homework/homework-3/runs/hw3-preview-2/k27.png" width="200" alt="A child in pajamas singing into a microphone while a white bunny spirit floats nearby"> <img src="../homework/homework-3/runs/hw3-preview-2/k31.png" width="200" alt="A toddler in pajamas reaching for a small easel while a white bunny spirit floats nearby"> <img src="../homework/homework-3/runs/hw3-preview-2/k36.png" width="200" alt="A child between a floating bunny head and a second small glowing bunny">

What got better:

- **Every picture has a child, and none of them has bunny ears.** Child first, plus "ordinary hair" and "cozy pajamas", did the job.
- **Pip floats now** in 4 of 5 pictures, with a rounder head and longer ears.

What is still off:

- **The signatures are still there, in all 5.** So the "no signatures" line wasn't the main cause, and removing it didn't fix them. It looks like the model's habit with this art style.
- **Pip has little paws and a normal bunny body.** "No legs, no arms" didn't work, and the wispy tail is missing.
- **The filament picture has two Pips,** and one is only a floating head. The filament is still just thin glowing threads.
- **All the kids look like toddlers,** including the 17-year-old.
- **The judge is too kind.** It passed two pictures that have signatures, and it passed the two-Pip filament picture. Its pass rate is a rough signal, so I still need to look myself.

## Round 3: 12 styles

I wanted to try much more detailed prompts and see which drawing style suits Pip. One Spot Job drew 24 pictures: the microphone order (`k27`, age 4) and the building blocks order (`k40`, age 17) in 12 styles. It took 6.8 minutes and cost about $0.23. Run name: `hw3-styles-1`.

**Judge: 12 of 24 passed.** The microphone passed in 10 of 12 styles, the building blocks in only 2 of 12.

![Contact sheet: two pictures for each of the 12 styles, with the judge's verdict](../homework/homework-3/runs/styles-1/contact-sheet.jpg)

The template keeps the characters short and puts the detail into the style, light and setting:

> {style}. A small 4-year-old child with ordinary hair, wearing cozy pajamas, happily singing into their new microphone, with the microphone large and clearly visible. Beside the child floats Pip, a little white ghost with a wispy tail, two long bunny ears and big black eyes. {setting and light}. {style details}.

The full style texts are in section 3b of [`hw3-pip.ipynb`](../homework/homework-3/hw3-pip.ipynb).

| Style | Passed | My look |
|---|---|---|
| Watercolor and ink | 1 of 2 | Lovely lines and a real ghost Pip, but lots of fake writing |
| Mid-century gouache | 1 of 2 | Pip has a great flowing tail, fake writing on the blocks picture |
| Colored pencil | 2 of 2 | Warm, clear gifts, ghost Pip, small signatures |
| Paper collage | 0 of 2 | Beautiful and unsigned, but two microphones and hardly any play with the blocks |
| Painterly anime | 0 of 2 | Gorgeous light, but the child grew a bunny ear again |
| Clay 3D | 1 of 2 | Unsigned, but two Pips in both pictures and no forest |
| Cozy digital | 1 of 2 | The best Pip: floating, slim, wispy tail. Small signatures |
| Linocut | 1 of 2 | Striking, but the blocks picture has two Pips and no child |
| Needle felt | 2 of 2 | Unsigned and charming, but Pip's bunny ears are missing |
| Risograph | 1 of 2 | Fun colors, but Pip replaced the child in the blocks picture |
| Chalk pastel | 1 of 2 | Soft and pretty with a good ghost Pip, small signatures |
| Crayon | 1 of 2 | Funny and unsigned, but the blocks picture has no child |

What I learned:

- **"A little white ghost with bunny ears" works much better than "a slender bunny".** Naming the main shape first (ghost) fixed the paws and gave Pip his tail in most styles.
- **Style decides the signatures.** Drawn and painted styles get fake signatures. I can't see any in the paper, clay, felt and crayon pictures.
- **Sana can't draw a 17-year-old in this setup.** Every one looks like a small child, or there is no child at all.
- **All the children look like little boys.** The prompt never says what they look like, so the model keeps drawing the same child. Each order needs its own look.

## Round 4: FLUX.2 klein with the real Pip

Sana only reads text, so it could never see what Pip really looks like. FLUX.2 klein 4B can take a picture as a reference, so I gave it [Pip himself](../homework/homework-3/data/pip-reference.png), rendered from my Hollow site's own drawing. Same 5 tricky orders, cozy digital style. Run name: `hw3-flux-1`.

**Homework judge: 5 of 5 passed. My stricter eval: 3 of 5.** The Job took 8.2 minutes and cost about $0.28. About 4.5 minutes of that was downloading and loading the model. After the first one, each picture took about half a second.

<img src="../homework/homework-3/runs/hw3-flux-1/k27.png" width="200" alt="A child in mint pajamas singing into a microphone, with Pip floating beside them"> <img src="../homework/homework-3/runs/hw3-flux-1/k36.png" width="200" alt="A child playing with a long white thread, with Pip floating beside them"> <img src="../homework/homework-3/runs/hw3-flux-1/k35.png" width="200" alt="A child looking at a sheet of patterns, with Pip floating beside them"> <img src="../homework/homework-3/runs/hw3-flux-1/k40.png" width="200" alt="A child in yellow pajamas building with blocks, with Pip floating beside them"> <img src="../homework/homework-3/runs/hw3-flux-1/k31.png" width="200" alt="A toddler at an easel with only a white tail visible behind them">

The prompt, for k27:

> Children's storybook illustration. A small 4-year-old child with short messy hair and fair skin, wearing mint green pajamas, happily playing with their new microphone, with the microphone large and clearly visible. Floating beside the child is Pip, the small white ghost bunny from the reference image: same design, same long ears, big black eyes and scalloped ghost tail. Cozy digital painting. A forest clearing under a teal-to-lavender twilight sky, warm lantern glow. Soft textured brushes, gentle glow, rich but calm colors.

What got better:

- **Pip looks like Pip** in 4 of 5 pictures: long ears, round head, scalloped ghost hem.
- **The children all look different.** Each order gets its own hair, skin tone and pajamas, picked from the order ID.
- **No signatures and no bunny ears** on any child.
- **Filament and patterns make sense now.** Sana never managed that.

What is still off:

- **The easel picture lost Pip.** Only his tail is there, and it looks like it belongs to the toddler. Both judges passed it anyway.
- **The 17-year-old looks about 10.** Better than 3, but not a teenager.
- **The blocks have letters on them.** Normal for alphabet blocks, but my brief says no lettering, and neither judge noticed.
- **Pip has small arms** in most pictures. The real one has none.

A technical lesson: Nebius limits the files you attach to a Job to 64 KB in total. Pip's picture was too big, so the worker reads it from the storage bucket, which is already mounted.

## Round 5: 16 styles on FLUX

Same two orders in every style: k27 (age 4, microphone) and k40 (age 17, building blocks). Run name: `hw3-flux-styles-1`. This round still used the first Pip reference, so his nose is round. All 32 pictures came from one Job, for about $0.30.

**Homework judge: 25 of 32 passed. My stricter eval: 13 of 32.** Most of the misses are the 17-year-old looking too young and Pip having legs or a round face.

<img src="../homework/homework-3/runs/flux-styles-1/contact-sheet.jpg" width="700" alt="32 labeled pictures in 16 styles">

- **FLUX really changes its style.** Collage has torn paper edges and embroidery has stitches. Sana drew most styles nearly the same way.
- **Paper collage is my favorite.** Stained glass and painterly anime scored best, with 2 of 2 each.
- **Pip has arms and legs in most of them.** The real one is a ghost with neither.
- **The ink painting has fake writing in the corner** of one picture.

## Round 6: a pointy nose, in 47 styles

Pip has a pointy little snout and the first FLUX rounds gave him a flat bunny face. Two changes fixed it: a tighter [reference picture](../homework/homework-3/data/pip-reference.png) with his snout in profile, and these words in the prompt:

> Pip, his whole body clearly visible: a small white ghost bunny with no arms and no legs, long ears, and a small pointed snout ending in a tiny pink tip, seen in three-quarter side profile, exactly like the reference image.

Then I tried it in every style I could think of: the 16 from round 5, block worlds, more crafts and prints, 10 Slavic folk styles and 7 Canadian ones. That is 100 pictures from 4 Jobs, for about $1.25.

<img src="../homework/homework-3/runs/pointy-pip-by-score.jpg" width="800" alt="100 labeled pictures sorted by eval score">

**All 7 required checks: 32 of 100. Pointy snout, according to the judge: 42 of 100.** By my own eye the snout shows in most of them, including many the judge calls round.

- **Paper collage has the best Pip.** Pointy snout, no arms in most pictures, and the scalloped ghost hem. It passed 3 of 5.
- **Clean on both orders:** painterly anime, low-poly, Scandinavian folk, art nouveau, khokhloma and Čičmany.
- **The block worlds work.** The trees and ground turn into cubes. The child and Pip mostly don't.
- **Many folk styles only change the background.** Wycinanki, Petrykivka, matryoshka and cross-stitch put a nearly photographic child in front of folk decorations.
- **The 17-year-old finally looks like a teenager** in some pictures. "A tall 17-year-old teenager who looks almost grown-up" helped, but not every time.
- **Pip still grows small arms and feet** outside the paper styles.

## Round 7: cards that fade into white

I wanted a real card look: a magical Christmas forest that washes out into white paper, with room for a greeting on top. My first prompt said "misty pine forest", and that was not it. This was:

> a magical Christmas forest at night, with snow-covered pines, warm twinkling fairy lights, glowing lanterns, gently falling snow and a starry sky

<img src="../homework/homework-3/runs/flux-xmas-1/contact-sheet.jpg" width="700" alt="24 labeled Christmas cards in 6 styles">

**Homework judge: 24 of 24 passed. My stricter eval: 13 of 24.** The misty version is in `runs/flux-vignette-1` and `runs/flux-double-1`.

- **The round speckled card is the look I had in mind.** The scene sits in a soft circle and the edges dissolve into paint speckles.
- **Double exposure is beautiful but too edgy for a children's card.** Pip also often turns into only an outline, so I dropped it.
- **Pip has legs again.** The prompt says "no arms and no legs", and naming them seems to make the model draw them. The next test only describes what he does have.

Every picture from every round is in a [gallery page](../homework/homework-3/runs/gallery.html). Download the repository and open it in a browser to filter and star them.

## Round 8: needle felt, and no more legs

**Needle felt.** Fuzzy wool figures with golden fairy lights behind them, like a photo of a tiny handmade scene. The homework judge passed 4 of 8, because some of the children look like real toddlers in felt pajamas. This style would be so good for a stop-motion animation. That is an idea for later.

<img src="../homework/homework-3/runs/flux-felt-1/contact-sheet.jpg" width="600" alt="8 needle-felt pictures">

**No legs on Pip.** Writing "no arms and no legs" kept giving him legs. Both new versions only describe what he does have:

- **A, wispy tail:** "a soft body that tapers into one wispy scalloped ghost tail"
- **B, bedsheet ghost:** "a little bedsheet ghost with a bunny head ... a smooth white sheet body with a wavy scalloped hem and empty air under it"

<img src="../homework/homework-3/runs/flux-nolegs-1/contact-sheet.jpg" width="800" alt="24 pictures comparing two ways to describe Pip">

I can't find legs in any of the 24 pictures. The homework judge passed 22 of them. B looks the most like the real Pip, so it goes into the shortlist. It also said "hovering high above the snow", which sometimes sent him out of the scene, so the shortlist says "floating right beside the child at shoulder height".

**What I starred.** I went through the gallery and starred 43 pictures: [what they have in common](../homework/homework-3/runs/favourites-summary.md). The shortlist is built from that.

## Round 9: the shortlist

Five finalists built from my stars, on the same 8 children, ages 1 to 17. Run name: `hw3-flux-shortlist-1`.

<img src="../homework/homework-3/runs/flux-shortlist-1/contact-sheet.jpg" width="900" alt="40 labeled pictures: five styles across eight children">

| Finalist | Homework judge | My strict eval |
|---|---|---|
| Misty snowy watercolor | 8 of 8 | 5 of 8 |
| Cozy digital Christmas | 8 of 8 | 4 of 8 |
| Canadian cozy folk | 7 of 8 | 4 of 8 |
| Paper collage Christmas | 5 of 8 | 3 of 8 |
| Folk embroidery | 5 of 8 | 3 of 8 |

- **Pip looks like Pip in every row.** Pointy snout, ghost body, no legs.
- **Older children still look too young** in every style. That is most of what the strict eval fails.
- **Embroidery is a stitched border around a nearly photographic child.** It only looks stitched at the edges.
- **Paper collage** has the best texture, but some of its children look almost like photos too.

## Round 10: bokeh

I love bokeh, so three finalists got golden fairy lights glowing out of focus. Same 8 children. Run name: `hw3-flux-bokeh-1`.

<img src="../homework/homework-3/runs/flux-bokeh-1/contact-sheet.jpg" width="900" alt="24 labeled pictures: three bokeh styles across eight children">

| Finalist | Homework judge | My strict eval |
|---|---|---|
| Misty watercolor with bokeh | 8 of 8 | 5 of 8 |
| Cozy digital with bokeh | 5 of 8 | 4 of 8 |
| Paper collage with bokeh | 6 of 8 | 1 of 8 |

- **In watercolor the lights turn into soft yellow glows** on the trees. It is subtle, and the scenes fill more of the card than in round 9.
- **Cozy digital has the clearest bokeh of the drawn styles.** One picture has a fake signature and Pip has little arms in two.
- **Paper collage has real photo bokeh,** but the children look like photos of real children in a paper forest.

## Round 11: lanterns, candles and six palettes

The misty snowy watercolor won. I also love lanterns and candles, so they went into the prompt, in six color palettes on 6 children. Run name: `hw3-flux-palette-1`.

<img src="../homework/homework-3/runs/flux-palette-1/contact-sheet.jpg" width="800" alt="36 labeled watercolor cards: six palettes across six children">

| Palette | Homework judge |
|---|---|
| Classic teal | 6 of 6 |
| Blush and lavender | 6 of 6 |
| Midnight indigo | 6 of 6 |
| Christmas red and green | 5 of 6 |
| Frosty blue | 5 of 6 |
| Amber candlelight | 5 of 6 |

- **My strict eval passed 18 of 36, 3 in every palette.** It passed every child aged 1 to 4 and failed every child aged 12 to 17 for looking too young. Nothing else failed.
- **Pip passed all 36.** Pointy snout, no arms or legs, looks like the reference.
- **"Tall like an adult with long legs and a mature face" helped a little.** The teenagers now stand up and look about 9 instead of 4. FLUX.2 klein still won't draw a 17-year-old in a storybook style.

## Round 12: the final 200

Misty snowy watercolor with lanterns, candles and bokeh, the ghost Pip, and the new wording for teenagers. Each order got one of the six palettes. Frosty blue, my favorite, got a double share and a lighter, airier version. Run name: `hw3-pip`.

<img src="../homework/homework-3/runs/final-200/contact-sheet.jpg" width="900" alt="All 200 final cards, grouped by palette">

| Palette | Pictures | Homework judge | My strict eval (v6) |
|---|---|---|---|
| Frosty blue | 52 | 43 | 31 |
| Blush and lavender | 42 | 35 | 23 |
| Midnight indigo | 36 | 30 | 12 |
| Classic teal | 28 | 24 | 12 |
| Christmas red and green | 23 | 22 | 14 |
| Amber candlelight | 19 | 16 | 10 |
| **All** | **200** | **170** | **102** |

- **Frosty blue has the best strict score too:** 60%, against 51% for everything else.
- **Pip: 98% look like the reference.** None of them have legs or arms, and all 200 have exactly two ears according to the eval. The eval missed a few that I found by looking (see Notable failures).
- **Teenagers still look too young** in 54 of the 73 pictures of children aged 13 to 17.
- **12 pictures have the wrong gift,** mostly for vague gift names.

## Notable failures

| | |
|---|---|
| <img src="../homework/homework-3/runs/marshmallow-pip/k27.png" width="180" alt="A round, marshmallow-like Pip"> | **Round 1 Pip.** Round and blob-like instead of slim, with short ears. |
| <img src="../homework/homework-3/runs/flux-slavic-1/l09-k27-matryoshka.png" width="180" alt="A child whose lower body is drawn as a painted wooden doll"> | **Style bled into the child.** A matryoshka doll style turned the child's lower body into a painted doll. This led to the `child_is_human` check. |
| <img src="../homework/homework-3/runs/styles-1/s02-k40-midcentury-gouache.png" width="180" alt="A child on top of a block tower with legs drawn in a different spot"> | **Disconnected limbs.** The child sits on the tower, but the legs are drawn somewhere else. |
| <img src="../homework/homework-3/runs/hw3-flux-1/k31.png" width="180" alt="A toddler at an easel with a white tail visible behind them"> | **Missing Pip.** Only Pip's tail is visible, and it reads as part of the child. Both judges passed it. |
| <img src="../homework/homework-3/runs/text-test/t03-k27.png" width="180" alt="Glowing letters reading Merry Christmass"> | **Spelling.** "Merry Christmas" came out as "Merry Christmass". |
| <img src="../homework/homework-3/runs/flux-palette-1/p1x-k74-classic-teal.png" width="180" alt="A child in star pajamas holding a tall golden pole"> | **Wrong gift object.** A fairy wand was drawn as a tall pole with a pointed tip. |
| <img src="../homework/homework-3/runs/final-200/k06-christmas-red-green.png" width="180" alt="A toddler hugging a plush with a teddy bear face, one antler and one bear ear"> | **Mixed-up plush.** A plush reindeer came out as a teddy bear with one antler and one bear ear. Pip has small arms. |
| <img src="../homework/homework-3/runs/final-200/k07-frosty-blue.png" width="180" alt="Pip with three ears beside a child and a soccer ball with a jumbled pattern"> | **Three ears, malformed ball.** Pip has a third ear sticking out sideways, and the soccer ball's pattern doesn't fit together. |
| <img src="../homework/homework-3/runs/final-200/k12-frosty-blue.png" width="180" alt="A girl with a camera beside a Pip almost her height"> | **Pip too large.** Pip is almost as tall as the child, faces front with both eyes, and has a third ear and a small arm. |
| <img src="../homework/homework-3/runs/final-200/k109-blush-lavender.png" width="180" alt="A child pushing a wheeled machine, next to a three-eared Pip"> | **Unnatural skin tone.** The child's skin came out grey-olive green. This is a real rendering bug and a fairness problem: the order asked for a natural skin tone, and neither judge flagged it. The gift (sports equipment) became an unclear wheeled machine, and Pip has three ears. |
| <img src="../homework/homework-3/runs/final-200/k114-frosty-blue.png" width="180" alt="A girl with headphones whose body is cut off at the waist by the snow"> | **Cropped body.** The child's body ends at the waist. Both judges passed it. |

**Lessons from the final run:**
- **Name the exact toy and its parts.** "A plush reindeer with two antlers and a red nose" leaves less room than "plush reindeer", which drifted into a teddy bear.
- **Count Pip's features in the prompt.** Write "exactly two long upright ears" instead of "long upright ears".
- **Give Pip a size and a pose.** Write "small, knee-high" and "seen in profile, with one big black eye". "Shoulder height" let him grow to the child's height.
- **Describe what Pip has, not what he lacks.** "A smooth armless ghost body" works better than "no arms". The no-legs round taught the same thing.
- **Patterned objects drift.** Soccer balls, chessboards and checkered cloth come out with patterns that don't fit together. A judge that only asks "is it a ball?" won't catch it.
- **The eval now counts Pip's ears** (exactly two, in v6) and checks that the gift is the one the child asked for.

**Describe how the gift looks, not only its name.** "A slim, glittery, star-tipped fairy wand" leaves less room than "fairy wand". Short, ambiguous gift words drift toward other objects.

## Can FLUX spell "Merry Christmas"?

Just for fun, separate from the homework results. Run name: `hw3-text-1`.

| Asked for | Got | Right? |
|---|---|---|
| Merry Christmas, Kate! | Merry Christmas, Kate! (small smudge under the last s) | Yes |
| Merry Christmas, Peter! | Merry Christmas, Peter! (the t is crossed twice) | Yes |
| Merry Christmas | Merry Christmass | No |
| Happy Holidays from Pip | Happy Holidaes from Pip | No |

<img src="../homework/homework-3/runs/text-test/t01-k27.png" width="200" alt="Banner reading Merry Christmas, Kate!"> <img src="../homework/homework-3/runs/text-test/t02-k40.png" width="200" alt="Banner reading Merry Christmas, Peter!"> <img src="../homework/homework-3/runs/text-test/t03-k27.png" width="200" alt="Glowing letters misspelled as Merry Christmass"> <img src="../homework/homework-3/runs/text-test/t04-k40.png" width="200" alt="Sign misspelled as Happy Holidaes from Pip"> <img src="../homework/homework-3/runs/text-test/overlay-k27.png" width="200" alt="Card with the greeting added in a real font">

Two of four is much better than I expected, and still not good enough for 200 cards. The last picture has its greeting added in code with a real font, which is right every time.

## The eval suite

The homework judge gives one yes or no, which hides what went wrong. [`eval_pip.py`](../homework/homework-3/evals/eval_pip.py) scores each failure separately. The full table is in [`runs/eval/report.md`](../homework/homework-3/runs/eval/report.md).

| Round | Pictures that met all 9 required checks |
|---|---|
| 1, marshmallow Pip | 0 of 5 |
| 2, slender bunny | 1 of 5 |
| 3, 12 styles | 10 of 24 |
| 4, FLUX with the real Pip | 2 of 5 |
| 5, 16 styles on FLUX | 9 of 32 |
| 6, pointy nose, 47 styles | 31 of 100 |
| 7, misty cards | 14 of 24 |
| 7, Christmas forest cards | 13 of 24 |

I added two checks along the way: the child has to be a human child (after the matryoshka-style failure) and Pip can't have arms or legs. Every round was scored again with the current checks, so these numbers can differ from the ones in the notes above. The same picture can also get a different score on a new pass, so small differences don't mean much.

The judge is good at ages, extra Pips and most signatures. It is weak at whether Pip looks right, at anatomy, and at noticing when Pip is missing, so its scores are a guide and not the truth.
