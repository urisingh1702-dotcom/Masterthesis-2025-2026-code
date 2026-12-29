import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

# not ready


class SubscriberVCmd(Node):
    def __init__(self):
        super().__init__('subscriber_v_cmd')

        self.v_sub = self.create_subscription(
            Float32,
            'v_cmd',
            self.v_cmd_callback,
            10
        )

        self.omega_sub = self.create_subscription(
            Float32,
            'omega_cmd',
            self.omega_cmd_callback,
            10
        )

    def v_cmd_callback(self, msg):
        self.get_logger().info(f'v_cmd = {msg.data:.3f}')

    def omega_cmd_callback(self, msg):
        self.get_logger().info(f'omega_cmd = {msg.data:.3f}')


def main(args=None):
    rclpy.init(args=args)

    node = SubscriberVCmd()   

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
