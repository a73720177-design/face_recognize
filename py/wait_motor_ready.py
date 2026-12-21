"""Wait for exactly one real motor node before starting the camera app."""
import time

import rclpy
from std_msgs.msg import String


def main():
    rclpy.init(args=[])
    node = rclpy.create_node('safe_motor_startup_check')
    latest = None

    def receive(message):
        nonlocal latest
        latest = message.data

    node.create_subscription(String, '/safe/motor_status', receive, 10)
    deadline = time.monotonic() + 10
    try:
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
            if latest is None:
                continue
            publishers = node.count_publishers('/safe/motor_status')
            if publishers != 1:
                raise RuntimeError(f'Expected one motor node, found {publishers}')
            if not latest.startswith('hardware:') or ':fault:' in latest:
                raise RuntimeError(f'Motor node is not ready for hardware control: {latest}')
            print(f'실제 모터 연결: {latest}', flush=True)
            return
        raise RuntimeError('Timed out waiting for the real motor node')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
