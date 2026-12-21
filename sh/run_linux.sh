#!/usr/bin/env bash
set -eo pipefail
task_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source /opt/ros/jazzy/setup.bash
set -u
export ROS_AUTOMATIC_DISCOVERY_RANGE="${ROS_AUTOMATIC_DISCOVERY_RANGE:-LOCALHOST}"
export ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-85}"
camera_set=false
for arg in "$@"; do
    if [[ "$arg" == '--camera' ]]; then
        camera_set=true
        break
    fi
done
if [[ "$camera_set" == false ]]; then
    set -- --camera /dev/video0 "$@"
fi
exec "$task_root/.venv-linux/bin/python" "$task_root/py/recognition.py" --ros2 "$@"
