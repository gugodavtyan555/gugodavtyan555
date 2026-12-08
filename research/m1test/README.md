# M1 (1-minute expiry) feasibility test

Conclusion: NO edge found at 1-minute expiry, with 28 days of Yahoo 1-minute FX data (25 pairs).
- RSI(14) M1 extreme reversion: ~53-55% win rate (train ≈ test, consistent) — below the 55.6% break-even at 80% payout.
- Trend (M15+M5 agree, M1 confirms): ~47-48% — worse than random.
A 7-day-only test previously showed a misleading test>train pattern (55% test vs 52.5% train) that
disappeared once the sample was extended to 28 days by stitching four 7-day Yahoo chunks together
(period1/period2 params allow up to 30 days back for 1m interval, 7 days per request).
Decision: the bot's "best signal" button stays 5-minute only; no 1-minute signal was added.
