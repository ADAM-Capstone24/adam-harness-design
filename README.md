# ADAM Harness Design

Wire harness designs for the ADAM capstone project.

## Files
- `ADAM-Connector-Library.harnesslib` — shared parts library (wires, cables, contacts, connectors)
- `*.harness` — individual harness designs

## Team workflow
1. `git pull` before you start working.
2. Only one person edits a given `.harness` file at a time — tell the team in chat before you start.
3. Work on a branch (`git switch -c your-name/change`), commit, push, and open a pull request.
4. The library is owned by @Mthanson1 (see `.github/CODEOWNERS`); changes need their approval. Ask them before adding or changing parts.
5. Harness files keep their own copies of parts, so updating the library won't change existing harnesses until those parts are refreshed.
6. If you hit a merge conflict in a `.harness` file, don't hand-edit it. Keep one version (`git checkout --ours` or `--theirs`) and redo the other changes in the tool.

## Checking parts against the library
Harness files keep their own copies of library parts, so they can drift out of date.
Run `python check_parts.py` to list any part that no longer matches the library
(matched by part number). It only reports; update flagged parts in the harness tool.
