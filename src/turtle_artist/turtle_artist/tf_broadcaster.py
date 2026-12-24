import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class Broadcaster(Node):

    def __init__(self):
        super().__init__('tf_broadcaster')
        self.tf = TransformBroadcaster(self)

        self.create_subscription(
            Pose, '/turtle1/pose',
            lambda msg: self.send(msg, 'turtle1'), 10)

        self.create_subscription(
            Pose, '/turtle2/pose',
            lambda msg: self.send(msg, 'turtle2'), 10)

    def send(self, pose, child):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'world'
        t.child_frame_id = child

        t.transform.translation.x = pose.x
        t.transform.translation.y = pose.y
        t.transform.translation.z = 0.0

        import math
        t.transform.rotation.z = math.sin(pose.theta / 2)
        t.transform.rotation.w = math.cos(pose.theta / 2)

        self.tf.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = Broadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()
