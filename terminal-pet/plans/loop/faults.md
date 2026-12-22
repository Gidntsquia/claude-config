# Confirmed faults of the kept best 8f6c7d3 (score 1)

## app: 0 confirmed major(s)
- judge 1 on the whole: Mostly careful hand-written code; the main weaknesses are tuned numbers repeated as bare literals, a few copy-pasted blocks, and squid.rs holding methods every pet uses.
- judge 2 on the whole: Reads as hand-written; the weak spots are repeated tuned numbers left bare, one copied bubble-spawn block, and a squid file that also holds face helpers every pet uses.
- judge 3 on the whole: Reads as hand-written, but tuned numbers are left bare throughout, a few blocks are copied rather than shared, and the squid file also holds face helpers every pet uses.
## art: 0 confirmed major(s)
- judge 1 on the whole: art.rs carries several subjects at once (palettes, canvas, squid drawing, footer and info card), and a few small leftovers show nobody gave it a final read.
- judge 2 on the whole: Mostly hand-made; the file mixes canvas, palettes, squid drawing, footer and info card, and the minimum terminal size is written out twice as bare numbers.
- judge 3 on the whole: The file holds several subjects (canvas, palettes, frame layout, footer, info card, world and squid drawing) and leaves small leftovers such as a divide by 1.0, a match whose arms agree and a filter on a constant.
## capybara: 0 confirmed major(s)
- judge 1 on the whole: capy_update is one 220-line function covering blinking, ear flicks, walking, wading, the mud roll and idle timing, and several tuned thresholds inside it are bare repeated literals.
- judge 2 on the whole: Reads as hand-written; the main weakness is capy_update, one long function that runs blinking, ear flicks, walking, wading, the mud roll and every idle timer, with many tuned numbers left bare.
- judge 3 on the whole: Cleaned up well; what is left is one very long update function, bare tuned numbers, and pose.rs holding melons, body builders and key messages beside the pose.
## capybara_art: 0 confirmed major(s)
- judge 1 on the whole: The drawing code repeats the same bounds check and sextant-bit math in a dozen places instead of sharing a helper, and draw_sprite and draw_bank each run to well over a hundred lines doing many separate jobs.
- judge 2 on the whole: Hand-written drawing code with no clear AI tells; the weak spots are very long drawing functions and sextant pixel math (bit shift plus bounds check) copied in many places instead of one helper.
- judge 3 on the whole: The drawing code is dense but reads as hand-written; what is left is very long functions, the same in-pane bounds check pasted many times, two luma formulas, and bare template coordinates.
## capybara_art-2: 1 confirmed major(s)
- judge 1, capybara_art/sprite.rs:364-375 "pub(crate) fn ear_flick(t: f32) -> bool {": wanted One ear-flick timer; shown instead the drawing code runs its own hash-gap flick clock, separate from the flick timer in CapyState, and replays it from t=6 on every call (confidence 3)
- judge 1 on the whole: The ear flick is timed in two places (state and drawing), coordinate and bulge math is copied between methods, and template.rs mixes template lookup with glyph encoding and breed lookup.
- judge 2 on the whole: Careful hand-made sampling code; the weak spots are the 8-field anonymous tuple key with its positional fallback ladder, and repeated head offsets and bump formulas left as bare numbers.
- judge 3 on the whole: Careful but dense rig code; the weakest spots are a second ear-flick timer beside the one in the capybara state, near-copies of the coordinate maths, and an 8-field positional tuple used as the template key.
## cat: 0 confirmed major(s)
- judge 1 on the whole: The laser-play timeline and the ear and tail timers use bare, repeated tuned numbers, and the cat's sneeze rides on a behavior named InkPuff.
- judge 2 on the whole: Reads as hand-written; the timing values for the laser, zoom and ear twitch are bare numbers repeated in several places, and the file packs breeds, state, pose, laser and the Pet impl together.
- judge 3 on the whole: Hand-written in feel; the main issues are a Behavior name that no longer fits the cat, repeated literals (mote glyphs, ear-twitch length, laser timings), and a host Body that restates its own defaults.
## cat_art: 0 confirmed major(s)
- judge 1 on the whole: draw_cat is one 340-line function that repeats its own pieces (toe marks, the fold-ear lift, the bushy and flat factors), and the file also holds the room scene, a second subject.
- judge 2 on the whole: Reads as hand-written; the main weakness is draw_cat, a 340-line function where the toe marks, ear flick amount, feet line and several colours and thresholds are written out more than once.
- judge 3 on the whole: Reads as hand-written, but draw_cat runs about 340 lines with tuned numbers and colours inline, and several small blocks (toe marks, ear offset, dark-coat check, feet row) are written twice.
## dog: 0 confirmed major(s)
- judge 1 on the whole: The play and toss timelines are bare numbers repeated across dog.rs, pet.rs and pose.rs, and dog.rs, whose header promises "timers and state", also holds the off-screen measuring and yard layout code.
- judge 2 on the whole: Reads as hand-written; the main weakness is that the fetch timeline (0.9, 2.8, 3.4, 5.3 s) and several other blocks, such as starting the roll, the "free to move" test and canvas edge scans, are written out separately in dog.rs, pet.rs and pose.rs instead of once.
- judge 3 on the whole: Reads as hand-written, but the same small calculations are written more than once (play phase times, the "free to sit" test, the roll start, the left-edge scan, the house edge) and breeds.rs restates fields its constructor already sets.
## dog_art: 0 confirmed major(s)
- judge 1 on the whole: draw_roll repeats the same rig, paw and tail setup in each of its four arms, and the rig math keeps undoing its own bare factors (dividing by 0.42 to get m back).
- judge 2 on the whole: Reads as hand-written; the main weakness is repetition: mouth_pos computes the sitting mouth twice, every lying-pose arm repeats the same rig, paw and tail setup, and ratios such as 0.42 and the door thickness are recomputed in several places.
- judge 3 on the whole: Reads as hand-written; the main issues are mouth_pos and draw_roll repeating their own branches, a few tuned numbers rebuilt by division, and layout code that still says "cat".
## dog_art-2: 0 confirmed major(s)
- judge 1 on the whole: The seated head and the profile head are two long functions that repeat much of the same drawing (head fill, poodle tufts, dalmatian spot, muzzle, iris, eye, blush, ears, bark marks), and shared rig helpers live in sit.rs and roll.rs instead of one place.
- judge 2 on the whole: Reads as hand-written; the main weakness is that the front-view head (draw_sit_head) and the side-view head (draw_profile_head) are built from copied blocks: the upright ear, head fill, muzzle colour, iris pick, cheek mark and bark marks. Their colours are inline literals repeated across both files.
- judge 3 on the whole: Reads as hand-written, but the front-facing head in sit.rs and the profile head in stand.rs repeat much of the same drawing code, and several shared numbers are recomputed in each place they are needed.
## lib: 0 confirmed major(s)
- judge 1 on the whole: The command-line handling is uneven: breed choice is carried as a Result<usize, ()> where Err means "random", --seed is parsed differently from the other value flags, --nap is silently ignored for pets other than the dog, and the help text is one 1,000-character line that repeats facts kept elsewhere.
- judge 2 on the whole: Reads as hand-written; the main weakness is the start-up plumbing: the random-breed choice rides on a `Result<usize, ()>` whose `Err(())` means "pick at random", and the help text is one 1,000-character line that hard-codes visit timings kept elsewhere.
- judge 3 on the whole: Reads as hand-written; the main issues are that --seed is parsed apart from the other value options, and the breed choice uses Result<usize, ()> to mean "random".
## link: 0 confirmed major(s)
- judge 1 on the whole: The link fails quietly everywhere: open() turns every setup error into None, and send and broadcast drop all other errors, so the user cannot tell why pets in other terminals never show up.
- judge 2 on the whole: Reads as hand-written; the main weakness is that open_in turns every setup failure (directory, permissions, bind, ownership) into the same None, so the program silently runs solo with no way to tell why.
- judge 3 on the whole: Reads as hand-written; the main issue is that every way Link::open_in can fail collapses into None, so a pane that could not join the link looks just like one with no neighbours.
## main: 0 confirmed major(s)
- judge 1 on the whole: nothing
- judge 2 on the whole: nothing
- judge 3 on the whole: nothing
## pet: 0 confirmed major(s)
- judge 1 on the whole: The breed choice is passed around as Option<Result<usize, ()>>, where Err(()) means "random", instead of a type that says so.
- judge 2 on the whole: Reads as hand-written; the main weakness is that "random breed" is carried as `Err(())` inside `Option<Result<usize, ()>>`, a shape that tells the reader nothing and leaks into lib.rs.
- judge 3 on the whole: Reads as hand-written; the main issue is that parse_breed returns Option<Result<usize, ()>> and uses Err(()) to mean "random".
## social: 0 confirmed major(s)
- judge 1 on the whole: Social play repeats itself in many places: the 0.5-second return is written three times, send_bark and send_splash are near copies, the guest ink splat exists twice, and the timing numbers (45.0 flyer speed, 0.6 and 0.8 inbox delays, the 45-90 s bubble gap) are bare.
- judge 2 on the whole: Reads as hand-written; the main weakness is that send_thrown, send_bark and send_splash repeat one send gate keyed on a field named last_ink_send, and several small pieces (the coin-flip side, the 0.5 s return, the ink and mouse flyers) are written out again instead of reused.
- judge 3 on the whole: Reads as hand-written; the main issues are three send functions that repeat the same gate, a cooldown field named for ink that also times barks and splashes, and many repeated bare timings.
## stats: 0 confirmed major(s)
- judge 1 on the whole: The time formatters overlap: secs is long with a rounding step, and long and short each split seconds into days, hours, minutes and seconds on their own.
- judge 2 on the whole: Reads as hand-written; the main weakness is that long and short each do their own day, hour, minute and second split, and secs is a thin wrapper over long.
- judge 3 on the whole: Small and clear; the issues are a duration split written twice, a secs wrapper whose name hides its relation to long, and an age field set in two places.
## util: 0 confirmed major(s)
- judge 1 on the whole: nothing serious; the one fault is a name that does not match what the function does.
- judge 2 on the whole: Nothing significant; the only weakness is that tri is named for a triangle but returns a half-sine bump.
- judge 3 on the whole: nothing
