# Breeds and looks drawn with no eyes

Answers: which breeds or looks have no eyes, why the capybara tan and grey looks lose the eye, which tests miss it, how to fix it, the `--breed` hyphen bug.

Researcher's report, 2026-12-12, 9:57-10:01 AM ET. Captures were taken at 96x22, 60x20 and 120x40; only the 96x22 capybara sheet was looked at as an image, the other sizes were read by counting eye-coloured cells.

## Which have no eye

| breed/look | 96x22 | 60x20 | 120x40 |
|---|---|---|---|
| capybara tan | no | no (cell count, image not viewed) | no (cell count, image not viewed) |
| capybara grey | no | no (cell count, image not viewed) | no (cell count, image not viewed) |
| capybara dark | faint | not viewed | not viewed |
| capybara snowy | shut on purpose (`sleepy: true`) | shut | shut |
| capybara brown, pup, yuzu, hat, bow, scarf, glasses, flower crown | yes | not viewed | not viewed |
| cats: tabby, black, calico, siamese, orange, tuxedo, gray, white, sphynx, persian | yes | yes | yes |
| cats: maine-coon, scottish-fold | not launched (`--breed` bug below) | | |
| all 11 dogs | yes | yes | yes |

Not checked: whether tan and grey also lose the eye in walk, lying, roll and guest frames. Every open-eye pose goes through the same cut (`src/capybara_art.rs:1672`), so the same failure is likely there.

The installed `~/.cargo/bin/terminal-pet` and `target/release/terminal-pet` are byte-identical (`cmp`), both built 2026-12-12 1:41 AM ET.

## Cause

- The capybara's open eye is a hole: sextant pixels are cut out of fur cells so the dark background shows (`src/capybara_art.rs:1672-1700`).
- The cut skips any cell whose character `sextant_bits` does not know (`src/capybara_art.rs:1677`, `let Some(fur) = sextant_bits(sc.cells[i].ch) else { continue; }`). `sextant_bits` (`src/capybara_art.rs:599`) knows ▌ ▐ █ and the sextant range, not ▓ or ▒.
- tan and grey draw full fur cells with `fill: '\u{2593}'` (▓; `VARIANTS`, `src/capybara.rs` about lines 96-115, used at `src/capybara_art.rs:1491`), so the eye's cell is ▓ and the cut is skipped.
- Specks (`src/capybara_art.rs:1458-1513`, about 1 inner cell in 7) put ▒ the same way and can also cover the eye on grey and dark.
- dark: the hole is there, but the background shows against coat 5A3C26 with little contrast.
- `EYE` 1A100A (`src/capybara_art.rs:34`) is used only for whole-eye cells and the water background, so a per-look eye colour would change nothing.

## Why the tests miss it

- `the_eye_is_a_small_dot_and_a_big_capybara_has_no_lone_tone_specks` (`src/capybara.rs:1534`; 60x20, 86x22, 96x22, 120x40) builds the pet with `capy()`, which always uses look 0, brown (`src/capybara.rs:1306-1311`).
- Also brown only: `mirrored_sprite_keeps_eye_ear_and_nostril_on_the_head` (`src/capybara.rs:2632`), helper `eye_holes` (`src/capybara.rs:1348`).
- The dog's `seated_eyes_are_the_same_size` (`src/dog.rs:3153`) loops all breeds through `eye_cells` (3122).

## Fixes the researcher compared

1. Keep the eye's cells, and the cell above, out of the `fill` and speck choice in the fur loop (`capybara_art.rs:1486-1513`) so they stay █ or a sextant; or have the cut treat an unknown fur character as a full cell (63) and write `sextant(left)`.
2. A test over all `VARIANTS` and the four pane sizes using `eye_holes`.
3. For dark, a light glint or rim pixel, as the big capybara already gets.

Recommended: 1 plus 2, with 3 for dark only.

## The `--breed` hyphen bug

`pet::parse_breed` (`src/pet.rs:155`) turns `-` and `_` into spaces, but the cat names `maine-coon` and `scottish-fold` (`src/cat.rs:71`) keep their hyphen, so `--breed maine-coon` and `--breed scottish-fold` never match and the program exits. Both are reachable only with the `c` key.

## Breed lists

- Cat, 12 (`src/cat.rs:71`): tabby, black, calico, siamese, orange, tuxedo, gray, white, maine-coon, sphynx, scottish-fold, persian.
- Dog, 11 (`src/dog.rs:81`): golden, lab, husky, corgi, dalmatian, beagle, poodle, german shepherd, dachshund, bluey, bingo.
- Capybara, 12 looks (`src/capybara.rs:93`): brown, tan, dark, grey, pup, yuzu, snowy, hat, bow, scarf, glasses, flower crown.
- Chosen with `--breed NAME|random` (`src/lib.rs:86,135`) or the `c` key (`src/lib.rs:248`).

## Left behind by the captures

About 244 tmux socket files `/tmp/tmux-1000/eye*` and `/tmp/tmux-1000/eyr*` from the capture runs; the researcher could not remove them.
