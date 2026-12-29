import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import csv
import os

class FloatArrayToCSV(Node):
    def __init__(self, topic_name, output_filename):
        super().__init__('float_array_to_csv_node')
        self.output_filename = output_filename

        self.data_dimension = -1
        self.subscription = self.create_subscription(
            Float32MultiArray,
            topic_name,
            self.array_callback,
            10)
        
        self.get_logger().info(f'Abonneren op {topic_name} en schrijven naar {output_filename}')
        if os.path.exists(self.output_filename):
            os.remove(self.output_filename)
    
    def array_callback(self, msg):
        float_data = msg.data
        if self.data_dimension == -1:
            self.data_dimension = len(float_data)
            self.write_header()

        
        now = self.get_clock().now()
        timestamp_sec = now.nanoseconds //10**9
        timestamp_nanosec = now.nanoseconds % 10**9

        row_to_write = [timestamp_sec, timestamp_nanosec] +list(float_data)

        with open(self.output_filename, mode= 'a', newline= '') as file:
            writer = csv.writer(file)
            writer.writerow(row_to_write)
    
    def write_header(self):
        if self.data_dimension > 0:
            header = ['ros_time_sec', 'ros_time_nanosec']
            for i in range (self.data_dimension):
                header.append(f'value_{i}')

            
        with open (self.output_filename, mode = 'w', newline = '') as file: 
            writer = csv.writer(file)
            writer.writerow(header)
        self.get_logger().info(f'CSV Header geschreven met {self.data_dimension} data colommen.')

def main(args = None):
    rclpy.init(args=args)
    force_topic = '/dsr01/chatter2'
    output_file = 'force_array_data_5.csv'

    node = FloatArrayToCSV(force_topic, output_file)
    try: 
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()



    
    
