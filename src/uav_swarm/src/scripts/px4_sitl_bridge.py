#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TwistStamped
from mavros_msgs.srv import CommandBool, SetMode, CommandTOL
from mavros_msgs.msg import State
from actuator_msgs.msg import Actuators
import threading

class PX4UAVBridge(Node):
    def __init__(self):
        super().__init__('px4_uav_bridge')
        
        # Publishers to your XACRO UAV
        self.motor_pub = self.create_publisher(Actuators, '/uav/command/motor_speed', 10)
        
        # Subscribers from MAVROS (PX4 commands)
        self.vel_sub = self.create_subscription(
            TwistStamped, 
            '/mavros/setpoint_velocity/cmd_vel', 
            self.velocity_callback, 10)
        
        # State subscriber to monitor PX4
        self.state_sub = self.create_subscription(State, '/mavros/state', self.state_callback, 10)
        
        # Service clients for PX4 commands
        self.arm_client = self.create_client(CommandBool, '/mavros/cmd/arming')
        self.mode_client = self.create_client(SetMode, '/mavros/set_mode')
        self.takeoff_client = self.create_client(CommandTOL, '/mavros/cmd/takeoff')
        
        # Control parameters
        self.hover_thrust = 600.0
        self.current_state = None
        
        self.get_logger().info('PX4-UAV Bridge Started')
        
        # Timer for motor output
        self.timer = self.create_timer(0.02, self.control_loop)  # 50Hz
        self.target_vel = TwistStamped()
    
    def state_callback(self, msg):
        self.current_state = msg
    
    def velocity_callback(self, msg):
        self.target_vel = msg
    
    def control_loop(self):
        """Convert PX4 velocity commands to motor speeds"""
        if self.current_state and self.current_state.armed:
            # Simple velocity to motor mixing
            linear_z = self.target_vel.twist.linear.z
            linear_x = self.target_vel.twist.linear.x
            linear_y = self.target_vel.twist.linear.y
            angular_z = self.target_vel.twist.angular.z
            
            # Calculate base thrust
            thrust = self.hover_thrust + (linear_z * 300)
            
            # Simple mixing for X-configuration
            roll_cmd = linear_y * 100   # Left/right
            pitch_cmd = linear_x * 100  # Forward/back  
            yaw_cmd = angular_z * 50    # Rotation
            
            # Motor mixing (X-config: FR, FL, BR, BL)
            motor_0 = thrust + roll_cmd - pitch_cmd - yaw_cmd  # FR
            motor_1 = thrust - roll_cmd - pitch_cmd + yaw_cmd  # FL
            motor_2 = thrust + roll_cmd + pitch_cmd + yaw_cmd  # BR
            motor_3 = thrust - roll_cmd + pitch_cmd - yaw_cmd  # BL
            
            # Limit motor values
            motors = [max(0, min(1000, m)) for m in [motor_0, motor_1, motor_2, motor_3]]
            
            # Publish to your XACRO UAV
            motor_msg = Actuators()
            motor_msg.velocity = motors
            self.motor_pub.publish(motor_msg)

def main():
    rclpy.init()
    bridge = PX4UAVBridge()
    rclpy.spin(bridge)
    bridge.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()