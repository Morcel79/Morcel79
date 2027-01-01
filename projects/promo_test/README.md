# Promotion test planner

- Summary: Plans a fair test of a store promotion, then checks whether the result could be luck.
- Needs: Python only
- Status: Tested on simulated and made-up days only. Not yet used on a real promotion.

"We ran a deal on Tuesday and it was busy" does not show that the deal worked.
Tuesday may have been busy anyway. This tool compares promotion days with normal
days of the same weekday, and says how often luck alone would give a gap that big.

## Plan it first

    python3 promo_test.py plan --average 100 --spread 20 --lift 10

- `average` is the customers or loads on a typical day.
- `spread` is the standard deviation between days of the same weekday.
- `lift` is the smallest change worth noticing, in percent.

This example needs 63 promotion days and 63 normal days, about 18 weeks. Small
changes take a long time to see, so it helps to know that before paying for a deal.
The plan aims to notice a real change of that size about 8 times in 10.

## Run it fairly

1. Get the owner's okay, and choose the number of days before you start.
2. For each weekday, flip a coin for the first week, then alternate. Mondays go
   promotion, normal, promotion, normal. Do not pick the days that look slow.
3. Count the same thing the same way every day.
4. Do not stop early because the numbers look good. Stopping at a lucky moment
   makes luck look like a result.

## Check the result

    python3 promo_test.py check sample_days.csv

`sample_days.csv` is made up. It was generated with an 8% lift built in, so it is
not evidence that any promotion works. Each row has a weekday, `yes` or `no` for
the promotion, and a count.

The program shuffles the promotion labels within each weekday 10,000 times and
reports how often a gap at least as big appears. A small percentage means luck is
a poor explanation. It is not the chance that the promotion worked, and it does
not say whether the extra customers paid for the discount.

## Keep real numbers private

Save real counts as `my_days.csv` in this folder. Git ignores that file, so it
will not be uploaded to this public repository.

## Tests

    python3 -m unittest

Limits: a holiday, bad weather or a nearby closure can still tilt a short test, and
people may move a visit to a promotion day instead of making an extra one.
