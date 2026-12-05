# Autonomous Humanoid Football-Kicking Robot

Final term project for the *AI for Robotics* course (academic year 2025-2026), built individually by Alaa Wael.

A low-cost bipedal robot that finds a football through a phone camera, decides whether to walk or kick, and drives four servos through an ESP32. The perception and decision logic run as ROS 2 nodes on an Ubuntu VM.

![Tinkercad simulation](simulation/tinkercad_simulation.gif)

*Tinkercad simulation of the robot: an Arduino Uno drives four servos and takes `walk`, `ball` and `stop` commands over the serial monitor. Full video: [`simulation/tinkercad_simulation.mkv`](simulation/tinkercad_simulation.mkv).*

![System flowchart](docs/flowchart.jpeg)

> The flowchart is the original design diagram. The vision node in the final code uses YOLOv8 instead of the HSV colour threshold drawn in the diagram, and the planning node uses ball area to choose between walking and kicking.

## How it works

1. **Camera.** The Android IP Webcam app streams MJPEG video over Wi-Fi from a phone.
2. **Perception** (`src/robot_perception`). `ball_detector` reads the stream with OpenCV, runs YOLOv8n (class "sports ball") on each frame, and publishes `/ball_position` as `[x, y, area]`. It uses frame skipping and a small buffer to keep latency low.
3. **Planning** (`src/robot_planning/planning_node`). Ball area is used as a distance estimate. Small area means walk, a very large area means the ball is in range, so stop and send `kick`. A 3 second cooldown follows each kick.
4. **Control** (`src/robot_planning/control_node`). Sends the command (`walk`, `stop`, `kick`) as text over USB serial (`/dev/ttyUSB0`, 115200 baud) to the ESP32.
5. **Hardware.** The ESP32 solves inverse kinematics and drives a PCA9685 servo board with 4 MG995 servos (hip and knee on each leg). The ESP32 firmware is not included in this repository.

## MATLAB (`matlab/`)

- `fk_simulation.m`: animated forward kinematics of a 2-link leg (thigh and shin).
- `kicking_motion.m`: animated inverse kinematics (law of cosines) moving the foot toward a ball target.
- `servo_dynamics_simulation.slx`: Simulink model of servo dynamics.

## Simulation (`simulation/`)

The Tinkercad Circuits simulation uses an Arduino Uno and four servos (two per leg) to test the walk and kick sequencing before using the real ESP32 hardware. Commands typed in the serial monitor: `walk` (search for the ball), `ball` (trigger the one-legged kick), `stop` (stand still).

## Running the ROS 2 part

Requirements: Ubuntu with ROS 2, `opencv-python`, `ultralytics`, `pyserial`.

```bash
# put the stream URL from the IP Webcam app in ball_detector_node.py (replace PHONE_IP)
colcon build
source install/setup.bash
ros2 run robot_perception ball_detector
ros2 run robot_planning planning_node
ros2 run robot_planning control_node   # needs the ESP32 on /dev/ttyUSB0
```

## Stack

ROS 2 (Python), OpenCV, YOLOv8 (Ultralytics), ESP32, PCA9685, MG995 servos, MATLAB/Simulink.
