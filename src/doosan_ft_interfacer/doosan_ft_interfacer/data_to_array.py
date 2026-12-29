import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

class DataToArray (Node):
    
    def __init__(self):
        super().__init__('data_to_arrayer')
        self.sub_1= self.create_subscription(Float32MultiArray,'/dsr01/chatter2',self.cv_array,10)
        #self.sub_1= self.create_subscription(Float32MultiArray,'force_doosan',self.cv_array,10)
        #self.sub_1= self.create_subscription(Float32MultiArray,'chatter2',self.cv_array,10)
        self.pub_array= self.create_publisher(Float32MultiArray,'array_loadcells',10)

        self.offset = None


    

    def cv_array(self, msg1):
        # F = [
        #     msg1.data[0],
        #     msg1.data[1],
        #     msg1.data[2]
        # ]
        
        F1 = msg1.data[0]
        F2 = msg1.data[1]
        Mz = msg1.data[2]
        # Store first received values as offset
        if self.offset is None:
            self.offset = [F1, F2, Mz]
            self.get_logger().info(f"Offset stored: {self.offset}")

        # Subtract offset
        F = [
            F1 - self.offset[0],
            F2 - self.offset[1],
            Mz - self.offset[2]
        ]

        array = Float32MultiArray()
        array.data = F
        self.pub_array.publish(array)

        #self.get_logger().info(f'F1: {F[0]:.3f}, F2: {F[1]:.3f}')
        self.get_logger().info(f'Array: {F}')




def main(args=None):
    rclpy.init(args=args)
    node = DataToArray()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()