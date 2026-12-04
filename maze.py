from LocoXtreme import Connection
from LocoXtreme import LocoXtreme
from LocoXtreme import MotorDirection as MD
from LocoXtreme import Data
from LocoXtreme import WaitType as WT
import time

connection = Connection()
connection.setup()
robots = connection.scan(4000)
robot = connection.get_robot(robots, "Chris")
locoxtreme = LocoXtreme(robot)
locoxtreme.connect()
locoxtreme.activate_motors()
locoxtreme.enable_sensor(Data.ULTRASONIC, 1)
locoxtreme.enable_sensor(Data.ULTRASONIC_FILTERED, 1)
time.sleep(0.4)
locoxtreme.set_ultrasonic_filter(40)


wall_distance = 15  # It was 15


def distance():
    return locoxtreme.get_sensor_value(Data.ULTRASONIC_FILTERED)


def wall_in_front():
    return distance() <= wall_distance


def lights(r, g, b):
    locoxtreme.set_lights(r, g, b)
    locoxtreme.sync_lights()


def drive_until_wall():  # The robot watches the sensor itself and stops at a wall
    locoxtreme.setup_wait(WT.ULTRASONIC_LESS_THAN, wall_distance)
    locoxtreme.move(
        MD.FORWARD, MD.FORWARD, 0.7, 0.7, True
    )  # It was 0.5, 1 is top speed
    stop_robot()


def stop_robot():
    locoxtreme.move(MD.FORWARD, MD.FORWARD, 0, 0)


def turn_right():  # Turn 90 degrees (adjust 90 if turns are off)
    locoxtreme.setup_wait(WT.ROTATION, 90)  # Try 85, then 80, 90 is normal
    locoxtreme.move(MD.FORWARD, MD.BACKWARD, 0.2, 0.2, True)  # It was 0.2
    time.sleep(0.2)


def turn_left():
    locoxtreme.setup_wait(WT.ROTATION, 90)  # Try 85, then 80, 90 is normal
    locoxtreme.move(MD.BACKWARD, MD.FORWARD, 0.2, 0.2, True)  # It was 0.2
    time.sleep(0.2)


def choose_direction():
    lights(255, 180, 0)  # Yellow = thinking

    turn_right()  # Try right first
    if not wall_in_front():
        lights(0, 0, 255)  # Blue = going right
        return

    turn_left()  # Right is blocked: try left
    turn_left()
    if not wall_in_front():
        lights(255, 255, 255)  # White = going left
        return

    lights(255, 0, 0)  # Red = dead end, turn around
    turn_left()


lights(0, 255, 0)  # Green = driving

# Runs until you stop the program after the robot crosses the exit
while True:
    drive_until_wall()
    choose_direction()
    lights(0, 255, 0)  # Green = driving
