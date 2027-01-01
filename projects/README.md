# Projects

<!-- Made by build_list.py. Edit the three lines in each project, not this page. -->

15 small projects in Python and Arduino. The last column says what has really been
tested, and what has not.

| Project | What it does | What you need | Tested for real? |
|---|---|---|---|
| [Bounce height](bounce_height/) | Estimates how high a ball bounced from the time between two impacts. | Python only, plus a sound recording of the bounces | Checked on a made-up recording. No comparison with a ruler recorded yet. |
| [Card scanner](card_scanner/) | Recognizes up to three RFID cards and counts each one's taps. | Arduino Uno, RC522 card reader, level shifter, two LEDs, two 330 ohm resistors | An early build told real cards apart, but its lights did not respond. No later test recorded yet. |
| [Cart audit](cart_audit/) | Shows how often a laundromat runs out of free carts during a shift. | Python only | The built-in example gives the expected answer. No count from a real shift recorded yet. |
| [Coin ring](coin_ring/) | Guesses whether a dropped coin was a penny, nickel, dime or quarter from its ring. | Python only, plus a microphone and coins | Tested on simulated sound only. Not yet tried on real coins, so there is no accuracy result. |
| [Compression lab](compression_lab/) | Shows how the order of data changes how small it can be compressed. | Python only | Tested. Every run unpacks its results and checks them against the original. |
| [Detergent shelf light](detergent_shelf_light/) | Turns on a light when a detergent shelf is running low. | Arduino Uno, HC-SR04 distance sensor | No test on a real Arduino recorded yet. |
| [Dropoff bin](dropoff_bin/) | Matches a laundry bag to a customer's card, prints a numbered label and tracks turnaround time. | Python for the demo. The full model adds an Arduino Uno, RC522 card reader, level shifter, servo and label printer | Order tracking tested in demo mode with made-up orders. No test on a real Arduino recorded yet. |
| [Dryer queue](dryer_queue/) | Estimates when the next laundromat customer can start a dryer. | Python only | The built-in example gives the expected answer. No comparison with real waits recorded yet. |
| [Paper light meter](paper_light_meter/) | Compares how much light gets through different papers. | Arduino Uno, photoresistor, 10k ohm resistor, flashlight | No test on a real Arduino recorded yet. |
| [Promo test](promo_test/) | Plans a fair test of a store promotion, then checks whether the result could be luck. | Python only | Tested on simulated and made-up days only. Not yet used on a real promotion. |
| [Ramp friction](ramp_friction/) | Measures how well an eraser grips a surface by tilting a ramp until it slides. | Python only, plus cardboard, an eraser and a ruler | The built-in example gives the expected answer. No real ramp measurements recorded yet. |
| [Sensor door](sensor_door/) | Opens a small cardboard door when a hand comes near and closes it after the hand leaves. | Arduino Uno, HC-SR04 distance sensor, small servo, 5V servo supply | No test on a real Arduino recorded yet. |
| [Tap tempo](tap_tempo/) | Shows the tempo, in beats per minute, as you tap a button. | Arduino Uno, push button | No test on a real Arduino recorded yet. |
| [Vibration counter](vibration_counter/) | Counts taps and shakes on a table in 10-second windows. | Arduino Uno, SW-420 vibration sensor | No test on a real Arduino recorded yet. Not for use on running machines. |
| [Washer mix](washer_mix/) | Finds the cheapest set of washers for one big load of laundry. | Python only | The built-in example gives the expected answer. Uses example prices, not checked against posted ones. |
