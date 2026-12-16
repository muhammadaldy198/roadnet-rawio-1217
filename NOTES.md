# Road Networks entry notes

## What this entry does

- Reads every input map placed in the input directory.
- Writes one output file per input map in the output directory.
- Prints nothing to standard output during a normal graded run.
- Uses only the Python standard library.
- Runs under `python3 -P -s` with no site packages available.
- Is deterministic: the same input always yields the same output.

## Input shape covered

- Up to 32 maps in a single run.
- Each map may hold up to 5000 nodes.
- Each map may hold up to 25000 directed roads.
- Up to 10 hub nodes may be named per map.
- Road weights range from zero to one million.
- Self loops are allowed and must not break the search.
- Parallel roads between the same pair are allowed.
- Zero-weight roads are allowed and handled exactly.
- Unreachable nodes contribute nothing to the answer.
- Answer sums can exceed ten trillion, so exact integer
  arithmetic is required end to end.

## Output shape covered

- One line per map in the output file.
- The line carries the reachable count first.
- The line carries the exact distance sum second.
- A single space separates the two numbers.
- The file ends with a trailing newline.

## Verification performed before submission

- The three public examples match the reference byte for byte.
- Edge maps cover zero weights and self loops.
- Edge maps cover parallel roads and unreachable nodes.
- Edge maps cover the small-weight boundary on both sides.
- Edge maps cover long chains with large exact sums.
- Eight hundred fuzz maps were compared against an
  independent oracle implementation of the same problem.
- Dense-map fuzz cases were compared against the oracle too.
- A grader simulation ran the entry from an empty working
  directory with a clean environment and isolated flags.
- The repository was checked for cache directories and
  stray build artifacts before bundling.
- The README badges point at the live bounty page.

## Reward-track notes

- The previous counting entry was never timed, so it took
  no reward even though it finished correctly.
- This rebuild exists to fix that problem first.
- Success means a timed result with prize eligibility,
  not merely a checked submission.
- If the timed result still misses the contender cut,
  the next step is a new mechanism, not a resubmission
  of this same code.

## Reproducing the local checks

- Run the bundled test file with isolated Python flags.
- Run it from an unrelated working directory, not the repo.
- Compare the public examples against the reference output.
- Re-run the fuzz comparison after any solver change.
- Confirm no cache directory appears inside the repo.
- Confirm the working tree is clean before bundling.
- Confirm the pushed commit matches the bundled commit.
- Confirm the submission stage and payout wallet after
  submitting, then poll the timed result and the prize
  eligibility flag before calling the entry on track.
