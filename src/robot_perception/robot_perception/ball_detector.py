import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import cv2
from ultralytics import YOLO

class BallDetector(Node):
    def __init__(self):
        super().__init__('ball_detector')
        # This publishes [X, Y, Area] to the Brain
        self.publisher_ = self.create_publisher(Float32MultiArray, '/ball_position', 10)
        
        # --- 🚨 UPDATE YOUR IP ADDRESS HERE 🚨 ---
        # Copy the link from your IP Webcam app and make sure it ends with /video
        self.camera_url = 'http://PHONE_IP:8080/video' 
        
        self.get_logger().info(f'Loading YOLOv8 AI Model...')
        self.model = YOLO('yolov8n.pt') # Change this if you have a custom .pt file!
        
        self.get_logger().info(f'Connecting to phone camera at {self.camera_url} ...')
        self.cap = cv2.VideoCapture(self.camera_url)
        
        # Run the detection at 20 Frames Per Second
        self.timer = self.create_timer(0.05, self.timer_callback) 
        self.get_logger().info('ZERO-LATENCY AI NODE STARTED')

    def timer_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().warning('Failed to grab frame. Is the IP correct and the phone app running?')
            return

        # Run the YOLO AI on the video frame
        results = self.model(frame, verbose=False)
        
        best_area = 0.0
        best_x = -99.0
        best_y = -99.0

        for r in results:
            boxes = r.boxes
            for box in boxes:
                # Class 32 is "sports ball" in standard YOLO. 
                # (If you trained a custom model, this might be 0)
                if int(box.cls[0]) == 32 or int(box.cls[0]) == 0: 
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    area = (x2 - x1) * (y2 - y1)
                    
                    # Track the largest ball on the screen
                    if area > best_area:
                        best_area = area
                        # Calculate X position from 0.0 (Left) to 1.0 (Right)
                        best_x = ((x1 + x2) / 2.0) / frame.shape[1]
                        best_y = ((y1 + y2) / 2.0) / frame.shape[0]

                        # Draw the Green Box for the video feed
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(frame, f"Football {area:.0f}", (int(x1), int(y1)-10), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # Send the data to the IK Planning Node
        msg = Float32MultiArray()
        msg.data = [float(best_x), float(best_y), float(best_area)]
        self.publisher_.publish(msg)

        # Show the live video window
        cv2.imshow('Zero-Latency AI View', frame)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = BallDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cap.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
