P12: DONE_WITH_CONCERNS
Ran in: C-cloud, Sonnet
Did: the shared pipeline (guard, gate, board, profile), tools/check.py. No page, image or asset change.
Evidence: the pull request of branch restructure/P12.
Not verified: the live site; the session hooks in a new session.
Rulings: in docs/CHANGELOG.md.
For Pedro: merge the pull request with the label guard-change; then `sh guard/ruleset.sh --apply shomen-sports` from a toolkit clone on the laptop; then `python3 .agent/board.py next`.
NEXT: the merge of the pull request.
Where: phone (GitHub) | Model: none | Other place: laptop for the ruleset
Paste:
  Read AGENTS.md. Run python3 .agent/board.py next --agent.
Notes:
