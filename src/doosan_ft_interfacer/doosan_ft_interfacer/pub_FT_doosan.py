import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import WrenchStamped
from rclpy.logging import get_logger
import time

# Robot parameters
ROBOT_ID    = "dsr01"
ROBOT_MODEL = "h2017"

# Initialize DR_init first
import DR_init
DR_init.__dsr__id    = ROBOT_ID
DR_init.__dsr__model = ROBOT_MODEL

# 1 Init ROS2 node first
# rclpy.init()
# node = Node('simple_publisher2', namespace=ROBOT_ID)
# DR_init.__dsr__node = node  # important!

logger = get_logger('FT_reader_robot__logger')

# class SimplePublisher(Node):
#     def __init__(self):
#         super().__init__('simple_publisher3', namespace=ROBOT_ID)
#         self.publisher_1 = self.create_publisher(Float32MultiArray, 'chatter2', 10)
#         timer_period = 0.5  # seconds
#         self.timer = self.create_timer(timer_period, self.timer_callback)

#     def timer_callback(self):
#         # msg = Float32()
#         # fx = get_tool_force(DR_TOOL)[0]
#         # msg.data = f"Fx = {fx}"
#         msg = Float32MultiArray()
#         force = get_tool_force(DR_TOOL)
#         fx, fy, Mz = force[0], force[1],force[5]
#         msg.data = f"Fx = {fx}, Fy = {fy}, Mz = {Mz}"
#         self.publisher_1.publish(msg)   #sends the message on the chatter2 topic.
#         self.get_logger().info(f'Publishing: "{msg.data}"')

def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node('pub_FT_doosan', namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    try:
        # 2 Now import Doosan API
        from DSR_ROBOT2 import DR_TOOL, get_tool_force
    except ImportError as e:
        print(f"Error importing DSR_ROBOT2 : {e}")
        return

    pub_F_Doosan = node.create_publisher(WrenchStamped, 'force_doosan', 10)

    
    #rate = node.create_rate(50)

    ft_msg = WrenchStamped()
    ft_msg.header.frame_id = f"{ROBOT_ID}_link_6"
    while rclpy.ok():
        force = get_tool_force(DR_TOOL)
        ft_msg.header.stamp = node.get_clock().now().to_msg()
        ft_msg.wrench.force.x = force[0]
        ft_msg.wrench.force.y = force[1] 
        ft_msg.wrench.torque.z = force[5]
        pub_F_Doosan.publish(ft_msg)   #sends the message on the chatter2 topic.

        rclpy.spin_once(node, timeout_sec=0)
        #rate.sleep()

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
