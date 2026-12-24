import math
import time

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from turtlesim.srv import SetPen
from rcl_interfaces.msg import SetParametersResult

from turtle_artist_interfaces.action import DrawShape


class ShapeServer(Node):
    def __init__(self):
        super().__init__('shape_server')

        self.declare_parameter('linear_speed', 2.0)
        self.declare_parameter('angular_speed', 1.5)
        self.declare_parameter('pen_r', 255)
        self.declare_parameter('pen_g', 0)
        self.declare_parameter('pen_b', 0)

        self.group = ReentrantCallbackGroup()

        self.cmd_pub = self.create_publisher(
            Twist, '/turtle1/cmd_vel', 10)

        self.completion_pub = self.create_publisher(
            String, '/shape_completed', 10)

        self.pen_client = self.create_client(
            SetPen, '/turtle1/set_pen')

        self.server = ActionServer(
            self,
            DrawShape,
            'draw_shape',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=self.group
        )

        self.add_on_set_parameters_callback(self.parameter_callback)
        self.get_logger().info('Shape server ready')

    def parameter_callback(self, params):
        values = {
            'pen_r': int(self.get_parameter('pen_r').value),
            'pen_g': int(self.get_parameter('pen_g').value),
            'pen_b': int(self.get_parameter('pen_b').value)
        }

        for p in params:
            if p.name in ('linear_speed', 'angular_speed'):
                if p.value <= 0:
                    return SetParametersResult(
                        successful=False,
                        reason='Speed must be greater than zero')

            if p.name in ('pen_r', 'pen_g', 'pen_b'):
                if not 0 <= p.value <= 255:
                    return SetParametersResult(
                        successful=False,
                        reason='RGB must be between 0 and 255')
                values[p.name] = int(p.value)

        if any(p.name in ('pen_r', 'pen_g', 'pen_b') for p in params):
            self.update_pen(values['pen_r'], values['pen_g'], values['pen_b'])

        return SetParametersResult(successful=True)

    def update_pen(self, r=None, g=None, b=None):
        if not self.pen_client.service_is_ready():
            return

        req = SetPen.Request()
        req.r = int(self.get_parameter('pen_r').value if r is None else r)
        req.g = int(self.get_parameter('pen_g').value if g is None else g)
        req.b = int(self.get_parameter('pen_b').value if b is None else b)
        req.width = 3
        req.off = 0
        self.pen_client.call_async(req)

    def goal_callback(self, goal):
        if goal.shape.lower() not in ('square', 'triangle'):
            self.get_logger().error('Invalid shape name')
            return GoalResponse.REJECT

        if goal.size <= 0:
            self.get_logger().warning('Invalid shape size')
            return GoalResponse.REJECT

        self.get_logger().info('Goal accepted')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().warning('Goal cancellation requested')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        request = goal_handle.request
        shape = request.shape.lower()
        sides = 4 if shape == 'square' else 3
        angle = 2.0 * math.pi / sides

        result = DrawShape.Result()
        self.update_pen()

        for side in range(sides):
            if goal_handle.is_cancel_requested:
                self.stop()
                goal_handle.canceled()
                result.success = False
                result.message = 'Drawing cancelled'
                result.shape_name = shape
                return result

            travelled = 0.0

            while travelled < request.size:
                if goal_handle.is_cancel_requested:
                    self.stop()
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'Drawing cancelled'
                    result.shape_name = shape
                    return result

                speed = float(self.get_parameter('linear_speed').value)

                msg = Twist()
                msg.linear.x = speed
                self.cmd_pub.publish(msg)

                step = min(0.05, (request.size - travelled) / speed)
                time.sleep(step)
                travelled += speed * step

                feedback = DrawShape.Feedback()
                feedback.side_number = side + 1
                feedback.percent_complete = (
                    (side + travelled / request.size) / sides * 100.0)
                goal_handle.publish_feedback(feedback)

            self.stop()

            turn_speed = float(self.get_parameter('angular_speed').value)
            turned = 0.0

            while turned < angle:
                if goal_handle.is_cancel_requested:
                    self.stop()
                    goal_handle.canceled()
                    result.success = False
                    result.message = 'Drawing cancelled'
                    result.shape_name = shape
                    return result

                msg = Twist()
                msg.angular.z = turn_speed
                self.cmd_pub.publish(msg)

                step = min(0.05, (angle - turned) / turn_speed)
                time.sleep(step)
                turned += turn_speed * step

            self.stop()

        result.success = True
        result.message = 'Shape completed'
        result.shape_name = shape

        goal_handle.succeed()
        self.get_logger().info(shape + ' completed')

        completed = String()
        completed.data = shape
        self.completion_pub.publish(completed)

        return result

    def stop(self):
        self.cmd_pub.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = ShapeServer()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop()
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
