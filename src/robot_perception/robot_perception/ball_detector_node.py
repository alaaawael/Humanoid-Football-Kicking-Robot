import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import cv2
from ultralytics import YOLO

class BallDetectorNode(Node):
    def __init__(self):
        super().__init__('ball_detector')
        self.publisher = self.create_publisher(Float32MultiArray, '/ball_position', 10)
        
        self.get_logger().info('Loading YOLOv8 AI Model...')
        self.model = YOLO('yolov8n.pt') 
        
        # Make sure this IP matches your phone right now!
        self.video_url = "http://PHONE_IP:8080/video"
        
        # --- LATENCY HACK 1: Kill the Buffer ---
        self.cap = cv2.VideoCapture(self.video_url)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1) 
        
        # Run at 20 FPS
        self.timer = self.create_timer(0.05, self.detect_ball) 
        self.get_logger().info('ZERO-LATENCY AI NODE STARTED')

    def detect_ball(self):
        # --- LATENCY HACK 2: Frame Skipping ---
        # Rapidly grab and discard 4 old frames from the network queue
        for _ in range(4):
            self.cap.grab()
            
        # Decode only the 5th frame (the absolute present moment)
        ret, frame = self.cap.retrieve()
        
        if not ret:
            return

        frame = cv2.resize(frame, (640, 480))

        # --- AI SPEED BOOST ---
        # imgsz=320 cuts the processing load by 75% for massive speed gains
        results = self.model(frame, classes=[32], verbose=False, imgsz=320)

        msg = Float32MultiArray()
        ball_found = False

        if len(results[0].boxes) > 0:
            box = results[0].boxes[0]
            confidence = float(box.conf[0])
            
            # --- LOW CONFIDENCE THRESHOLD ---
            # Set to 0.15 to easily detect your pale green, ridged ball
            if confidence > 0.15: 
                ball_found = True
                
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cx = (x1 + x2) // 2
                cy = (y1 + y2) // 2
                area = (x2 - x1) * (y2 - y1)
                
                # Normalize coordinates for the robot's brain (-1.0 to 1.0)
                norm_x = (cx - 320) / 320.0
                norm_y = (cy - 240) / 240.0
                msg.data = [float(norm_x), float(norm_y), float(area)]
                
                # Draw the visual tracking box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"Football {confidence:.2f}", (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        if not ball_found:
            # Signal to the brain that the ball is lost
            msg.data = [-99.0, -99.0, 0.0]

        self.publisher.publish(msg)
        cv2.imshow("Zero-Latency AI View", frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = BallDetectorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

