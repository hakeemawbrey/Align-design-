# Loop check

The rule, from the seo.bros "how to keep retention" reel: **every line should
answer something and give viewers something new to wonder about.** "My brother
went missing" (what happened?) → "We found his car at the airport" (why?) →
"He bought a one-way ticket to Vegas" (why Vegas?) → … and they can't scroll.

Checks a short-video script for **open and closed loops**. A loop opens when the
script makes the viewer want something: a question, a promised list ("3 signs…"),
a tease ("here's the thing nobody tells you"), a delay ("I'll show you in a
second"), or a line that stops on a colon or mid-thought. It closes when the script
pays that off. People scroll away wherever nothing is open.

| Path | What |
| --- | --- |
| `index.html` | paste a script and see every loop drawn beside its lines, with a score and fixes |
| `check.mjs` | the same check from the terminal, for `.txt` scripts or the reel JSON scripts |
| `loops.js` | the detector both use (no dependencies) |

## Use it

Open `index.html` in a browser (it works from the file, with no server), or:

```bash
node reels/loops/check.mjs my-script.txt
node reels/loops/check.mjs reels/bold/scripts/*.json      # reel JSON: reads each beat's spoken text
pbpaste | node reels/loops/check.mjs                      # from the clipboard
node reels/loops/check.mjs script.txt --wpm 180 --gap 4   # speaking speed, idle seconds before a warning
node reels/loops/check.mjs script.txt --json              # the raw result
```

Write one spoken line per row. `HOOK:`-style labels and `0:03` timestamps are
ignored. The command exits with 1 if any script scores under 50.

## What it checks

- **Hook:** a loop opens in the first 3 seconds.
- **Payoff timing:** the hook's loop closes in the last 60% of the video, not right away.
- **Unclosed loops:** every question, tease or list gets paid off. A question for the
  comments, or a "part 2" tease, may stay open at the end on purpose.
- **Dead zones:** stretches with nothing open longer than the idle limit (5 s by default).
- **Chain:** most middle lines both answer an earlier loop and open a new one.
- **Hand-offs:** the next loop opens before, or right after, the current one closes.
- **Ending:** under 4 s of outro after the last payoff.

Timing is estimated from word count at 160 words per minute.

## Ask Claude

The built-in check finds loops from wording: questions, teases, lists, colons,
"but…" twists, and some unexplained statements ("went missing", "one-way
ticket"). It can't always tell when a plain sentence leaves viewers curious. On
the published page, **Ask Claude to read it** has Claude name what each line makes
the viewer wonder and which line answers it, and draws those loops instead.

## When it misreads a line

Mark the loop yourself: `[open: name]` at the end of the opening line and
`[close: name]` on the payoff line. A bare `[close]` closes the most recent open
loop. Untick **Auto-detect loops** on the page to check only your marks.

```
Why do most people quit the gym in week two? [open: gym]
It isn't motivation.
The real reason is boring. [close: gym]
```
