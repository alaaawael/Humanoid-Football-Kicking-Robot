import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float32MultiArray
import time

class BipedPlanning(Node):
    def __init__(self):
        super().__init__('planning_node')
        self.sub = self.create_subscription(Float32MultiArray, '/ball_position', self.cb, 10)
        self.pub = self.create_publisher(String, '/cmd_robot', 10)
        self.state = "stop"
        self.last_kick_time = 0.0
        
        # THIS IS HOW WE KNOW IT WORKED!
        self.get_logger().info('Simple Text Brain Ready! Waiting for camera...')

    def send_cmd(self, cmd):
        if self.state != cmd:
            self.state = cmd
            msg = String()
            msg.data = cmd
            self.pub.publish(msg)
            self.get_logger().info(f'Sending Command: {cmd.upper()}')

    def cb(self, msg):
        if len(msg.data) < 3: return
        area = msg.data[2]
        now = time.time()
        
        if (now - self.last_kick_time) < 3.0:
            self.send_cmd("stop")
            return

        if area <= 5000:
            self.send_cmd("stop")
        elif area > 75000:
            self.send_cmd("stop") 
            time.sleep(0.5)
            self.send_cmd("kick") # Sending ONLY the word "kick"
            self.last_kick_time = now
        else:
            self.send_cmd("walk")

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(BipedPlanning())
    rclpy.shutdown()

if __name__ == '__main__':
    main()
