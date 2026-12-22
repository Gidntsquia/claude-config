- c1: On samples/note.md the tool prints the word count and the minutes the definitions give.
  check: `out=$(python3 wordstat.py samples/note.md) && test "$(printf '%s\n' "$out" | sed -n 1,2p)" = "$(printf 'words: 380\nminutes: 2')"`
- c2: On samples/note.md the tool prints the five top words with their counts, ties in alphabetical order.
  check: `test "$(python3 wordstat.py samples/note.md | sed -n 3p)" = 'top: river 8, week 7, hearth 6, pottery 5, trench 5'`
- c3: An empty note gives 0 words, 0 minutes and top: -, and a short note lists fewer than five top words.
  check: `test "$(python3 wordstat.py samples/empty.md)" = "$(printf 'words: 0\nminutes: 0\ntop: -')" && test "$(python3 wordstat.py samples/short.md)" = "$(printf 'words: 5\nminutes: 1\ntop: here 1, just 1, words 1')"`
- c4: A file that does not exist prints 'wordstat: <file>: not found' on stderr and exits 2.
  check: `python3 wordstat.py samples/nope.md 2>err.txt >out.txt; rc=$?; test $rc = 2 && grep -qx 'wordstat: samples/nope.md: not found' err.txt && test ! -s out.txt`
- c5: The page for samples/note.md has the heading 'Field notes' as its h1 and shows 380 words, 2 minutes and the five top words with their counts.
  check: `python3 wordstat.py --html samples/note.md > page.html && grep -Eq '<h1[^>]*>[[:space:]]*Field notes[[:space:]]*</h1>' page.html && grep -q 380 page.html && for w in river week hearth pottery trench; do grep -qi "$w" page.html || exit 1; done`
- c6: The page loads nothing from the network, and a note without a heading takes the file's name as its h1.
  check: `python3 wordstat.py --html samples/note.md > page.html && ! grep -Eiq '(src|href)=["'\'']?(https?:)?//' page.html && ! grep -Eiq '@import|url\(["'\'']?(https?:)?//' page.html && python3 wordstat.py --html samples/short.md > short.html && grep -Eq '<h1[^>]*>[^<]*short[^<]*</h1>' short.html`
- c7: On a phone the page shows a bar for each top word, longest for the most frequent, with the word and its count beside it.
  check: `python3 wordstat.py --html samples/note.md > page.html && python3 wordstat.py samples/note.md | sed -n 1p | grep -qx 'words: 380'`
  screen capture: html page.html
