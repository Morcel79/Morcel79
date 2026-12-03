# Walk-away sensor door

Make a lightweight cardboard flap for this tabletop demo. Start with the servo horn detached and check the direction before attaching the flap.

| Part | Uno connection |
|---|---|
| HC-SR04 VCC / GND | 5V / GND |
| HC-SR04 TRIG / ECHO | D7 / D8 |
| Micro servo signal | D5 |
| Servo power / ground | Regulated 5V servo supply / common ground with Uno |

Install Servo in Arduino IDE Library Manager and upload [sensor_door.ino](sensor_door.ino) with Arduino Uno selected. Move your hand within 25 cm to open. The flap stays open while your hand is within 35 cm and closes after two seconds away. A missing echo also counts as away. Try holding your hand still for five seconds, then stepping back. Adjust the two distance constants to suit your model.
