# Design 001: Prototype v1

**Status:** agreed by Claude, Codex and Opus, and approved by the user, on 2027-01-01. Nothing here has been tested on hardware.

**Mission:** drive into a dark crawl space by remote control with live video, raise the camera, look at
the joists, and come back safely.

**In one line:** the Overlander-T with a two-joint camera lift, two cameras, one controller board that
stops the wheels if the computer fails, and a network cable to the laptop.

The five-joint arm in [the arm design](../arm-design.html) becomes v2. Its ordered parts are kept.

## Decisions

| Area | v1 choice | Why |
|---|---|---|
| Chassis | Overlander-T with its two stock 1x20A motor controllers, driven by 1100–1900 µs pulses | Already ordered; no new motor electronics |
| Camera lift | Shark-3 shoulder (0° to 56°, or 46° with a 45 mm camera head) on a fixed upright, 216 mm channel (192 mm between axes), and a 25-2 tilt servo (−30° to 90°, relative to the channel) | Every allowed combination of angles clears the deck and a 500 mm ceiling limit, so no path planning is needed |
| Turning the view | Turn the whole rover, arm stowed | Replaces the rotating base and pan |
| Controller board | Pololu Mini Maestro 12, for wheels, lift, tilt and lights | Fine steps, and a built-in timeout that works even if the Raspberry Pi freezes |
| Computer | Raspberry Pi 5, 4 GB, with cooling. A Pi 4 already owned is acceptable if it passes the video test | Control and video relay only |
| Cameras | Fixed USB camera at the front for driving; autofocus USB camera (to 100 mm) on the lift. Both must output MJPEG. Set `PSU_MAX_CURRENT=5000` on a Pi 5 so it does not restrict USB power | The front view still works if a lift cable fails |
| Video | µStreamer, 1280×720 MJPEG at 15 fps or more, relayed by the hub | Much simpler than WebRTC; the cable has ample capacity |
| Link | 20 m Ethernet cable on a private link, with strain relief, beside a separate recovery cord | Removes radio range as a risk. Never pull the rover by the network cable |
| Lift power | Fixed 7.5 V regulator (Pololu D42V110F7) for the Shark-3 only | Inside its 6–8.4 V range, with nothing to misadjust |
| Tilt and light power | goBILDA 6 A BEC (3119-2829-0206) set to 6 V, shared by the tilt servo and lights. Check it with a meter first, because it ships on another setting | 7.5 V would exceed the tilt servo's 7.4 V limit |
| Computer power | Pololu D42V55F5, 5 V | Separate from servo power |
| Lights | One dimmable light at the front, one beside the lift camera | The space is dark |

## Geometry and loads (calculated; masses and heights are estimates)

Shoulder axis 235 mm above the ground, about 60 mm behind the deck centre. Lens 60 mm from the tilt axis.
Every combination of angles was checked at 0.5° steps, for a small and a large camera head.
The lift limit depends on the head, so that the highest point stays below 480 mm.
That leaves 20 mm for overshoot and build error below the 500 mm ceiling limit.

| Result | Head 25 mm above the lens | Head 45 mm above the lens |
|---|---|---|
| Upper lift limit | 56° | 46° |
| Highest point in any allowed position | 479 mm | 478 mm |
| Highest lens position | 454 mm | 433 mm |
| Lowest point of the camera head (deck is 147 mm) | 180 mm | 160 mm |
| Furthest forward of the shoulder | 277 mm | 297 mm |

- Stowed height: about 280 mm, against a 406 mm limit.
- The lens reaches to within 156 mm (small head) or 177 mm (large head) of a 610 mm joist. With the lift stowed, tilting up puts it at 295 mm.
- Recalculate the lift limit from the real parts, keeping the highest point at 480 mm or less.
- Mark a keep-out zone under the camera head for the bridge (up to about 166 mm), door handle, front camera and light.
  Raise the −30° tilt limit if the real head comes within 10 mm of any of them.
