import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class CommandListener(Node):
    def __init__(self):
        super().__init__('command_listener')
        self.subscription = self.create_subscription(
            String, 'voice_command', self.on_command, 10
        )
        self.get_logger().info('Waiting for a command on /voice_command')

    def on_command(self, message):
        self.get_logger().info(f'Received: {message.data}')


def main():
    rclpy.init()
    node = CommandListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
