import math
import rclpy

from rclpy.node import Node
from turtlesim.msg import Pose
from std_msgs.msg import Float64, String
from turtle_artist_interfaces.srv import GetStats


class StatsNode(Node):

    def __init__(self):
        super().__init__('stats_node')

        self.distance = 0.0
        self.shapes = 0
        self.last_x = None
        self.last_y = None

        self.publisher = self.create_publisher(
            Float64, '/distance_travelled', 10)

        self.pose_sub = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)

        self.shape_sub = self.create_subscription(
            String, '/shape_completed',
            self.shape_callback, 10)

        self.service = self.create_service(
            GetStats, '/get_stats', self.get_stats)

        self.get_logger().info('Statistics node ready')

    def pose_callback(self, pose):
        if self.last_x is not None:
            dx = pose.x - self.last_x
            dy = pose.y - self.last_y
            self.distance += math.sqrt(dx*dx + dy*dy)

        self.last_x = pose.x
        self.last_y = pose.y

        msg = Float64()
        msg.data = self.distance
        self.publisher.publish(msg)

    def shape_callback(self, msg):
        self.shapes += 1
        self.get_logger().info(
            'Completed shapes: ' + str(self.shapes))

    def get_stats(self, request, response):
        response.total_distance = self.distance
        response.shapes_drawn = self.shapes
        return response


def main(args=None):
    rclpy.init(args=args)
    node = StatsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
