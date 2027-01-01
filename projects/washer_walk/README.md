# When does a washer start to walk?

- Summary: Predicts the spin speed at which an off-balance washer starts to slide across the floor.
- Needs: Python only
- Status: The formula was checked against a direct calculation at every angle. Not compared with a real washer.

A wet blanket that bunches up on one side of the drum pulls outward as it spins.
Friction holds the washer still until that pull gets too strong.

    python3 washer_walk.py
    python3 washer_walk.py --unbalanced 2 --grip 0.3
    python3 washer_walk.py --drum vertical

The starting numbers are examples, not measurements of a real machine.

## The physics

The off-balance laundry has mass `m` and sits `r` from the center. Spinning at `w`
radians a second, it pulls outward with

    F = m * r * w^2

Doubling the speed makes the pull four times stronger, so a washer can be calm
at one speed and walk at the next.

**Top loader.** The drum spins flat, so the pull is always sideways. The washer
(total mass `M`, friction coefficient `u`) slides when `F > u * M * g`.

**Front loader.** The drum spins upright, so at angle `a` the pull is part
sideways and part up. Lifting makes the floor push back less, which weakens the
grip:

    F * cos(a) > u * (M * g - F * sin(a))

Move the `F` terms to one side: `F * (cos(a) + u * sin(a)) > u * M * g`. The
largest the bracket can get is `sqrt(1 + u^2)`, so the washer first slides at

    F = u * M * g / sqrt(1 + u^2)

The test file checks this against 36,000 angles without using the formula.

## Try these questions

1. Which matters more: half the off-balance laundry, or half the spin speed?
2. What does a slippery floor do? Try `--grip 0.2` and `--grip 0.8`.
3. `ramp_friction` measures a friction coefficient with a ramp. Try one of your own
   results here as `--grip`, for a model washer made of the same material.

## What it leaves out

- Real washers hang the drum on springs and dampers. `--passed 0.1` pretends only a
  tenth of the force reaches the floor. That share is a guess, and it really changes
  with speed.
- It finds where sliding could start, not how far the washer moves.
- Commercial washers are often bolted down. This is not a safety tool, so don't
  overload or unbalance a real machine to test it.
