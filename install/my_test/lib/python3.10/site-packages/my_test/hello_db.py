#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import SetParametersResult

from db_manager import CalibrationDB


class HelloDBNode(Node):

    def __init__(self):

        super().__init__('hello_db')

        # load DB using YAML config
        self.my_db = CalibrationDB(
            config_file="/home/neh/my_test_config.yaml"
        )

        # declare ROS parameters
        self.declare_parameter('greeting', 'Hello')
        self.declare_parameter('period', 1.0)

        # register parameters in DB
        greeting_value = self.my_db.declare_parameter_in_db(
            'greeting', 'Hello'
        )

        self.set_parameters([
            rclpy.parameter.Parameter(
                'greeting',
                rclpy.Parameter.Type.STRING,
                greeting_value
            )
        ])

        self.timer = self.create_timer(
            1.0,
            self.timer_callback
        )

        self.add_on_set_parameters_callback(
            self._on_parameters_set
        )


    def timer_callback(self):

        greeting = self.get_parameter('greeting').value

        self.get_logger().info(
            f"{greeting} from {self.get_name()}"
        )


    def _on_parameters_set(self, params):

        for p in params:

            if p.name == 'greeting':

                self.get_logger().info(
                    f"greeting updated -> {p.value}"
                )

                self.my_db.update_param(
                    p.name,
                    p.value
                )

        return SetParametersResult(successful=True)


def main(args=None):

    rclpy.init(args=args)

    node = HelloDBNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:

        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()