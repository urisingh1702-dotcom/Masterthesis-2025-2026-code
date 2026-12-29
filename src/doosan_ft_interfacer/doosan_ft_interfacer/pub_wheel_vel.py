import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray
import numpy as np


class Wheelvelocity(Node):

    def __init__(self):
        super().__init__('pub_wheel_velocity')

        self.subscription = self.create_subscription(
            Twist,
            "cmd_vel",
            self.calculate_vel,
            10
        )

        self.cmd_pub = self.create_publisher(
            Float32MultiArray,
            'wheel_vel',
            10
        )

        # Wheel positions
        x1, y1 = 0.485, 0.514
        x2, y2 = -0.485, 0.514
        x3, y3 = -0.485, -0.514
        x4, y4 = 0.485, -0.514

        # x1, y1 = 0.485, 0.514
        # x2, y2 = 0.485, 0.514
        # x3, y3 = 0.485, 0.514
        # x4, y4 = 0.485, 0.514

        # 8x3 matrix from your whiteboard
        self.A = np.array([
            [1, 0, -y1],
            [0, 1,  x1],

            [1, 0, -y2],
            [0, 1,  x2],

            [1, 0, -y3],
            [0, 1,  x3],

            [1, 0, -y4],
            [0, 1,  x4]
        ])


    def calculate_vel(self, msg):

        # robot velocity vector
        V = np.array([
            msg.linear.x,
            msg.linear.y,
            msg.angular.z
        ])

        # matrix multiplication
        wheel_vel = self.A @ V

        msg_out = Float32MultiArray()
        msg_out.data = wheel_vel.tolist()

        self.cmd_pub.publish(msg_out)

        self.get_logger().info(f"Wheel velocities: {wheel_vel}")


def main(args=None):

    rclpy.init(args=args)

    node = Wheelvelocity()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()