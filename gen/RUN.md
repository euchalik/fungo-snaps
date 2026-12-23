# Fungo journal

Runs automatically: .github/workflows/journal.yml (GitHub Actions, every 3 hours, no Claude). It shoots with gen/plan.py, picks a frame and a caption with gen/auto.py (mask frames + gen/bank.json), and pushes.
To add captions, edit gen/bank.json. To run it now: Actions tab > Fungo journal entry > Run workflow.

## Doing one entry by hand (with Claude)

Eric's rules: do the whole run without stopping or asking. American spelling. Never tell him something is done unless you checked it.

1. `add_repo` euchalik/fungo-snaps with access "push", clone it to /home/claude/fungo-snaps (shallow). Then `bash /home/claude/fungo-snaps/gen/setup.sh` (builds the game copy; about a minute).
2. `cd /home/claude/fungo-snaps && python3 gen/plan.py` (10 to 25 minutes; give the command a long timeout, or run it in the background and wait). It prints the run folder.
3. Look at `<run folder>/sheet.jpg`, then open the best 2 or 3 frames full size. Pick ONE frame where:
   - Fungo is clearly visible, whole or nearly whole, face showing, eyes open.
   - No black frame, no sparkle burst over him, no tutorial text, no giant floating icon over him.
   - Arms look natural (the clips are the game's own: arms-up cheer, wave, idle). Reject any twisted arm or distorted body.
   - Something worth a journal line is in frame (a creature, an object, a view).
   If no frame passes, stop: add nothing, push nothing.
4. Write the card. Read `<run folder>/plan.json` ("today" = the entries already written today in this same level, oldest first).
   - Caption: 1 to 5 words, varied form ("Fungo found apples", "A very tall friend", "Is that the Earth...?"). No level names, no labels, no "…" or "!!".
   - Note: 1 or 2 short sentences in Fungo's journal voice: an unearthly traveler, curious, a little funny. About what is really in the photo. It can follow on from today's earlier entries ("The snail again."). Check the grammar.
   - Never repeat a caption or note already used today.
5. `python3 gen/card.py <run folder> <frame.png> "<caption>" "<note>"`, then view the rendered `<run folder>/<id>_f.jpg` and `_b.jpg` to check them.
6. `git add journal journal.json && git commit -m "Journal: <caption>" && git -c push.negotiate=true push origin main`. If the push is rejected, `git pull --rebase` once and push again.
7. Reply in one line: the caption, and the level.
