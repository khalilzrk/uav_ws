#!/bin/bash

# PX4 SITL Setup Script for UAV Bridge
# This script sets up PX4 SITL to work with your custom UAV in Gazebo

echo "Setting up PX4 SITL environment..."

# Check if PX4-Autopilot is installed
PX4_DIR="$HOME/PX4-Autopilot"
if [ ! -d "$PX4_DIR" ]; then
    echo "PX4-Autopilot not found. Installing..."
    cd $HOME
    git clone https://github.com/PX4/PX4-Autopilot.git --recursive
    cd PX4-Autopilot
    bash ./Tools/setup/ubuntu.sh
    make px4_sitl_default gazebo-classic
fi

echo "Starting PX4 SITL..."
cd $PX4_DIR

# Set environment variables
export PX4_SIM_MODEL=iris
export PX4_SIM_WORLD=empty

# Start PX4 SITL without Gazebo (headless)
make px4_sitl_default none_iris &

# Wait for PX4 to start
sleep 5

echo "PX4 SITL started. Use QGroundControl or MAVROS to control the UAV."
echo "Your bridge will convert PX4 commands to UAV motor commands."