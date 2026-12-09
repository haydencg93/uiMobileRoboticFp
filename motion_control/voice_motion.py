"""TurtleBot3 voice motion controller. Preview unless --live is supplied."""
import argparse
import math
import queue
import sys
import threading
import time

import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Imu, LaserScan
from std_msgs.msg import String


class Motion(Node):
    def __init__(self, live):
        super().__init__("voice_motion")
        self.pub = self.create_publisher(TwistStamped, "/cmd_vel" if live else "/test_cmd_vel", 10)
        self.create_subscription(String, "/voice_command", lambda m: self.command(m.data), 1)
        self.create_subscription(LaserScan, "/scan", self.scan, qos_profile_sensor_data)
        self.create_subscription(Odometry, "/odom", self.odom, qos_profile_sensor_data)
        self.create_subscription(Imu, "/imu", self.imu, qos_profile_sensor_data)
        self.seen = {}
        self.position = None
        self.heading = None
        self.active = None
        self.clear = False
        self.create_timer(0.05, self.tick)

    def velocity(self, linear=0.0, angular=0.0):
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x = linear
        msg.twist.angular.z = angular
        self.pub.publish(msg)

    def stop(self, reason):
        self.active = None
        self.velocity()
        self.get_logger().info(reason)

    def scan(self, msg):
        quadrants = set()
        nearest = math.inf
        for i, distance in enumerate(msg.ranges):
            if math.isfinite(distance) and msg.range_min <= distance <= msg.range_max:
                angle = (msg.angle_min + i * msg.angle_increment) % math.tau
                quadrants.add(int(angle / (math.pi / 2)))
                nearest = min(nearest, distance)
        self.clear = len(quadrants) == 4 and nearest > 0.30
        self.seen["scan"] = time.monotonic()
        if self.active and not self.clear:
            self.stop(f"LiDAR stop: nearest={nearest:.3f} m, observed quadrants={len(quadrants)}/4")

    def odom(self, msg):
        p = msg.pose.pose.position
        if math.isfinite(p.x) and math.isfinite(p.y):
            self.position = (p.x, p.y)
            self.seen["odom"] = time.monotonic()
        else:
            self.seen.pop("odom", None)

    def imu(self, msg):
        q = msg.orientation
        norm = math.hypot(q.x, q.y, q.z, q.w)
        if msg.orientation_covariance[0] == -1 or not math.isfinite(norm) or norm < 0.001:
            self.seen.pop("imu", None)
            self.heading = None
            return
        x, y, z, w = (v / norm for v in (q.x, q.y, q.z, q.w))
        yaw = math.atan2(2 * (w*z + x*y), 1 - 2 * (y*y + z*z))
        if self.active in ("LEFT", "RIGHT") and self.heading is not None:
            delta = yaw - self.heading
            self.turned += math.atan2(math.sin(delta), math.cos(delta))
        self.heading = yaw
        self.seen["imu"] = time.monotonic()

    def blocked(self, cmd, now):
        sensor = "odom" if cmd in ("FORWARD", "BACKWARD") else "imu"
        for name in ("scan", sensor):
            if now - self.seen.get(name, -math.inf) >= 1:
                return "Missing or stale " + name
        return "" if self.clear else "LiDAR clearance below threshold or incomplete coverage"

    def command(self, cmd):
        if cmd == "STOP":
            self.stop("STOP received")
            return
        if cmd not in ("FORWARD", "BACKWARD", "LEFT", "RIGHT") or self.active:
            self.get_logger().info(f"Ignored {cmd!r}; active={self.active}")
            return
        now = time.monotonic()
        reason = self.blocked(cmd, now)
        if reason:
            self.get_logger().warning(reason)
            return
        self.origin = self.position
        self.turned = 0.0
        self.deadline = now + 10
        self.active = cmd
        self.get_logger().info("Starting " + cmd)

    def tick(self):
        cmd = self.active
        if cmd is None:
            return
        now = time.monotonic()
        reason = self.blocked(cmd, now)
        if reason or now >= self.deadline:
            self.stop(reason or "Motion timeout")
        elif cmd in ("FORWARD", "BACKWARD"):
            if math.dist(self.origin, self.position) >= 0.30:
                self.stop("Distance target reached")
            else:
                self.velocity(0.05 if cmd == "FORWARD" else -0.05)
        else:
            sign = 1 if cmd == "LEFT" else -1
            if sign * self.turned >= math.pi / 2:
                self.stop("Turn target reached")
            else:
                self.velocity(angular=sign * 0.30)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--stdin", action="store_true")
    args, ros_args = parser.parse_known_args()
    rclpy.init(args=ros_args)
    node = Motion(args.live)
    incoming = queue.SimpleQueue()
    closed = threading.Event()

    def read_input():
        try:
            for line in sys.stdin:
                incoming.put((time.monotonic(), line.strip()))
        finally:
            closed.set()

    if args.stdin:
        threading.Thread(target=read_input, daemon=True).start()
    try:
        print("READY " + ("LIVE" if args.live else "PREVIEW"), flush=True)
        while rclpy.ok() and not closed.is_set():
            while not incoming.empty():
                stamp, cmd = incoming.get()
                if cmd == "STOP" or time.monotonic() - stamp < 0.5:
                    node.command(cmd)
            rclpy.spin_once(node, timeout_sec=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.stop("Controller exiting")
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
