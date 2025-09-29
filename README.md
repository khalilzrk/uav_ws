# UAV Swarm Project

A ROS 2 project for simulating and controlling multiple UAVs using PX4 SITL and Gazebo Harmonic.

## Project Structure

- **URDF/Xacro**: Custom X500-style quadrotor UAV model
- **Gazebo Integration**: Full physics simulation with motor models
- **PX4 Bridge**: Connect PX4 SITL to custom UAV via MAVROS
- **ROS 2 Launch**: Complete system launcher
- **Multi-UAV Ready**: Namespace support for swarm operations

## Features

### UAV Model (`uav.urdf.xacro`)
- ✅ Realistic X500-inspired quadrotor design
- ✅ 4 motor plugins with proper physics
- ✅ IMU, GPS, barometer, magnetometer sensors
- ✅ Camera with configurable FOV
- ✅ Namespace support for multiple UAVs
- ✅ Proper inertia and mass distribution

### PX4 Integration
- ✅ PX4 SITL bridge (`px4_sitl_bridge.py`)
- ✅ MAVROS integration for flight commands
- ✅ Velocity to motor mixing algorithm
- ✅ Armed/disarmed state handling

### Simulation
- ✅ Gazebo Harmonic physics simulation
- ✅ Motor thrust and torque models
- ✅ Sensor noise and realistic dynamics
- ✅ Ground plane and world environment

## Quick Start

### 1. Build the Project
```bash
cd ~/my_workspace/UAV_swarm
colcon build --symlink-install
source install/setup.bash
```

### 2. Launch Simulation
```bash
ros2 launch uav_swarm uav.launch.py
```

### 3. Start PX4 Bridge
```bash
ros2 run uav_swarm px4_sitl_bridge.py
```

### 4. Control UAV
Use PX4 commands via MAVROS or publish directly:
```bash
# Direct motor control
ros2 topic pub /uav/command/motor_speed actuator_msgs/msg/Actuators "{velocity: [600.0, 600.0, 600.0, 600.0]}" -r 10
```

## System Architecture

```
PX4 SITL ← UDP → MAVROS ← ROS → px4_sitl_bridge → /uav/command/motor_speed → ROS-GZ Bridge → Gazebo UAV
```

## Message Types

- **Motor Commands**: `actuator_msgs/msg/Actuators`
- **Bridge Config**: Converts ROS ↔ `gz.msgs.Actuators`
- **Velocity Commands**: `geometry_msgs/msg/TwistStamped`

## Configuration Files

- `config/gz_bridge.yaml`: ROS-Gazebo topic bridge configuration
- `launch/uav.launch.py`: Main system launcher
- `urdf/uav.urdf.xacro`: UAV model definition
- `worlds/hazard.sdf`: Simulation world

## Multi-UAV Usage

Launch multiple UAVs with different namespaces:
```bash
ros2 launch uav_swarm uav.launch.py namespace:=uav1
ros2 launch uav_swarm uav.launch.py namespace:=uav2
```

## Dependencies

- ROS 2 Jazzy
- Gazebo Harmonic
- MAVROS
- PX4-Autopilot (for SITL)
- ros-gz packages

## Troubleshooting

### Motors Not Spinning
1. Check bridge configuration message types
2. Verify Gazebo plugins are loaded
3. Ensure topic names match between bridge and URDF

### PX4 Connection Issues
1. Check MAVROS connection to PX4 SITL
2. Verify UDP ports (14540, 14557)
3. Ensure PX4 SITL is running

### Build Errors
1. Install missing dependencies
2. Check CMakeLists.txt for correct paths
3. Verify package.xml dependencies

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and test
4. Submit a pull request

## License

This project is open source. See individual files for licensing information.