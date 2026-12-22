"""Build runs/gallery.html: every test picture, with both judges' scores, filters and favorites.

    uv run python <path to this repo>/homework/homework-3/pipeline/gallery.py

Free and offline. Run it again after a new round.
"""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # the homework-3 folder
RUNS = HERE / "runs"
ROUNDS = [  # folder, title, family of the whole round ("" means look it up per style)
    ("final-200", "Final 200: one card per order", "Final 200"),
    ("flux-palette-1", "Palettes: misty watercolor with lanterns and candles", "Palettes"),
    ("flux-shortlist-1", "Shortlist: five finalists on eight children", "Shortlist"),
    ("flux-bokeh-1", "Shortlist: three more with fairy-light bokeh", "Shortlist"),
    ("flux-felt-1", "Needle-felt photos", "Felt"),
    ("flux-xmas-1", "Christmas forest cards: fade to white and double exposure", "Christmas cards"),
    ("flux-nolegs-1", "No legs on Pip: finalist styles", "Christmas cards"),
    ("flux-nose-1", "Pointy nose: collage, cozy digital and block worlds", ""),
    ("flux-slavic-1", "Pointy nose: Slavic styles", "Slavic"),
    ("flux-canada-1", "Pointy nose: Canadian styles", "Canadian"),
    ("flux-all-1", "Pointy nose: 25 more styles", ""),
    ("flux-vignette-1", "First card try: misty forest", "Misty cards"),
    ("flux-double-1", "First double exposure try: misty forest", "Misty cards"),
    ("text-test", "Merry Christmas spelling test (just for fun)", "Text"),
    ("flux-styles-1", "FLUX bake-off, round nose", ""),
    ("hw3-flux-1", "First FLUX test, round nose", "Painted"),
    ("styles-1", "12 styles on Sana", ""),
    ("hw3-preview-2", "Round 2 on Sana: slender bunny", "Painted"),
    ("marshmallow-pip", "Round 1 on Sana: marshmallow Pip", "Painted"),
]
FAMILIES = {
    "Paper, clay and textiles": "paper-collage papercraft-popup origami clay-3d needle-felt knitted embroidery",
    "Block worlds and pixels": "voxel-world pixel-block-texture voxel-diorama pixel-16bit low-poly",
    "Prints and glass": "linocut risograph ukiyo-e stained-glass art-nouveau",
    "Drawn and cartoon": "colored-pencil crayon-naive chalk-pastel comic-ink flat-cartoon painterly-anime vintage-60s",
}
CHECKS = [
    ("child_present", "Child is there"), ("child_is_human", "Child is human"), ("anatomy_ok", "Anatomy OK"), ("age_matches", "Age matches"),
    ("child_has_no_animal_ears", "No ears on child"), ("exactly_one_pip", "Exactly one Pip"),
    ("pip_matches_reference", "Looks like Pip"), ("pip_has_no_limbs", "Pip has no arms or legs"), ("pip_has_two_ears", "Two ears"),
    ("gift_in_use", "Gift in use"), ("gift_matches_request", "Right gift"),
    ("pip_pointy_snout", "Pointy snout*"), ("no_text_or_signature", "No text or signature*"),
]


def family(style: str) -> str:
    return next((name for name, styles in FAMILIES.items() if style in styles.split()), "Painted")


