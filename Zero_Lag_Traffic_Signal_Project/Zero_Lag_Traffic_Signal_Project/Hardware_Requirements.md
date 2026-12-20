# Hardware Requirements

| # | Item | Quantity | Role |
|---|------|----------|------|
| 1 | Laptop with webcam (built-in or USB) | 1 | Video capture and processing |
| 2 | Arduino Uno | 1 | Drives the LEDs |
| 3 | Red LED | 1 | Red signal, pin D8 |
| 4 | Green LED | 1 | Green signal, pin D9 |
| 5 | Resistor, 220 ohm | 2 | Current limiting for each LED |
| 6 | Jumper wires | several | Connections |
| 7 | USB cable (type A to type B) | 1 | Power, programming and serial link |

Not used: ESP32, ESP32-CAM, Raspberry Pi, servo motors, yellow LED.

Circuit: see `Diagrams/Circuit_Diagram.png`.

Notes:
- Use a 220 ohm resistor in series with each LED. With the Uno's 5 V output this limits the
  current to roughly 10-15 mA, a typical safe value for a standard indicator LED.
- Use the same Arduino Uno's GND for both LED cathodes.
