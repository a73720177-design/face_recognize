#!/usr/bin/env bash
set -eo pipefail

usage() {
    printf '%s\n' '사용법: bash sh/run_hardware_safe.sh --slot1-confirmed [--camera 장치경로 [앱 옵션]]'
    printf '%s\n' '        bash sh/run_hardware_safe.sh --slot1-confirmed --manual'
    printf '%s\n' '카메라 생략 시 내장 컬러 카메라 /dev/video0을 사용합니다.'
    printf '%s\n' '시작 전에 원판을 실제 1번 칸에 두세요. 문은 완전 열림 또는 닫힘 끝점에 두세요.'
}
if [[ "${1:-}" == '--help' || "${1:-}" == '-h' ]]; then
    usage
    exit 0
fi
if [[ $# -lt 1 || "$1" != '--slot1-confirmed' ]]; then
    usage >&2
    exit 2
fi
shift
manual=false
camera=/dev/video0
if [[ $# -eq 0 ]]; then
    :
elif [[ "$1" == '--manual' && $# -eq 1 ]]; then
    manual=true
elif [[ "$1" == '--camera' && $# -ge 2 && -n "$2" ]]; then
    camera="$2"
    shift 2
else
    usage >&2
    exit 2
fi

base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$base"
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/local_setup.bash
set -u
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-85}"
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
device=/dev/ttyUSB0
if [[ ! -r "$device" || ! -w "$device" ]]; then
    printf '%s\n' 'U2D2 포트 접근 권한이 없습니다. dialout 그룹에서 이 명령을 실행하세요.' >&2
    exit 1
fi
motor_python="${SAFE_MOTOR_PYTHON:-$base/../env/dynamixel/bin/python}"
if [[ ! -x "$motor_python" ]]; then
    printf 'DYNAMIXEL Python을 찾을 수 없습니다: %s\n' "$motor_python" >&2
    exit 1
fi

probe="$(SAFE_MOTOR_PYTHON="$motor_python" bash sh/run_safe_motors.sh --probe --device "$device" --disk-id 1 --door-id 2)"
printf '%s\n' "$probe"
if [[ ! "$probe" =~ disk:\ ID=1\ position=([-]?[0-9]+)\ torque=0 ]]; then
    printf '%s\n' '원판 모터가 응답하지 않거나 토크가 켜져 있습니다.' >&2
    exit 1
fi
disk_zero="${BASH_REMATCH[1]}"
if [[ ! "$probe" =~ door:\ ID=2\ position=([-]?[0-9]+)\ torque=0 ]]; then
    printf '%s\n' '문 모터가 응답하지 않거나 토크가 켜져 있습니다.' >&2
    exit 1
fi
printf '확인된 1번 칸: 실제 엔코더 %s틱 → 논리적 0틱\n' "$disk_zero"

motor_executable="$(ros2 pkg prefix safe_motor_control)/lib/safe_motor_control/motor_control"
config="$base/ros2_ws/src/safe_motor_control/config/hardware.yaml"
"$motor_python" "$motor_executable" --ros-args --params-file "$config" \
    -p hardware:=true -p "disk_zero_encoder:=$disk_zero" -p disk_home_confirmed:=true &
motor_pid=$!
cleanup() {
    trap - EXIT INT TERM
    kill -INT "$motor_pid" 2>/dev/null || true
    wait "$motor_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

python3 py/wait_motor_ready.py
if ! kill -0 "$motor_pid" 2>/dev/null; then
    printf '%s\n' '실제 모터 노드가 종료됐습니다.' >&2
    exit 1
fi
if [[ "$manual" == true ]]; then
    python3 py/manual_motor_control.py --mode hardware
else
    SAFE_EXPECT_MOTOR_MODE=hardware bash sh/run_linux.sh --camera "$camera" "$@"
fi