def tiles() -> list[dict]:
    with (HERE / "data" / "orders.csv").open(newline="", encoding="utf-8") as f:
        orders = {o["id"]: o for o in csv.DictReader(f)}
    scores = {}
    for line in (RUNS / "eval" / "results.jsonl").read_text().splitlines():
        card = json.loads(line)
        if "pip_has_no_limbs" in card:  # the current rubric; the last score for a picture wins
            scores[card["file"]] = card
    found = []
    for folder, title, round_family in ROUNDS:
        reviews = RUNS / folder / "reviews.json"
        verdicts = {r["id"]: r for r in json.loads(reviews.read_text())} if reviews.exists() else {}
        for path in sorted((RUNS / folder).glob("*k[0-9]*.png")):
            parts = path.stem.split("-", 2)
            if folder == "final-200":  # k31-frosty-blue
                order, style = path.stem.split("-", 1)
                parts = ["", order, style]
            if len(parts) == 1:
                row, order, style = parts[0], parts[0], "cozy-digital" if folder == "hw3-flux-1" else "storybook"
            elif len(parts) == 2:
                row, order, style = path.stem, parts[1], "font added in code" if parts[0] == "overlay" else "lettering"
            else:
                row, order, style = "-".join(parts[:2]), parts[1], parts[2]
            row = order if folder == "final-200" else row
            o, card = orders[order], scores.get(f"runs/{folder}/{path.name}")
            verdict = verdicts.get(row, {})
            found.append({
                "file": f"{folder}/{path.name}", "round": title, "style": style.replace("-", " "),
                "family": round_family or family(style), "order": order,
                "who": f"{o['name']}, age {o['age']}, {o['wishlist'].split(',')[0]}",
                "judge": verdict.get("verdict"), "why": verdict.get("problems", ""),
                "checks": [[name, bool(card[c])] for c, name in CHECKS if c in card] if card else None,
                "pass": bool(card and card["all_pass"]), "note": card["notes"] if card else "",
            })
    return found


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pip gallery</title>
<style>
:root { --bg:#f6f4ef; --card:#fff; --ink:#23302f; --soft:#64716f; --line:#ddd8cc; --accent:#17695c; --bad:#a63d2f }
@media (prefers-color-scheme: dark) {
  :root { --bg:#16201f; --card:#1f2c2a; --ink:#eef2ee; --soft:#a3b1ad; --line:#334340; --accent:#7fd0bf; --bad:#f0998b } }
* { box-sizing:border-box } body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.45 system-ui,sans-serif }
header { position:sticky; top:0; z-index:2; background:var(--bg); border-bottom:1px solid var(--line); padding:12px 20px }
h1 { font-size:20px; margin:0 0 8px } h2 { font-size:20px; margin:32px 0 4px } h3 { font-size:16px; margin:18px 0 8px }
.bar { display:flex; flex-wrap:wrap; gap:8px 14px; align-items:center }
select,button { font:inherit; color:inherit; background:var(--card); border:1px solid var(--line); border-radius:8px;
  padding:6px 10px; max-width:100% } button { cursor:pointer } label { display:flex; gap:6px; align-items:center }
main { padding:0 20px 60px } .styles { display:flex; flex-wrap:wrap; gap:0 24px }
.style { min-width:0 } .grid { display:flex; flex-wrap:wrap; gap:12px }
.tile { width:250px; background:var(--card); border:1px solid var(--line); border-radius:10px; overflow:hidden }
.tile.fav { outline:3px solid #e2a92b } .pic { position:relative }
.pic img { display:block; width:100%; aspect-ratio:1; object-fit:cover; cursor:zoom-in }
.star { position:absolute; top:8px; right:8px; width:44px; height:44px; padding:0; font-size:22px; border-radius:50%;
  color:#23302f; background:#fffd } .info { padding:8px 10px 10px; font-size:14px } .info p { margin:2px 0 }
.soft { color:var(--soft) } .ok { color:var(--accent) } .no { color:var(--bad) } summary { cursor:pointer }
ul { list-style:none; margin:6px 0; padding:0 }
dialog { border:0; padding:0; background:transparent; max-width:96vw } dialog::backdrop { background:#000c }
dialog img { display:block; width:min(92vw,86vh); height:auto; border-radius:8px }
@media (max-width:600px) { .tile { width:calc(50vw - 27px) } header { position:static } }
</style></head><body>
<header><h1>Pip gallery</h1><div class="bar">
<select id="round" aria-label="Round"><option value="">All rounds</option></select>
<select id="family" aria-label="Style family"><option value="">All style families</option></select>
<label><input type="checkbox" id="clean"> Passed all checks</label>
<label><input type="checkbox" id="favs"> Favorites</label>
<button id="export">Export favorites</button><span id="count" class="soft" aria-live="polite"></span></div></header>
<main id="main"></main>
<dialog id="big"><img alt=""></dialog>
<script>
const TILES = __TILES__, $ = id => document.getElementById(id);
// First visit: show Tina's exported stars. After that, your own changes win.
let favs = new Set(__STARS__);
try { const mine = localStorage.getItem("pip-favs"); if (mine) favs = new Set(JSON.parse(mine)) } catch {}
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text; return e };
for (const key of ["round", "family"]) for (const v of new Set(TILES.map(t => t[key]))) $(key).append(new Option(v, v));
function tile(t) {
  const box = el("article", "tile"), pic = el("div", "pic"), img = el("img"), star = el("button", "star");
  img.src = t.file; img.loading = "lazy"; img.alt = `${t.style}: ${t.who}`; img.tabIndex = 0;
  const open = () => { const b = $("big").firstElementChild; b.src = t.file; b.alt = img.alt; $("big").showModal() };
  img.onclick = open; img.onkeydown = e => { if (e.key === "Enter") open() };
  const paint = () => { const on = favs.has(t.file); star.textContent = on ? "⭐" : "☆"; box.classList.toggle("fav", on);
    star.setAttribute("aria-pressed", on); star.setAttribute("aria-label", `Favorite ${img.alt}`) };
  star.onclick = () => { favs.has(t.file) ? favs.delete(t.file) : favs.add(t.file);
    try { localStorage.setItem("pip-favs", JSON.stringify([...favs])) } catch {} paint(); count() };
  paint(); pic.append(img, star);
  const info = el("div", "info"); info.append(el("p", "", t.who));
  info.append(el("p", t.judge === "PASS" ? "ok" : t.judge ? "no" : "soft",
    "Homework judge: " + (t.judge === "PASS" ? "✓ pass" : t.judge ? "✗ " + t.judge.toLowerCase() : "not run")));
  if (t.checks) {
    const d = el("details"), need = t.checks.filter(c => !c[0].endsWith("*")), n = need.filter(c => c[1]).length;
    d.append(el("summary", t.pass ? "ok" : "no", `${t.pass ? "✓" : "✗"} ${n} of ${need.length} checks`));
    const ul = el("ul"); t.checks.forEach(([name, ok]) => ul.append(el("li", ok ? "ok" : "no", `${ok ? "✓" : "✗"} ${name}`)));
    d.append(ul); if (t.note) d.append(el("p", "soft", "Eval: " + t.note));
    if (t.why) d.append(el("p", "soft", "Judge: " + t.why)); info.append(d);
  } else info.append(el("p", "soft", "Not scored"));
  box.append(pic, info); return box;
}
let shown = [];
function count() { $("count").textContent = `${shown.length} pictures, ${favs.size} favorites` }
function draw() {
  shown = TILES.filter(t => (!$("round").value || t.round === $("round").value) &&
    (!$("family").value || t.family === $("family").value) && (!$("clean").checked || t.pass) &&
    (!$("favs").checked || favs.has(t.file)));
  const main = $("main"); main.replaceChildren();
  if (!shown.length) main.append(el("p", "soft", "No pictures match these filters."));
  for (const round of new Set(shown.map(t => t.round))) {
    const mine = shown.filter(t => t.round === round), row = el("div", "styles");
    main.append(el("h2", "", round), row);
    for (const style of new Set(mine.map(t => t.style))) {
      const s = el("section", "style"), g = el("div", "grid"); s.append(el("h3", "", style), g);
      mine.filter(t => t.style === style).forEach(t => g.append(tile(t))); row.append(s);
    }
  }
  main.append(el("p", "soft", "* Reported only. These two don't count toward the 9 checks."));
  count();
}
for (const id of ["round", "family", "clean", "favs"]) $(id).onchange = draw;
$("big").onclick = () => $("big").close();
$("export").onclick = () => {
  const lines = TILES.filter(t => favs.has(t.file)).map(t => `${t.style} | ${t.who} | ${t.round} | runs/${t.file}`);
  const a = el("a"); a.href = URL.createObjectURL(new Blob([lines.join("\\n") + "\\n"], {type: "text/plain"}));
  a.download = "favourites.txt"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
draw();
</script></body></html>
"""


def main() -> None:
    found = tiles()
    data = json.dumps(found, ensure_ascii=False).replace("</", "<\\/")
    stars_file = RUNS / "favourites.txt"  # made by the page's "Export favorites" button
    lines = stars_file.read_text(encoding="utf-8").splitlines() if stars_file.exists() else []
    stars = [line.split(" | ")[-1].removeprefix("runs/") for line in lines if line.strip()]
    page = PAGE.replace("__TILES__", data).replace("__STARS__", json.dumps(stars)).replace("__CHECKS__", json.dumps([name for _, name in CHECKS]))
    (RUNS / "gallery.html").write_text(page, encoding="utf-8")
    print(len(found), "pictures,", sum(t["checks"] is not None for t in found), "scored,",
          sum(t["judge"] is not None for t in found), "judged ->", RUNS / "gallery.html")


if __name__ == "__main__":
    main()
