import rclpy
from rclpy.node import Node
from turtlesim.srv import Spawn


class SpawnNode(Node):
    def __init__(self):
        super().__init__('spawn_turtle')
        self.client = self.create_client(Spawn, '/spawn')
        self.timer = self.create_timer(1.0, self.spawn)

    def spawn(self):
        if not self.client.service_is_ready():
            return

        req = Spawn.Request()
        req.x = 2.0
        req.y = 2.0
        req.theta = 0.0
        req.name = 'turtle2'

        self.client.call_async(req)
        self.timer.cancel()


def main(args=None):
    rclpy.init(args=args)
    node = SpawnNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
