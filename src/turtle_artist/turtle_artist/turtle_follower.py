import math
import rclpy

from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist


class Follower(Node):
    def __init__(self):
        super().__init__('turtle_follower')

        self.target = None
        self.current = None

        self.create_subscription(
            Pose, '/turtle1/pose', self.target_callback, 10)
        self.create_subscription(
            Pose, '/turtle2/pose', self.current_callback, 10)

        self.publisher = self.create_publisher(
            Twist, '/turtle2/cmd_vel', 10)

        self.timer = self.create_timer(0.05, self.follow)

    def target_callback(self, msg):
        self.target = msg

    def current_callback(self, msg):
        self.current = msg

    def follow(self):
        if self.target is None or self.current is None:
            return

        dx = self.target.x - self.current.x
        dy = self.target.y - self.current.y
        distance = math.sqrt(dx * dx + dy * dy)

        desired = math.atan2(dy, dx)
        error = math.atan2(
            math.sin(desired - self.current.theta),
            math.cos(desired - self.current.theta))

        cmd = Twist()
        cmd.angular.z = max(-1.5, min(1.5, 3.0 * error))

        if distance > 1.5 and abs(error) < 0.6:
            cmd.linear.x = min(1.5, 0.6 * distance)

        self.publisher.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = Follower()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
