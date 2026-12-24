# Turtle Artist — ROS 2 Humble

A ROS 2 Python project using turtlesim, custom actions and services, TF2, dynamic parameters, and rosbag.

## Features
- Draw square and triangle using a custom ROS 2 action server.
- Receive drawing progress feedback.
- Retrieve distance travelled and completed shapes using a custom service.
- Dynamically change drawing speed and pen colour.
- Broadcast TF2 transforms for Turtle1 and Turtle2.
- Turtle2 autonomously follows Turtle1.
- Launch all project nodes using one launch file.
- Record and replay ROS topics using rosbag.

## Project Structure
- `turtle_artist/` — Python ROS 2 package.
- `turtle_artist_interfaces/` — custom action and service definitions.
- `config/params.yaml` — parameter configuration.
- `launch/artist.launch.py` — project launch file.

## Build
```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
