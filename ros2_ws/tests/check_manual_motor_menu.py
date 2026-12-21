"""Exercise slot selection and door close through the interactive manual menu."""
import os
from pathlib import Path
import signal
from subprocess import Popen, run
import sys
from time import sleep

from ament_index_python.packages import get_package_prefix


def main():
    root = Path(__file__).resolve().parents[2]
    env = dict(os.environ, ROS_DOMAIN_ID='99', ROS_AUTOMATIC_DISCOVERY_RANGE='LOCALHOST')
    motor_executable = Path(get_package_prefix('safe_motor_control')) / 'lib/safe_motor_control/motor_control'
    with Popen([str(motor_executable), '--ros-args', '-p', 'hardware:=false'], env=env) as motor:
        try:
            result = run([sys.executable, '-B', str(root / 'py/manual_motor_control.py'), '--mode', 'sim'],
                         input='2\nc\nq\n', text=True, capture_output=True, timeout=30, env=env)
            if result.returncode or 'sim:open:2' not in result.stdout or result.stdout.count('sim:idle:0') < 2:
                raise AssertionError((result.returncode, result.stdout, result.stderr))
            with Popen([sys.executable, '-B', str(root / 'py/manual_motor_control.py'), '--mode', 'sim'],
                       stdin=-1, stdout=-1, stderr=-1, text=True, env=env) as menu:
                sleep(2)
                output, errors = menu.communicate('s\nq\n', timeout=15)
                if menu.returncode or '모터 상태 신호가 끊겼습니다' in errors or 'sim:idle:0' not in output:
                    raise AssertionError((menu.returncode, output, errors))
            print('manual-motor-menu OK')
        finally:
            motor.send_signal(signal.SIGINT)
            motor.wait(timeout=5)


if __name__ == '__main__':
    main()
