"""Interactive commissioning menu for an already running motor node."""
import argparse
import time

import rclpy
from std_msgs.msg import Bool, String


class ManualMotorControl:
    def __init__(self, mode):
        self.mode = mode
        self.node = rclpy.create_node('safe_manual_motor_control')
        self.state = None
        self.last_status_at = 0.0
        self.slot_publishers = [self.node.create_publisher(
            Bool, f'/safe/slot_{number}/unlock_request', 1) for number in (1, 2, 3)]
        self.close_publisher = self.node.create_publisher(Bool, '/safe/close_request', 1)
        self.node.create_subscription(String, '/safe/motor_status', self.on_status, 10)

    def on_status(self, message):
        if message.data != self.state:
            print(f'모터: {message.data}', flush=True)
        self.state = message.data
        self.last_status_at = time.monotonic()

    def phase(self):
        if time.monotonic() - self.last_status_at > 1.0:
            raise RuntimeError('모터 상태 신호가 끊겼습니다')
        mode, _, rest = (self.state or '').partition(':')
        if mode != self.mode:
            raise RuntimeError(f'요청 모드 {self.mode}와 실제 모터 모드 {mode}가 다릅니다')
        return rest.partition(':')[0]

    def tick(self, selected=None, close=False):
        for number, publisher in enumerate(self.slot_publishers, 1):
            publisher.publish(Bool(data=selected == number))
        self.close_publisher.publish(Bool(data=close))
        rclpy.spin_once(self.node, timeout_sec=0.1)

    def wait_ready(self):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            self.tick()
            if self.state and self.phase() in ('idle', 'door_unconfirmed', 'open', 'close_failed'):
                if self.node.count_publishers('/safe/motor_status') != 1:
                    raise RuntimeError('모터 노드가 둘 이상 실행 중입니다')
                return
        raise RuntimeError('모터 노드의 준비 상태를 받지 못했습니다')

    def open_slot(self, slot):
        if self.phase() != 'idle':
            print('먼저 문을 닫아 모터 상태를 idle로 만드세요.')
            return
        for _ in range(7):
            self.tick()
        if self.phase() != 'idle':
            raise RuntimeError('열기 전에 문 닫힘 상태가 사라졌습니다')
        deadline = time.monotonic() + 85
        try:
            while time.monotonic() < deadline:
                self.tick(selected=slot)
                phase = self.phase()
                if self.state == f'{self.mode}:open:{slot}':
                    print(f'{slot}번 칸 열림 상태에 도달했습니다. 실제 정렬을 확인하세요.')
                    return
                if phase in ('fault', 'door_unconfirmed', 'close_failed'):
                    raise RuntimeError(f'열기 중 중단: {self.state}')
            raise RuntimeError('열기 제한 시간을 초과했습니다')
        finally:
            for _ in range(3):
                self.tick()

    def close_door(self):
        if self.phase() not in ('open', 'door_unconfirmed', 'close_failed'):
            print('현재 상태에서는 문 닫기 요청을 받지 않습니다.')
            return
        for _ in range(3):
            self.tick(close=True)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            self.tick()
            phase = self.phase()
            if phase == 'idle':
                print('문 닫힘 상태에 도달했습니다. 실제 문을 확인하세요.')
                return
            if phase in ('fault', 'close_failed'):
                raise RuntimeError(f'문 닫기 중 중단: {self.state}')
        raise RuntimeError('문 닫기 제한 시간을 초과했습니다')

    def close(self):
        for _ in range(3):
            self.tick()
        self.node.destroy_node()


def main():
    parser = argparse.ArgumentParser(description='선택한 원판 칸과 문을 수동으로 제어')
    parser.add_argument('--mode', choices=('sim', 'hardware'), required=True)
    args = parser.parse_args()
    rclpy.init(args=[])
    control = ManualMotorControl(args.mode)
    try:
        control.wait_ready()
        while True:
            print('\n1/2/3: 해당 칸 열기  c: 문 닫기  s: 상태  q: 종료')
            choice = input('선택: ').strip().lower()
            # input() blocks ROS callbacks; refresh status before using its age.
            control.tick()
            if choice in ('1', '2', '3'):
                control.open_slot(int(choice))
            elif choice == 'c':
                control.close_door()
            elif choice == 's':
                control.phase()
                print(control.state)
            elif choice == 'q':
                return
            else:
                print('1, 2, 3, c, s, q 중에서 선택하세요.')
    finally:
        control.close()
        rclpy.try_shutdown()


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
