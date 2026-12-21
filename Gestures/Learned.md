# TODO
if have 1 hand - it control all 10 LEDS
if have 2 hands - have half LEDS controlled by 1 hand and half by the other
optional: if both hands are doing same action: animation, 2 thumbs up light moving up and down

Have the left side of the cpx controls by the hand that is more on the left side of the screen (x of wrist value) and not handness as it could be 2 lefts or 2 rights


``` Tera Term terminal connected the COM4 the debug line of the cpx, this looks good, ready to start making states for the cpx
Auto-reload is on. Simply save files over USB to run them or enter REPL to disable.
code.py output:
RAM free: 123696 bytes
Left: b'None' Right: b'None'
Left: b'Open Palm' Right: b'None'
Left: b'Four Fingers' Right: b'None'
Left: b'ILY' Right: b'None'
Left: b"Rock n' Roll" Right: b'None'
Left: b"Rock n' Roll" Right: b'Open Palm'
Left: b'None' Right: b'None'
```

Sinerios:
1 hand - all the lights on that 1 color
2 hands doing different gestures - half lights do one color and other do different color
2 hands doing the same gestures - cpx leds do all 1 color for 2 secs than a possible animation with that color (randomly or set per gesture)
no hands - idle

CPX is green at the start, goes idle when the message has left is "None" (aka there is no hands)


elif left is right and left in ACTIONS:
- only works if the strings of left and right is length of 10 or less for the cpx. So have to do ==
- is checks if the object is the same, == checks that the values are the same