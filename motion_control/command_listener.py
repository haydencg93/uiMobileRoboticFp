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
        command = message.data
        if command in ("FORWARD", "LEFT", "RIGHT", "STOP"):
                self.get_logger().info(f'Accepted: {command}')
        else:
                self.get_logger().warning(f"Ignored unknown command: {command!r}")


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
