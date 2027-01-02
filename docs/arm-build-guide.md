# Crawlrover arm build guide

Draft, 30 December 2026. Not yet tested on real hardware.

> ⚠️ **Do not buy parts or wire from this guide for the first prototype.** [Prototype v1](https://github.com/weiboz0/crawlrover/blob/main/docs/designs/001-prototype-v1.md) uses a simpler two-joint lift with different power wiring, limits and controller settings. This guide describes the later five-joint arm and needs the same safety corrections first.

## Before you start

This guide builds a five-joint camera arm for the Overlander-T from the goBILDA parts already ordered, in seven stages. Finish each stage’s check before starting the next. The [arm design page](arm-design.html) explains why each part and size was chosen.

### Safety rules for every stage

- An adult supervises all battery wiring, soldering, cutting and drilling.
- Take the battery out before touching any wire or gear.
- Never connect the 20 V battery straight to a servo.
- Keep fingers, hair and sleeves away from the gears. They are strong enough to injure.
- Clamp the arm down before powering it on a bench, and wear safety glasses.
- Stand clear when you press the emergency stop. The arm loses power and can fall.
- Do not operate the rover from inside a crawl space. An adult handles any retrieval.

### Joint names and angles

| Joint | What it does | Zero position | Positive direction |
| --- | --- | --- | --- |
| J1 base | Turns the arm | Facing forward | Left |
| J2 shoulder | Lifts the upper arm | Level, pointing forward | Up |
| J3 elbow | Bends the forearm | In line with the upper arm | Up |
| J4 wrist | Tilts the camera | In line with the forearm | Up |
| J5 pan | Turns the camera sideways | Straight ahead | Left |

## Parts and tools

Most of the structure is already ordered. The electronics are not.

### Already ordered

| Part | Quantity | Used for |
| --- | --- | --- |
| Overlander-T with battery and charger | 1 | Chassis |
| Shark-3 servo gearbox | 1 | J2 shoulder |
| Stingray-3 servo gearbox | 2 | J1 base and J3 elbow |
| Servo Starter Pack | 1 | J4 wrist, J5 pan, servo programmer, extension cables |
| 1120 U-Channel bundle | 1 | Upper arm (216 mm piece) and shoulder support (72 or 96 mm piece) |
| 1121 Low-Side U-Channel bundle | 1 | Forearm (168 mm piece) and camera mount (48 mm piece) |
| Grid plate, 88 × 232 mm | 1 | Base of the arm |
| goRAIL, gusseted angle mounts, standoffs | Assorted | Bridge, bracing and spacing |

### Buy before stage 2

- [ ] Pololu Mini Maestro 12 servo controller, and a USB cable to fit it
- [ ] Adjustable step-down regulator: accepts at least 24 V, set to 7.0 V, 15 A continuous
- [ ] 15 A fuse and holder
- [ ] Emergency stop switch rated for at least 15 A DC
- [ ] goBILDA Servo Power Distribution Board (3108-2827-0801)
- [ ] Current sensor that reads up to at least 20 A and works with a Raspberry Pi
- [ ] Separate 5 V supply for the Raspberry Pi 5, rated for 5 A
- [ ] Wire rated for 15 A or more, connectors that match your battery dock, and heat-shrink

### Buy after the dry fit in stage 4

- [ ] Bearing support for the base, and Idler Bearing-Hubs (1608-0001-0001) for the shoulder and elbow
- [ ] M4 screws, 8 mm REX shafts and spacers in the sizes you measured
- [ ] USB camera that focuses as close as 100 mm, and a dimmable LED ring
- [ ] Cable sleeve, cable ties and foam padding

### Tools

- 2.5 mm and 3 mm hex keys (both come in the Servo Starter Pack)
- Multimeter, calipers or a steel ruler, and a kitchen scale that reads to 1 g
- Two or more clamps and a solid bench
- Weights totalling 570 g, plus string
- Thermometer that can read a servo case, such as an infrared one
- **A Windows or Linux PC** for setting up the Maestro. Its setup program does not run on a Mac or a Raspberry Pi.

## Stage 1: Check and measure the real parts

The folded arm has only about 13 mm to spare under the 406 mm (16 in) height limit, so measure before building.

- [ ] **1.1** Tick every delivered item off against the order.
- [ ] **1.2** Check the gearbox part numbers. The Shark-3 should be 3216-0001-0003 and each Stingray-3 should be 3215-0001-0003. Those are the “feedback mode” versions, which hold a position.
- [ ] **1.3** If a number has 0002 in the middle, it spins continuously instead. Switch the Stingray-3 with the programmer in the Servo Starter Pack. The Shark-3 needs a different one, the DPC-11.
- [ ] **1.4** Assemble the Overlander-T from its [goBILDA instructions](https://www.gobilda.com/content/user_manuals/3209-0013-0003_assembly-instructions.min.pdf), and test it with its own remote before adding anything.
- [ ] **1.5** Measure the chassis and gearboxes, and fill in the table below.
- [ ] **1.6** Weigh the channel pieces, gearboxes, servos and ServoBlocks. Write the results in the build log.
- [ ] **1.7** Add up the height stack: deck + bridge + base gearbox + rotating plate + shoulder axis height above that plate.

| Measurement | Expected | Measured |
| --- | --- | --- |
| Ground to top of deck | About 147 mm |  |
| Top of side tabs above ground | About 195 mm |  |
| Deck door, width × length | About 145 × 290 mm |  |
| Door handle height above deck | Under 16 mm |  |
| Base Stingray-3, height when standing upright | About 75 mm |  |
| Shoulder axis above rotating plate | About 41 mm |  |
| **Shoulder axis above ground** | **About 285 mm** |  |

**Check:** the shoulder axis is no more than 298 mm above the ground. If it is higher, stop and lower the base mount on paper first.

## Stage 2: Wire and test the servo power

Build and prove the power supply before any servo is connected. An adult supervises this whole stage.

```text
Servo power
  20 V battery -> 15 A fuse -> emergency stop -> 7.0 V regulator -> current sensor -> servo board -> 5 servos

Computer and control (separate branch from the battery, before the emergency stop)
  20 V battery -> fuse -> 5 V supply -> Raspberry Pi 5 -> USB -> Mini Maestro -> signal and ground -> servo board
```

The emergency stop cuts servo power but not the computer.

Servo current never passes through the Raspberry Pi or the Maestro. They share only a ground connection with the servo board.

- [ ] **2.1** Take the battery out. Sketch the wiring on paper with wire colours, and have your supervisor check it.
- [ ] **2.2** Wire the fuse as close to the battery connection as you can, then the emergency stop, then the regulator input.
- [ ] **2.3** Wire the 5 V supply for the Raspberry Pi as a separate branch, before the emergency stop. Give it the fuse size its manual asks for.
- [ ] **2.4** With no battery, use the multimeter to check for shorts between positive and negative at every connection.
- [ ] **2.5** Check polarity at the regulator input, fit the battery, and switch on with nothing on the regulator output.
- [ ] **2.6** Adjust the regulator to 7.0 V. Lock the adjuster or cover it with tape.
- [ ] **2.7** Press the emergency stop. The regulator output must fall to zero while the 5 V supply stays on.
- [ ] **2.8** Remove the battery, then connect the current sensor and the servo board.
- [ ] **2.9** Switch on again and measure 7.0 V at the servo board pins, with positive and negative the right way round.
- [ ] **2.10** Insulate every bare joint and secure the wires so nothing can pull loose.

> ⚠️ Keep the servo supply between 6.5 V and 7.4 V. The Shark-3 needs at least 6.0 V, and the wrist servos allow at most 7.4 V.

**Check:** 7.0 V at the servo board, correct polarity, and the emergency stop cuts servo power every time in ten tries.

## Stage 3: Set up the controller and centre the servos

Set every servo to its middle position before attaching any arm part. Otherwise a joint can swing into the chassis the first time it powers on.

### Set up the Maestro

- [ ] **3.1** Install the Maestro Control Center on a Windows or Linux PC, using the [Pololu guide](https://www.pololu.com/docs/0J40/all).
- [ ] **3.2** Connect the Maestro by USB and open the Channel Settings tab.
- [ ] **3.3** Enter the limits, speed and acceleration below for channels 0 to 4.
- [ ] **3.4** Set “On startup or error” to **Ignore** on all five channels. The factory setting turns the pulses off after an error, which lets the arm drop.
- [ ] **3.5** In Serial Settings, choose **USB Dual Port**, and tick **Never sleep**. Leave the serial timeout off.
- [ ] **3.6** Click Apply Settings, unplug the Maestro, plug it back in and confirm the settings were kept.

| Channel | Joint | Min (µs) | Max (µs) | 1500 µs means | Speed | Acceleration |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | J1 base | 1000 | 2000 | Facing forward | 2 | 1 |
| 1 | J2 shoulder | 1333 | 1658 | Upper arm straight up (90°) | 1 | 1 |
| 2 | J3 elbow | 1200 | 1767 | Forearm bent down 60° (−60°) | 2 | 1 |
| 3 | J4 wrist | 767 | 2233 | In line with the forearm | 4 | 1 |
| 4 | J5 pan | 900 | 2100 | Straight ahead | 4 | 1 |

These speeds all work out to about 15° per second. The Shark-3 moves 0.60° per µs, the Stingray-3 0.30° and the 25-2 servo 0.15°.

### Centre each servo, one at a time

- [ ] **3.7** With servo power off, connect one bare servo or gearbox to the servo board and its signal to the Maestro. Match signal, positive and ground on both ends.
- [ ] **3.8** Clamp it down, turn on servo power, then enable its channel at 1500 µs.
- [ ] **3.9** Move it 50 µs each way. Note which way it turns as the number rises.
- [ ] **3.10** Return it to 1500 µs and mark the hub and housing with a paint pen, so you can see the centre later.
- [ ] **3.11** Turn off servo power, label the cable with its joint name, and repeat for the other four.

**Check:** all five move smoothly, stop at their marks, and draw little current when still. A servo that buzzes, heats up or spins without stopping needs fixing first.

## Stage 4: Build and load test the shoulder and elbow

These two joints carry the arm, so prove them on a bench before building the rest.

### Dry fit

- [ ] **4.1** Lay out the 216 mm 1120 channel (upper arm) and the 168 mm 1121 channel (forearm).
- [ ] **4.2** Mark the shoulder and elbow axes 192 mm apart on the upper arm. Mark the elbow and wrist axes 144 mm apart on the forearm.
- [ ] **4.3** Hold the parts together with a few loose screws and fold them by hand. The forearm must pass beside the upper arm without touching the gears.
- [ ] **4.4** Measure the screw lengths, spacers, shafts and bearings you need, then order them. Screws must not reach the gears or servo inside a gearbox.

### Shoulder

- [ ] **4.5** Bolt a 72 or 96 mm piece of 1120 channel upright on the grid plate. Brace it with gusseted angle mounts.
- [ ] **4.6** Clamp the grid plate to the bench at two or more points.
- [ ] **4.7** Bolt the Shark-3 housing to the upright with its output shaft level. Only the hub should turn.
- [ ] **4.8** Set channel 1 to 1500 µs. Bolt the upper arm to the hub so it points **straight up**.
- [ ] **4.9** Support the other side of the shoulder with an idler bearing, lined up with the gearbox shaft.

### Elbow

- [ ] **4.10** Turn servo power off and lay the upper arm down.
- [ ] **4.11** Bolt a Stingray-3 housing to the far end of the upper arm, with its shaft parallel to the shoulder shaft.
- [ ] **4.12** Hold the arm, turn power on and set channel 2 to 1500 µs. Bolt the forearm on so it bends **60° down** from the upper arm’s line.
- [ ] **4.13** Add an idler bearing on the other side of the elbow.

### Stops, cables and direction

- [ ] **4.14** Fit solid stops just beyond each joint’s limits: −10° and 185° at the shoulder, −150° and 20° at the elbow.
- [ ] **4.15** Leave a loose cable loop at each joint. Move the arm by hand with power off and check that nothing pulls tight or nears a gear.
- [ ] **4.16** Raise the pulse by 20 µs on each joint. If it moves down instead of up, that joint is reversed: use 3000 minus each pulse value in this guide, including its limits.
- [ ] **4.17** Move slowly to each limit and confirm the software stops the joint before it touches the solid stop.

### Load test

Hanging 570 g at the wrist loads the shoulder with 2.65 N·m, the same as the finished arm with a 250 g camera head.

- [ ] **4.18** Put padding under the arm and keep everyone clear of its path.
- [ ] **4.19** Hold the arm straight out: channel 1 at 1350 µs and channel 2 at 1700 µs.
- [ ] **4.20** Hang 200 g at the wrist axis, 336 mm from the shoulder. Hold for 2 minutes and record current and servo temperature.
- [ ] **4.21** Repeat with 400 g for 2 minutes.
- [ ] **4.22** Hang 570 g for 10 minutes, checking temperature every minute.
- [ ] **4.23** With 570 g still on, raise and lower the shoulder by 20° five times.

**Stop at once** if a servo passes 60 °C, smells hot, slips, or if a bracket bends.

**Check:** the arm holds 570 g for 10 minutes below 60 °C, and the tip sags no more than 10 mm. If it fails, shorten the forearm or lighten the camera before going on.

## Stage 5: Add the base, wrist and camera

Keep the arm on the bench for this stage. Remove the battery before each mechanical step.

### Rotating base

- [ ] **5.1** Take the shoulder upright off the grid plate.
- [ ] **5.2** Mount the second Stingray-3 upright at the centre of the grid plate, with its shaft pointing up. Leave room for its servo and cable.
- [ ] **5.3** Add a bearing support around or beside the gearbox, so the bearing carries the arm’s tilting load and the gearbox only turns it.
- [ ] **5.4** Set channel 0 to 1500 µs, then bolt the rotating plate to the hub and bearing.
- [ ] **5.5** Bolt the shoulder upright to the rotating plate, with the arm’s forward direction facing the front of the grid plate.
- [ ] **5.6** Push gently on the shoulder from each side. The plate must not rock.
- [ ] **5.7** Turn the base slowly through ±150° with the arm folded. Check that no cable tightens.

### Wrist and pan

- [ ] **5.8** Fit a 25-2 servo into each Compact ServoBlock.
- [ ] **5.9** Bolt the first ServoBlock to the end of the forearm, 144 mm from the elbow axis and parallel to it. This is J4.
- [ ] **5.10** Set channel 3 to 1500 µs, then attach the second ServoBlock in line with the forearm. Its shaft points up when the forearm is level. This is J5.
- [ ] **5.11** Set channel 4 to 1500 µs, then attach the 48 mm channel as the camera mount, facing straight ahead.

### Camera and light

- [ ] **5.12** Mount the USB camera with its lens about 60 mm from the wrist axis.
- [ ] **5.13** Mount the LED ring around or beside the lens, so it does not shine into it.
- [ ] **5.14** Weigh the camera, light and mount together. The limit is 250 g.
- [ ] **5.15** Run the camera, light and servo cables along the arm in sleeve, with a loose loop at every joint.
- [ ] **5.16** Cover all exposed gears with printed or bent guards.

**Check:** every joint reaches both limits without a cable pulling, rubbing or touching a gear, and the camera picture stays steady while the arm is still.

## Stage 6: Write the control software

The simulated arm is written: limits, poses, the hold rule, the web controls and the driving limit all work without hardware. The Maestro driver and current sensor still need the real parts. The driving limit still has the gap described in step 6.8.

### Build it in this order

- [x] **6.1** Add an `Arm` interface and a simulated arm, following the pattern of the existing `Drive`.
- [x] **6.2** Add the joint limits from stage 3. Refuse any command outside them.
- [x] **6.3** Add the poses below, and test them in simulation.
- [x] **6.4** Add the hold rule: with no arm command for 0.5 s, stop moving but **keep sending the last position**.
- [ ] **6.5** Add the Maestro driver. On a Raspberry Pi its command port is usually `/dev/ttyACM0`.
- [ ] **6.6** Read the current sensor. If servo current stays high for 0.5 s, hold and warn the operator. Set the limit from the stage 4 readings.
- [x] **6.7** Add hold-to-move buttons, pose buttons and a Hold button to the web page.
- [ ] **6.8** Limit driving to 0.3 m/s unless the arm is folded. Partly done: a fast drive command sent just after an arm command still gets through. Fix this before stage 7.
- [ ] **6.9** Make shutdown fold the arm first, then stop.

### Pose settings

| Pose | J2 / J3 / J4 angles | Channel 1 (µs) | Channel 2 (µs) | Channel 3 (µs) |
| --- | --- | --- | --- | --- |
| Folded | 180° / −145° / −35° | 1650 | 1217 | 1267 |
| Forward | 55° / −70° / 15° | 1442 | 1467 | 1600 |
| Look up | 150° / −130° / 70° | 1600 | 1267 | 1967 |
| Look down | 35° / −95° / 0° | 1408 | 1383 | 1500 |
| Straight out (tests only) | 0° / 0° / 0° | 1350 | 1700 | 1500 |

For all of these, J1 and J5 stay at 1500 µs. Convert any other angle with these formulas:

- **J1 base:** 1500 + angle ÷ 0.30
- **J2 shoulder:** 1500 + (angle − 90) ÷ 0.60
- **J3 elbow:** 1500 + (angle + 60) ÷ 0.30
- **J4 wrist and J5 pan:** 1500 + angle ÷ 0.15

### Safe start and stop

Servos cannot report where they are, and the first move after power-on ignores the speed limit. The arm must therefore already be in the position you command first.

1. Before power-on, place the arm by hand in the folded pose, on its rest.
2. Start the Raspberry Pi and the software. Send no arm commands yet.
3. Turn on servo power and stand clear.
4. Send the folded pose as the first command.
5. To finish, fold the arm, wait until it stops, then turn off servo power.

### Bench tests

- [ ] **6.10** Move through every pose at the normal slow speed, with a hand on the emergency stop.
- [ ] **6.11** Disconnect the laptop’s network while a joint is moving. The arm must stop and hold.
- [ ] **6.12** Stop the rover program while the arm is raised. The arm must hold its position.
- [ ] **6.13** Restart the Raspberry Pi with the arm folded and confirm nothing jumps.

**Check:** all four bench tests pass three times in a row.

## Stage 7: Mount the arm on the rover and test it

The middle of the deck is a hinged door, so the arm sits on a removable bridge above it.

### Mount

- [ ] **7.1** Bolt one length of goRAIL front to back on each side of the deck door.
- [ ] **7.2** Set the arm’s grid plate across the rails on spacers, clear of the door hinges and handle.
- [ ] **7.3** Fasten the plate with four screws you can reach easily. Mark their heads with paint.
- [ ] **7.4** Practise removing the arm: battery out, unplug the servo cables, remove four screws, lift. Then confirm the door opens fully.
- [ ] **7.5** Mount the computer at the back of the deck, no taller than 75 mm, clear of the folded elbow.
- [ ] **7.6** Put the emergency stop where you can reach it without leaning over the arm.
- [ ] **7.7** Fit a padded rest under the folded elbow, so the arm lands softly if power is lost.
- [ ] **7.8** Tie the recovery line to the chassis, never to the arm.

### Test while parked

- [ ] **7.9** Measure the folded height from the ground.
- [ ] **7.10** Turn the folded arm slowly through its full range. It must clear the side tabs and computer.
- [ ] **7.11** Keep the arm above 225 mm whenever it swings sideways. Add this rule to the software.
- [ ] **7.12** Hold the arm straight out to each side and check that no track lifts.
- [ ] **7.13** Move from folded to forward and back 20 times. Measure where the camera ends up each time.

### Test while driving

- [ ] **7.14** Check that step 6.8 is ticked. Drive slowly on a flat floor with the arm folded, then with it forward at 0.3 m/s or less.
- [ ] **7.15** Drive up, down and across a 20° ramp with the arm folded. Have a helper ready to steady the rover.
- [ ] **7.16** Build a mock crawl space at home: a board 610 mm above the floor, dim light, and pipes made of cardboard.
- [ ] **7.17** Inspect ten marked targets in it. Count how many you can see clearly.
- [ ] **7.18** Run the arm and rover together on one battery charge, and record how long it lasts.

| Final check | Pass if |
| --- | --- |
| Folded height | 406 mm or less |
| Repeat accuracy | Within 10 mm over 20 moves |
| Lost connection | Wheels stop and arm holds, three times out of three |
| Emergency stop | Servo power cuts every time |
| Stability | No track lifts on flat ground, and no tipping on a 20° ramp |
| Servo temperature | Below 60 °C after a full mock inspection |

Use the arm in a real crawl space only after every row passes, with an adult in charge of the site and of retrieval.

## Optional: Add the sixth joint

The engineering addendum describes a six-joint arm, and this guide builds five. Add forearm roll only after stage 7 passes.

- [ ] **8.1** Buy one more Compact ServoBlock. The 5-turn 25-2 servo in the Servo Starter Pack can drive it.
- [ ] **8.2** Check that servo’s travel per µs on its product page, since it differs from the wrist servos. Then set its limits to ±150°.
- [ ] **8.3** Centre it, then mount it on the forearm close to the elbow, turning around the forearm’s length.
- [ ] **8.4** Repeat the stage 4 load test with 640 g instead of 570 g.
- [ ] **8.5** Make the software move no more than three joints at once. Six stalled servos could draw 17.7 A, more than the 15 A supply.
- [ ] **8.6** Repeat the stage 6 and stage 7 checks.

## Troubleshooting

| Problem | Likely cause | What to do |
| --- | --- | --- |
| Joint spins without stopping | Gearbox is in continuous mode | Switch it to feedback mode with the right programmer |
| Joint moves the wrong way | Direction is reversed | Use 3000 minus each pulse value, including limits |
| Arm jumps at power-on | It was not in the folded pose | Turn off servo power, fold it by hand, start again |
| Arm drops after an error | Maestro is not set to Ignore | Repeat step 3.4 |
| Shoulder twitches or resets | Supply voltage dips under load | Measure at the servo board; use thicker, shorter wires |
| Servo buzzes while still | Heavy load, or a joint that binds | Move the joint by hand with power off; check alignment |
| Servo passes 60 °C | Too much weight or friction | Rest it, then lighten the camera or shorten the forearm |
| Camera wobbles | Loose screws or no idler bearing | Tighten; support both sides of the joint |
| Fuse blows | Short circuit or a stalled joint | Find the cause first. Never fit a bigger fuse |

## Build log

Record who did each piece of work, including help from adults and AI tools. The research plan promises that record.

| Date | Stage | What was done | Result or measurement | Who |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |
|  |  |  |  |  |

## Sources

Product figures were read on 30 December 2026. Loads, pulse values and the height stack are calculated from them, and nothing here has been tested on real hardware yet.

- [Shark-3 gearbox](https://www.gobilda.com/shark-3-servo-gearbox-0-42-sec-60-24-rpm-1416-oz-in-torque-840-rotation/)
- [Stingray-3 gearbox](https://www.gobilda.com/stingray-3-servo-gearbox-0-50-sec-60-20rpm-1050-oz-in-torque-600-rotation/)
- [25-2 servo](https://www.gobilda.com/2000-series-dual-mode-servo-25-2) and [Servo Starter Pack](https://www.gobilda.com/gobilda-servo-starter-pack)
- [Overlander-T](https://www.gobilda.com/overlander-t-all-terrain-robot-platform-25lb-payload-2-3mph/)
- [Mini Maestro 12](https://www.pololu.com/product/1352) and its [user guide](https://www.pololu.com/docs/0J40/all)
