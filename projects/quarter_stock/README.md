# How many quarters for the weekend?

Too few quarters and the change machine runs out. Too many and cash sits idle.
This reads the quarters used on past weekends, resamples them thousands of times,
and shows the chance of running out at each stocking level.

- Summary: Estimates the chance the change machine runs out of quarters on a weekend, from past weekends.
- Needs: Python only
- Status: Tested on made-up weekends only, not yet on real ones.

`sample.csv` is made up, so its numbers say nothing about any real laundromat.

## Try it

Run these from this folder. Nothing needs installing beyond Python 3.

    python3 quarter_stock.py sample.csv
    python3 quarter_stock.py sample.csv --risk 20

## Record real weekends

Make a file called `weekends.csv` in this folder with the same three columns:

    weekend,quarters_used,ran_out
    2026-01-03,2840,no

- **weekend**: the Saturday's date.
- **quarters_used**: quarters at the start, plus any added, minus quarters left at the end.
- **ran_out**: `yes` if the machine was ever empty that weekend, even briefly.

**This repository is public.** Git ignores every CSV here except the sample, so the
real file stays on your computer. Keep your own backup, and don't paste real results,
cash figures or refill times into the repository.

## Read the table

| Column | Meaning |
|---|---|
| Quarters, Cash | Everything you have for the weekend, refills included |
| Runs out | Average chance over all the resamples (also drawn as bars) |
| 90% range | How far that chance moves between resamples |
| Cautious | The chance if the coming weekend is counted as one more that could run out |
| Left over | Cash still sitting there after a typical (median) weekend |

`--risk` is the chance of running out you can accept, in percent. The suggested stock
is the lowest level whose **cautious** chance is within it. Deciding on that risk is the
business question: compare an empty machine with the extra cash left over.

## How it works

Put 12 weekends in a hat. Draw one, write it down, put it back, and repeat 12 times.
That is one resample. Count how many of its weekends needed more than the stock. After
5,000 resamples, the average is the chance of running out, and the spread shows how
little 12 weekends can tell you.

Resampling has a blind spot: it can never draw a weekend busier than your busiest, so
it says 0% above that. If weekends are alike, the next one has a 1 in 13 chance of being
the busiest of all 13, about 8%. The cautious column adds that in. It is also why 12
weekends can't support a 5% risk: that takes at least 19.

## Limits

- When the machine runs out, nobody knows how many more quarters were wanted. Those
  weekends count as running out at every level, so a few of them raise every chance.
- It assumes the coming weekend is like the recorded ones. Holidays, price changes and
  new machines break that.
- It treats weekends as independent, so a busy season that lasts for weeks can fool it.

Tests: `python3 -m unittest`