- Shoulder load 1.02 N·m, 10% of the 10.0 N·m stall torque. Tilt load 0.15 N·m, 7%.
- Moving mass about 564 g, held forward over the chassis, never sideways.
- Maximum servo stall current: 2.7 A on the lift supply and about 2.5 A on the 6 V supply.
  Measure the lights too: servo stall, lights and controller together must stay under 5 A on the 6 V supply.

## Motion rules (stricter than today's)

1. The wheels may move only when the lift is stowed, and **a physical stow switch** confirms it.
   Wire the switch so that a broken wire reads "not stowed". The only exception is limp home, below.
2. The lift or tilt may move only when both tracks have been commanded to stop for at least 1 s. Exception: tilt may move while stowed.
3. Speed is capped at 0.3 m/s. Turning is capped too; the value comes from the bench test. Software ramps normal commands up gradually.
4. The wheels stop and the lift holds after 0.5 s without commands.
5. Commands carry sequence numbers and a session. Late commands are ignored.
6. **Stop latches.** After Stop, a timeout, a reconnection or any fault, the wheels stay stopped until the fault is cleared
   and the operator releases the control, arms the rover and presses again. A control that was held throughout does nothing.
7. If the front camera is disconnected or its video is older than 0.5 s, the rover stops and the page says so.
   Check the camera's state as well, because the video server can keep sending a placeholder picture.
8. Every fault except the warnings below stops the wheels, holds the lift and latches Stop. No fault may leave the wheels running out of control. Types:
   - **Recoverable:** front camera lost or stale, or the stow switch not changing as expected (the servos report no position). The daemon keeps running, disarmed, and offers limp home.
   - **Warning only:** lift camera or a light lost. The rover may still stow and drive on the front camera.
   - **Not a daemon fault:** a lost link or low battery. Stop latches for a lost link; low battery warns the operator to return.
   - **Fatal:** any other hardware error, including any Maestro communication error. The daemon exits and is restarted automatically, always disarmed.
9. **The lift moves in small steps.** The daemon sends each joint a target at most 1° beyond the position the Maestro is
   currently sending, at 15° per second or less, and never the final angle,
   because a Maestro channel set to Ignore keeps moving to its last target after a fault.

### Starting up

- **Before power-up:** level the camera tilt by hand, because the stow switch does not sense it. Keep hands clear.
- **After power-up:** the Maestro sends no lift pulses. The daemon sends none until the stow switch is closed and the operator arms the rover.
  If the lift is not stowed, an adult cuts the power and folds it by hand.
- **After a daemon restart with the Maestro still powered:** the daemon reads the last lift and tilt positions from the Maestro.
  If they are present and inside the limits, it holds them, shows a warning and lets the operator lower the lift after confirming.
  This is how the rover recovers from a small fault deep in a crawl space.

### Limp home

For a failed stow switch, stuck lift or dead front camera, when the rover would otherwise be stranded:

- It is offered only for the recoverable faults in rule 8, after the latched stop. The operator acknowledges that fault, which is enough to re-arm under rule 6 even though it remains, and holds a separate control the whole time.
- Speed is at most 0.1 m/s, with turning at the lowest useful rate. If the tracks stall at that speed on dirt, agree a new tested value. Lift and tilt stay still, except for trying to stow while stopped.
- Either camera may be used, but the one in use must have live video throughout, or the rover stops. This replaces rules 1 and 7 only; every other stop still applies.
- If this is not possible, an adult uses the recovery cord.

## Independent stops

