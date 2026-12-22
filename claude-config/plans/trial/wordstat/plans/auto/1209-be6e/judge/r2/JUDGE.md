# Judge, run 1209-be6e, phase 2

kept: b2
clean builds: b2, b3

## The judge's comparison

b2 and b3 both pass every check and both pages look right in the phone-width screenshots. I kept b2 because its bars are the bar chart the directive describes, with each count printed right at the end of its bar.

b2 vs b3: b2, it draws real horizontal bars sized exactly to the counts, the same in every browser, with the count at each bar's end. b3 uses the browser's built-in gauge element (`<meter>`), which looks different from browser to browser, and puts the counts in a separate column at the far right edge.

reason: b2 draws a plain bar chart: each bar's length matches its word's count, and the count sits at the end of the bar.
reason: b3's bars are the browser's built-in gauges, so their colour and shape change from browser to browser, and its counts sit in a far-right column, away from the bars.
reason: b2 has its trade-offs too: words longer than 14 letters are cut short, and the text shrinks on very narrow screens. b3 has a more accessible table and cleaner argument handling.

keep: b2
