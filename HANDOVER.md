# Pixel Guardians: developer handover

Last updated: 2026-12-16 · live version **v88**

## 1. What it is
A pixel-art tower defense game for phones, built as a single web page.

- **Play:** https://grokc444.github.io/pixel-guardians/
- **Repo:** https://github.com/grokc444/pixel-guardians (branch `main`, hosted with GitHub Pages)
- **Owner:** B (Joe). He plays and tests on an iPhone (Safari, sometimes saved to the home screen) and shares the game with a WeChat group of playtesters.

## 2. Files
| File | What it is |
|---|---|
| `index.html` | The whole game: HTML, CSS and JavaScript in one file (~1,940 lines, ~530 KB). There's no build step. |
| `sw.js` | Service worker for offline play and updates. **Bump `VERSION` on every release.** |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png`, `favicon.png` | Files that let the game be installed on a phone like an app. |

## 3. How to release (do this every time)
1. Edit `index.html`.
2. Bump the version in **both** places, keeping them the same:
   - `sw.js` → `const VERSION = 'pixel-keep-vNN';`
   - `index.html` → the menu title `<h2>Pixel Guardians <span ...>vNN</span></h2>`
3. Run a syntax check: pull the `<script>` blocks out of `index.html` into one file and run `node --check` on it.
4. Commit and push to `main`. GitHub Pages updates in about 1 minute.
5. Check the live page shows the new `vNN` on the menu.
6. Tell B to fully close and reopen the game. iPhone home-screen apps sometimes need to be opened twice.

## 4. Engine basics
- **Canvas:** the board is drawn at 192×(280+8) logical pixels with pixel-art rendering. `ctx` is the main board. A second canvas at 2× (`hv`/`hctx`) draws heroes and beams on top.
- **Grid:** `COLS=12`, `ROWS=17`, tile size `T=16`. `grid[y][x]` values: 0 = can build, 1 = road, 2 = blocked, 3 = tower.
- **Game state:** everything about the current run lives in `S` (gold, lives, wave, `en` enemies, `tw` towers, `shots`, `parts`, `pops`, and so on). `reset()` creates a new `S`. `startMap(i)` = `loadMap(i)` + `reset()`.
- **Loop:** `loop()` → `update(dt)` (×speed) → `draw()` + `drawHero()`. Calling `mapTick(dt)` at the top of `update` runs the per-map extras (map mechanics, summons, combos and so on).
- **Sprites:** 16×16 text grids in `SP.name=[...]` using the `PAL` letter-to-color palette. They're built into `IMG[name]` (plus white/frost/poison/burn tinted versions). An optional `name2` sprite is a second walking frame.

### Where things are (approximate line numbers in `index.html`)
| Thing | Name / line |
|---|---|
| Maps (38 of them) | `const MAPS` ~698 |
| Map builder (roads, water, blocked tiles, decoration, wall tiles) | `compute(m)` ~808 |
| Map load and per-map tower buffs / era rules | `loadMap` ~1120, `mapBuff` ~1154 |
| Towers | `const TW=` ~1126 (`TW[k].name/short/cost/dmg/rate/range/splash…`) |
| Era tower sets (names, art, allowed towers) | `const ERA` ~1144 |
| Enemies | `const EN=` ~1170, era enemy skins `ESKIN` ~1181, `skin(k)` |
| Heroes | `HEROES`, `hStat`, `hXP`, `hAbility`, `hUltimate`, `drawHero` ~1407 |
| Waves | `startWave` ~1341, `spawn(k,d0,hpm,pi)` ~1346 |
| Damage (armor, crits, counters, Rally, Shatter, knockback, damage numbers) | `hurt(e,v,quiet,ap)` ~1466 |
| Perks | `PERKS` ~1024, `perkOpts`, `perkPick` ~1051, `perkApply` |
| Armory (permanent upgrades) | `META` (localStorage `pk-meta`), `MUP` ~996, `armoryShow` ~1014 |
| Summon beasts | `BEASTS` ~1007, `castSummon` ~1094, `sumTick`, `sumDraw` |
| Spells | `ABL`, `castMeteor`, `castFreeze`, `abUI` ~1081 |
| Run report | `runReport` ~1068, `shareReport` |
| Tapping the board, building | `tap()` ~1763, `build()` ~1771 |
| Win, game over, save | `win()` ~1823, `gameOver()` ~1884, `saveRun()` ~1838 (localStorage `pk-run`) |

## 5. Features
- **38 maps:**
  - 7 classic, 4 special (Border, Home, Beach, Cookie Cliffs), and Straight Shot.
  - **22 history maps**, each with era-specific towers and enemies:
    - Ancient, Three Kingdoms, Ming, Jin vs Mongols, Medieval, Sengoku Japan.
    - US Civil War, WW1, WW2.
  - **4 fun maps** with special mechanics: Volcano eruptions, Frozen Lake ice that makes enemies slide, Haunted Graveyard where skeletons rise, Candy Land sugar rush.
  - **The Pit:** a perk every wave, with damage numbers.
- **Map settings:** `water` (bridges are drawn automatically), `build` (only these tiles can be built on), `wallT`, `slow`, `buff`, `era`, `hpRamp`, `paths` (more than one road), `furn` (fixed decorations), plus mechanic flags (`erupt`, `ice`, `graves`, `rush`, `fireships`, `perks`, `dmgNums`). Red Cliffs has fire ships that shoot.
- **Towers:** 14 in the shop plus the Gold mine: MG, Cannon, Frost, Tesla, Poison, Missile, Mortar, Flamethrower, AA Gun, Rockets, Gustav, Paris Gun, AT Gun, Ballista. An Archer tower is still in the code but isn't in the shop. They go up to level 3, and levels 4–5 only in Endless. Era maps rename and re-skin them.
- **Heroes:** 5 cat heroes. The art is B's own Cool Cats NFT images; see the rules below. Heroes level up from XP (max 10, or 20 in Endless) and unlock skills and an ultimate at level 5. **Rally:** towers inside the gold circle around the hero do +20% damage. **Train** button in the hero panel: spend gold for a level.
- **Spells:** ☄️ Meteor (tap, then tap the map) and ❄️ Freeze.
- **Summon:** a 🐉 spirit gauge that fills from kills. Four Symbols beasts: Azure Dragon (free), Vermilion Bird, White Tiger, Black Tortoise.
- **Perks:** pick 1 of 3 (4 with an Armory upgrade) every 2 waves, or every wave on The Pit. Each perk can be taken at most 3 times; the lives and gold perks have no limit. Rerolls come from the Armory.
- **🎖 Armory:** medals are earned from cleared waves (more on harder difficulty and maps). They buy permanent upgrades and beasts.
- **Fun extras:**
  - Treasure goblin: a rare golden enemy that drops a lot of gold.
  - Kill combos.
  - "WEAK!" / "RESIST" pop-ups on hits.
  - Hit effects: knockback, kills that squash and fade, a short freeze on big kills.
- **Flow:** the next wave starts by itself 6 seconds after the last one is cleared, with bonus gold for starting early. Calling the next wave early during a wave also pays gold.
- **Modes:** Campaign or Endless, and Easy / Normal / Hard. Stars, Save / Continue, and Retry wave.
- **Themed page background** for every map (`BGT`, `setBg`).
- **Phone fixes:** pinch and double-tap zoom are blocked, and the screen snaps back if it zooms.

## 6. Balance notes
- **Enemy health per wave:** `S.hpm` grows 13.5% per wave up to the map's goal, then 6% per wave in Endless. On top of that, a per-map increase `hpRamp` (by default Easy .03, Normal .05, Hard .065, Brutal .07 per wave) **only counts up to the goal wave**. It used to keep counting in Endless, and that made wave-80 bosses impossible.
- **Test bot:** balancing was done with a simple bot that plays the game in a test copy (Playwright). It builds next to the road, upgrades, and picks random perks. Real players do better than it.

## 7. B's rules (follow these)
- He writes short and casual and wants short, direct answers. He tests on his phone and usually just wants the update shipped and a "done".
- **Nothing should cover the board.** He asked to remove pop-ups and dialog boxes that blocked the map (the counter-hint box was removed).
- After a tower is placed, the selection clears. Don't make him re-pick a tower by accident.
- **English Mode was removed on purpose.** He wants the focus on the tower defense experience.
- No new maps for now. Focus on depth and fun over more content.
- **Art rights:** the hero cats are from his Cool Cats NFTs; he owns at least one. Don't draw other known characters or brands. Make new art original.
- Never ask for his GitHub password.

## 8. Ideas not built yet
- Playtest data: get run reports from the WeChat testers (📋 Share run report on the end screens) and fix what they hit.
- The White Tiger summon lands fast and is hard to see; it could use a bigger moment.
- A leaderboard (planned with Supabase; needs B's project URL and public key).
- Tower fusion: two max-level towers combine into a special tower.
- The board is small on phones; worth reviewing tap targets and clutter.
- An optional crypto / ICP hosting idea came up. Advice given: host on ICP first, no token, and get legal advice before any tradeable token.

## 9. Testing tips
- Make a test copy of `index.html` that exposes internals: replace the first `requestAnimationFrame(loop);\n}` with `requestAnimationFrame(loop);window.G={...};\n}` (expose `S`, `MAPS`, `startMap`, `build`, `startWave`, `update`, `draw`, and so on).
- Drive it with Playwright: remove `#cover`, call `G.startMap(i)`, build towers, then loop `G.update(1/60)` to fast-forward waves.
- Check the page for errors and take screenshots of `.board`.
- Watch out: `const S=G.S` stays pointing at the old state after `startMap`, so read `G.S` again. Upgrades past level 3 use `t.ov` (`t.lv` stops at 3).
