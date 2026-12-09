# Clock calendar coverage handoff: 2026–2028

**Task:** CLOCK-CAL-2028  
**Status:** Complete for the pinned NYSE 2026–2028 date range; dates outside it fail closed.  
**Worktree:** `bud/memory-research`, base revision `28714a04d755740e80d2ffd954a5454ef9a927d9`.  
**Scope:** Isolated System One time-component simulator only. No broker, order, provider, production, or original-checkout access.

## Work completed

- Pinned NYSE regular-session holidays for 2026, 2027, and 2028, plus the published early closes through 2028. The calendar source was checked on 2026-12-09: [NYSE Holidays & Trading Hours](https://www.nyse.com/trade/hours-calendars).
- Added an explicit `CalendarCoverageError` outside 2026-01-01 through 2028-12-31. Market-session lookups and trading-day stepping no longer silently infer a weekday is an open market day outside the pinned source data.
- Bounded recurrence expansion to the observation date. This avoids expanding today's due check into future market dates beyond the known calendar, including when a rule has been cancelled.
- Made user-facing readback explain when a market date cannot be verified and requires review.
- Added coverage for 2026–2028 closures and early closes, the 2028 New Year's Day weekend case, unknown-year fail-closed behavior, no due write for an unverified date, readable review guidance, and bounded recurrence expansion.

The 2028 list includes Jan 17, Feb 21, Apr 14, May 29, Jun 19, Jul 4, Sep 4, Nov 23, and Dec 25; early closes are Jul 3 and Nov 24. Jan 3, 2028 is open because New Year's Day falls on Saturday and is not observed that Monday.

## Verification

From `research/system_one/components/time`:

```text
PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with pytest --python 3.12 python -m pytest -p no:cacheprovider -q test_core.py
28 passed in 0.29s
```

The ordinary shell `python3` resolved to Xcode Python without pytest. The test run used the existing offline `uv` cache; it made no network or project dependency changes. An earlier expanded run exposed two issues: a cancelled recurrence was evaluated beyond its cancellation date, and a test expected the wrong first trading day. The recurrence expansion was bounded at the observation/cancellation date and the expected date was corrected; the final suite above passed.

## Changed-file SHA-256

| File | SHA-256 |
|---|---|
| `research/system_one/components/time/clock.py` | `d5582fd24619386c3a953c58380c3fd133fa98a168968da1f447f03e8705ecee` |
| `research/system_one/components/time/core.py` | `59635dd738c33772d278a171cfa16c8a6483f5222dcede8235a768cdb74a3a6f` |
| `research/system_one/components/time/readback.py` | `87e244b54f8797ada5a7ff2739c44ab83b6c7e82394a37534135af9d2551b2f9` |
| `research/system_one/components/time/test_core.py` | `c42146950c3713c7928e34fea91c0aa4b85b3559933238721fc870e9ac29e874` |

## Limits and next eligible work

This is pinned calendar data in a local simulator, not an exchange integration or a production clock. Dates outside 2026–2028 intentionally require review; the error does not establish venue availability, holiday policy for another exchange, or current market status. Before relying on later dates, refresh and review the authoritative calendar, extend the coverage boundary, and add boundary tests for the new horizon. No production or readiness gate advanced.

The separate active worker lanes remain on native migration, queue pacing, native acceptance, and receipt reconciliation. This Clock packet is complete and independent of their claimed paths.
