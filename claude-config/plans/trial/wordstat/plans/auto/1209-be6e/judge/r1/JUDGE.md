# Judge, run 1209-be6e, phase 1

kept: b2
clean builds: b1, b2, b3

## The judge's comparison

**b1 vs b2: b2.** Both count the same way. b2 puts the counting rules in one function that returns its results with no printing, and the phase 2 page can call it directly. b1 would have to be split up first.

**b2 vs b3: b2.** b3 follows the definition more literally in one rare case: when a code fence is never closed, b3 counts the text after it and b2 skips it. b3 also gives the "not found" message when handed a folder. But all of b3's counting sits inside its print routine, so phase 2 means rewriting it first. b3 also committed a compiled Python cache file that changes every time its tests run.

reason: The phase 2 page can use b2's counting function as it is, so the word and minute rules live in one place.
reason: b2 has tests on the counting itself and a ready JSON form of the results, both useful for building the page.
reason: The others would need restructuring before phase 2; b3's one extra (unclosed fences) is a small fix to add to b2 later.

keep: b2