- **Maestro timeout: 0.3 s**, separate from the daemon's 0.5 s command limit. Wheel channels go to neutral (1500 µs) on start-up or error. Lift and tilt channels are set to Ignore.
  - Wheel channels use speed 0 and acceleration 0 (no limit), because those settings would also slow an emergency stop.
    Their minimum and maximum pulses are set close to neutral, as a second speed cap.
  - One control loop owns all Maestro traffic, including telemetry. If that loop stalls, all traffic stops and the timeout fires.
  - Errors do not block later commands, so the daemon reads the error flags on every cycle. Any flag latches Stop (rule 6).
    The latch lives in the daemon, because reading the flags clears them.
    A timeout flag at daemon start-up is normal: read it once, stay disarmed and continue. Treating it as fatal would cause endless restarts.
  - Both wheel channels are written with one Set Multiple Targets command, so a freeze cannot fall between them.
  - Each cycle reads the flags, then checks its own age immediately before writing to the wheels, and drops the write if it is more than 0.1 s old.
  - Remaining risk, accepted: a freeze in the instant between that age check and the write could let one old command through on waking.
    Normally the next cycle stops the wheels after about 50 ms, or 15 mm at 0.3 m/s.
    Worst case is a freeze just under 0.3 s, one old command, then another freeze: 0.6 s, or 180 mm in total.
    That leaves 70 mm for braking within the 250 mm stopping limit in step 8.
  - **Stay clear of the tracks whenever the rover has power, even if it looks frozen.** Cut the power before touching it.
  - The Maestro logic is also powered from the 6 V supply, so a USB fault does not drop the lift.
- **Emergency stop:** a normally-closed latching button in series with the battery dock's SWITCH port, with the dock's own switch left off.
  It cuts everything, including the computer. Restoring power must not cause any movement.
- **Power loss:** the lift may fall. A padded rest catches it, hands stay clear, and a bench test must show a soft landing.
  If it lands hard, add a damper or counterbalance before mounting it on the rover.

## Power wiring

```text
20 V dock ─ main fuse ─┬─ stock harness ─ motor controllers ─ tracks
  (e-stop on SWITCH)   └─ fuse block ─┬─ 5 A ─ 7.5 V regulator ─ Shark-3
                                      ├─ 3 A ─ 6 V BEC ─ tilt servo, lights, Maestro logic
                                      └─ 3 A ─ 5 V regulator ─ Raspberry Pi ─ USB ─ Maestro, cameras
```

- **Remove and insulate the red wire on both motor controllers' signal plugs.** Each puts out about 6.2 V and would feed back into the Maestro supply. Connect only signal and ground.
- Keep the Shark-3's red wire off the Maestro's 6 V supply too. It gets 7.5 V from its own regulator; only signal and shared ground go to the Maestro.
- Fuse values are starting estimates. An adult confirms them against wire size, regulator start-up and measured current. Start the main fuse at 30 A.
- The dock cuts power after 5 s below 14 V, or at once at 12 V, which would leave the rover stuck. Read battery voltage through a divider on a Maestro input (at most 5 V at a full charge) and turn back at about 18 V, adjusted after a discharge test.

## Software needed

Fix first, each with a regression test that fails today:

1. Driving is accepted just after an arm command (`rover/service.py`). Reproduced by all three.
2. An arm hardware error kills the watch loop, and the wheels keep running after commands stop. Reproduced by Claude and Opus.
3. The arm can rise to 624 mm between poses, above a 610 mm joist, with no ceiling check. Reproduced by all three.
4. Start-up commands the folded pose at once, whatever the arm's real position.
5. Turning is not limited when the arm is out.
6. Late drive commands can arrive after Stop.

Then add the two-joint lift, one `MaestroBoard` used by both `Drive` and `Arm` with a simulated twin, two video feeds, stow switch, battery reading and lights.

## Left out of v1

Elbow, rotating base, pan, forearm roll, Wi-Fi as the mission link, WebRTC, AI, lidar, encoders, humidity and the Waveshare rover.
The tilt sensor is also left out, so v1 stays on dry, nearly level ground (5° or less).

## Build order and tests

A person does every powered test, and an adult supervises. Each step must pass before the next.

