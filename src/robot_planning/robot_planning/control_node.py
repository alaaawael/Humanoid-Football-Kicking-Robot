import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial
import time

class ControlNode(Node):
    def __init__(self):
        super().__init__('control_node')
        try:
            self.ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
            self.get_logger().info('SUCCESS: Connected to ESP32')
            time.sleep(2)
        except Exception as e:
            self.get_logger().error('FATAL: Could not open USB.')
            
        self.subscription = self.create_subscription(String, '/cmd_robot', self.command_callback, 10)

    def command_callback(self, msg):
        # We removed the kick filter and cooldown. 
        # This node is now just a fast pipe to the hardware.
        command_string = f"{msg.data}\n" 
        self.ser.write(command_string.encode('utf-8'))
        self.get_logger().info(f'Sent to Hardware: {msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = ControlNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
