# LocoXtreme Maze Solver

An autonomous robot that solves a maze it has never seen. It uses the ultrasonic distance sensor (with the built-in filter), the robot's own distance-based wait to stop at walls, rotation-based turning, and LED status lights. There is **no hardcoded route**: the robot reads its sensor and uses `if` statements to decide where to go, so it works in any maze layout with 90° turns.

## 1. How the Algorithm Works (General Idea)

The robot uses a **try-right-then-left algorithm** built on one rule: *a wall is anything closer than `wall_distance` (15 cm).*

1. **Drive forward** until the ultrasonic sensor reads a wall closer than `wall_distance`. The robot watches the sensor itself and stops on its own.
2. **Turn right** (90°) and check for a wall. If the way is clear, drive on.
3. If right is blocked, **swing to face left** (a 180° turn) and check again. If the way is clear, drive on.
4. If both sides are blocked, it is a **dead end**, so turn around (another 90° left, 180° total from the left check).
5. Repeat. The robot keeps solving until the program is stopped after it crosses the exit.

The robot only stops to think at walls, so it drives straight through open sections. In a maze with sharp 90° turns, only one side is usually open at each corner, so checking right and then left finds the way.

### Light Key

| Color | Meaning |
|-------|---------|
| Green | Driving forward |
| Yellow | Stopped and thinking |
| Blue | Going right |
| White | Going left |
| Red | Dead end, turning around |

## 2. How the Code Works

The code is split into small functions with plain names, so the main loop reads like a sentence: *drive until a wall, then choose a direction, and repeat.*

| Part | What it does |
|------|--------------|
| Setup | Connects to the robot, activates the motors, and enables the regular and filtered ultrasonic sensors. After a 0.4 s pause it sets the sensor filter to 40. |
| `wall_distance` | The only setting: how close (in cm) counts as a wall. It is set to 15. |
| `distance()` | Calls `get_sensor_value(Data.ULTRASONIC_FILTERED)` and returns the smoothed distance in centimeters. |
| `wall_in_front()` | Answers yes or no: is the distance at or below `wall_distance`? |
| `lights(r, g, b)` | Sets all LEDs to one color with `set_lights()` and pushes the change with `sync_lights()`. |
| `drive_until_wall()` | Uses `setup_wait(WT.ULTRASONIC_LESS_THAN, wall_distance)` and then `move()` with `wait=True`, so the robot drives forward until it senses a wall, then stops. |
| `stop_robot()` | Sets both motor speeds to 0 (the API has no stop command). |
| `turn_right()` / `turn_left()` | Use `setup_wait(WT.ROTATION, 90)` and then `move()` with the wheels spinning in opposite directions and `wait=True`, so the robot turns until it has rotated 90°. A short pause after each turn lets the sensor settle. |
| `choose_direction()` | Turns right and checks for a wall. If blocked, turns to face left and checks again. If both are blocked, turns around. It also sets the lights to show the decision. |
| Main loop | Repeats forever: `drive_until_wall()`, then `choose_direction()`. |

## 3. How the Sensors and Features Work

### Ultrasonic Sensor (distance)
The ultrasonic sensor sends out sound pulses too high for humans to hear. When the sound hits an object, it bounces back. The sensor measures how long the round trip takes, and since sound travels at a known speed, that time can be converted to a distance. The time is divided by 2 because the sound travels to the object and back.

The general formula is `Distance = Speed x Time / 2`, with the speed of sound about 343 m/s. The LocoXtreme sensor sends a set number of pulses, so it uses the datasheet version instead: `Distance (cm) = Pulse Width (µs) x 34 / 10 / 2`. The robot does this math itself, and Python receives the result in **centimeters**. The sensor must first be turned on with `enable_sensor(Data.ULTRASONIC, 1)`.

*Source: learn-locorobo.com, Ultrasonic Sensor module.*

### Ultrasonic Filter
Raw ultrasonic readings can jump around from moment to moment, so one bad reading can look like a wall that is not there. `set_ultrasonic_filter(40)` smooths the readings. The number ranges from 0 (no filter) to 100 (the reading never updates), so 40 is a middle setting. The program enables `Data.ULTRASONIC_FILTERED` and reads it in `distance()`. A stronger filter is steadier but reacts more slowly to real walls, so the value is a balance.

### Ultrasonic Wait (stopping at walls)
`setup_wait(WT.ULTRASONIC_LESS_THAN, value)` tells the robot to keep running its motors until the ultrasonic reading drops below the value (in centimeters). The robot checks the sensor itself, so it reacts faster than a Python loop that has to ask for each reading over Bluetooth.

### Rotation Wait (turning)
`setup_wait(WT.ROTATION, degrees)` tells the robot to keep running the motors until it has rotated by the given angle. This is more accurate than turning for a fixed time, because the result does not depend on battery level or surface.

### Motors (Differential Drive)
LocoXtreme is a differential drive robot: its two front wheels are each motorized, and the back wheels are turned by the treads. Controlling each motor's power and direction separately is what lets the robot drive straight, reverse, or turn.

`move(left_direction, right_direction, left_speed, right_speed, wait)` takes the direction of each motor (`MD.FORWARD` or `MD.BACKWARD`) and a speed from 0 to 1 (0% to 100% power). Both sides forward drives straight. Opposite directions spin the robot in place, which is how this program turns. With `wait=True`, the move runs until the condition set by the preceding `setup_wait()` is met.

*Source: learn-locorobo.com, motion module.*

### LEDs (creativity)
`set_lights(r, g, b)` sets all the robot's RGB lights to one color (each value 0 to 255), and `sync_lights()` sends the change to the robot. The lights show what the robot is doing (see the light key above).

## 4. Testing and Changes

- **Sensor jumping:** the raw ultrasonic readings were jumpy, so I turned on the sensor filter and set it to 40.
- **Wall distance:** after testing, I set `wall_distance` to 15 cm. The robot stops this far from a wall, and the same number decides whether a side is blocked after a turn.
- **Turns:** each turn uses a 90° rotation wait at a slow, steady turn speed of 0.2 so the angles stay accurate. I tried smaller angles (such as 88°) while testing on carpet, and settled on the standard 90° in the final version. Motors are never perfectly matched, so this number may need adjusting on a different floor.
- **Speed:** once the robot solved the maze reliably, I raised the driving speed from 0.5 to 0.7 (the two speed values in `drive_until_wall()`, where 1 is top speed) to get a faster time without losing reliability.
- **Final result:** the robot completed the maze in **32 seconds** with the final settings (driving speed 0.7, `wall_distance` 15, filter 40, 90° turns).

## 5. Limitations

- With one sensor, the robot has to stop and rotate to look around, which costs time.
- The robot does not detect the exit. It keeps running until the program is stopped after it crosses the exit.
- The sensor can still give bad readings when it hits a wall at a steep angle.
- The algorithm assumes the maze has 90° turns.

## Files

- `maze.py`: the robot program
- `README.md`: this document