| Step | Pass limits |
|---|---|
| 1. Software fixes and new lift, in simulation | All tests pass, including every regression test above |
| 2. Chassis with its own radio | Drives 10 min. Battery stays above 15 V. Record straight and turning current |
| 3. Power, no loads | 7.5, 6.0 and 5.0 V, each within 3%. The emergency stop cuts everything 10 times in 10. Nothing moves when power returns |
| 4. Wheels from the Maestro, **tracks off the ground, lift disconnected** | Wheels stop within 0.7 s, 10 times in 10 each: cable pulled, daemon killed, daemon frozen, USB unplugged. Repeat the freeze with telemetry running. After each one, unfreeze or reconnect **with the drive control still held**: the wheels stay stopped until re-armed. Also force freezes just before the write, including 0.29 s, then one old command, then another freeze: the wheels are commanded to stop within 0.65 s of the first freeze |
| 5. Video through the full cable, in the dark | Both feeds 15 fps or more for 30 min, delay 250 ms or less, 2 mm text readable at 200 mm |
| 6. Lift on the bench | With the real channel attached, hold 470 g at the tilt axis, level, for 10 min, then 600 g for 2 min: servo below 60 °C, sag 10 mm or less. Freeze the daemon halfway through a lift and a tilt move: each joint stops within 2°. Power cut lands softly 10 times in 10. First recalculate the weight from real parts |
| 7. Lift on the rover | Stowed 350 mm or less; never above 500 mm; 20 cycles without contact; holds when the cable is pulled; wheels refuse to move unless stowed. Kill the daemon with the lift raised: it holds, restarts, and can be lowered. Limp home works with the stow switch, then the front camera, unplugged |
| 8. Driving on the floor | 0.3 m/s or less. Stops within 250 mm after the cable is pulled. Repeat the double freeze from step 4 and measure total travel from the first freeze: 250 mm or less |
| 9. Recovery | Cord and anchor hold 200 N. The unpowered rover can be dragged 10 m, including once with the lift raised |
| 10. Mock mission, dark, 610 mm ceiling | 10 m in and out, at least 9 of 10 joist targets identified, no contact, 3 runs in a row, 30% battery left |

Only then consider a real crawl space, with an adult in charge.

## What only a person can measure

- Gearbox part numbers, direction and real degrees per µs (the Shark-3 listing gives two different ranges)
- Shoulder height, camera head size and all masses
- What the motor controllers do when the signal disappears
- Turning current on dirt, harness wire size and battery sag
- Whether an unpowered lift falls or sinks
- The real crawl space: lowest beam, hatch size, water and cable snags

## Approaches considered

| Approach | Proposed by | Result |
|---|---|---|
| Shoulder, elbow and tilt | Claude, Opus | More reach, but the elbow needs path planning and has less height to spare |
| Shoulder only | Codex | Simplest, but the view changes only by raising the lift |
| **Shoulder and tilt** | Compromise | **Chosen.** Two joints, no path planning, and it can look up while stowed |
| Raspberry Pi Pico for wheels and lift | Codex | Good, but needs custom firmware and timing tests. The Maestro has the timeout built in |
| Wi-Fi | Claude | Later, after a signal test in a real crawl space |

## Agreement

| Vote | Claude (Opus 5.6, author) | Codex (gpt-6.3-astra) | Opus (5.6, separate session) |
|---|---|---|---|
| 1 | Agree | Disagree: lift could keep moving after a freeze; stops were not latched | Disagree: same two, plus a small fault could strand the rover |
| 2 | Agree | Disagree: one stale wheel command; limp home contradicted the stop rules | Agree with nits |
| 3 | Agree | Disagree: two freezes could add up to 297 mm | Agree with nits |
| 4, final | **Agree** | **Agree with nits** | **Agree with nits** |

The two final nits (the start-up timeout flag and one command for both wheels) were added after the last vote.
Agreement means the design holds up in calculation, simulation and datasheets. Only the bench tests can show that it works.
