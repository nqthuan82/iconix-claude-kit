# Review policy — <project>

> Optional. Copy to the project root as `REVIEW.md` (or the path in `review.policy_file`).
> The iconix-reviewer reads it at every Phase 9 review (`governance-reference.md` §3).

## Passes (in order)

1. Bugs and correctness
2. Security (with the security pack: check 9)
3. Compliance with the UC, SD and class model (drift)
4. Project standards: <link or list>

## Important (blocks the merge)

- <e.g. any drift from the SD or class model>
- <e.g. a missing test for a UC course>
- <e.g. an unhandled error on an external call>

## Nit (never blocks)

- <e.g. naming that is legal but inconsistent>
- <e.g. comment wording>

**Nit cap:** <N> per review (more are reported as a count)

## Skip

- <e.g. src/**/Generated/**>
- <e.g. vendor/**>
