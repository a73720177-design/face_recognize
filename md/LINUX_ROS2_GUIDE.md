# Ubuntu 한 대에서 카메라와 모의 금고 실행

Ubuntu 24.04 / ROS 2 Jazzy에서 **노트북 내장 컬러 카메라 `/dev/video0`**로 얼굴·손 동작을 인증하고 모터 노드를 함께 실행합니다. 아래 테스트에서는 모터가 시뮬레이션으로 동작합니다. 별도 카메라를 장착하면 `--camera`로 그 장치 경로를 지정합니다.

## 1. 처음 한 번 설치

저장소 최상위 폴더에서 실행합니다.

```bash
source /opt/ros/jazzy/setup.bash
python3 -m venv .venv-linux
.venv-linux/bin/python -m pip install -r txt/requirements-linux.txt
.venv-linux/bin/python -c 'import rclpy, cv2, mediapipe; print("imports OK")'
.venv-linux/bin/python py/recognition.py --self-test
(cd ros2_ws && colcon build --packages-select safe_motor_control)
```

시스템 Python과 격리된 가상환경으로 ROS 2 Jazzy의 Python 모듈과 카메라용 패키지를 사용합니다. 설치한 환경에서 한글 글꼴이 없으면 Ubuntu의 `fonts-nanum`을 설치하거나 `SAFE_FONT_PATH`에 한글 폰트 파일 경로를 지정합니다. 첫 모델 다운로드에는 인터넷이 필요합니다.

## 2. 터미널 A에서 가짜 모터 켜기

```bash
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/local_setup.bash
export ROS_DOMAIN_ID=85 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
ros2 run safe_motor_control motor_control --ros-args -p hardware:=false
```

`Simulation mode`라고 나오면 정상입니다. 기존 Windows 연동용 HTTPS 브리지와 시험용 인증 발행자는 끈 상태로 진행합니다.

## 3. 터미널 B에서 내장 컬러 카메라를 열고 2번 칸 등록

현재 장치에서 `/dev/video0`은 컬러 카메라입니다. `/dev/video2`는 흑백 화면이 어두움·밝음으로 번갈아 나타나는 장치라 인증 화면에 사용하지 않습니다. 카메라 경로가 바뀌었을 때는 아래 목록을 확인합니다.

금고 상단의 USB 카메라를 Ubuntu PC에 연결한 뒤 아래 목록에서 **해당 카메라의 영상 장치 경로**를 확인합니다. 어느 항목인지 헷갈리면 상단 카메라 USB를 한 번 빼고 다시 연결하여 새로 생긴 항목을 비교합니다.

```bash
ls -l /dev/v4l/by-id/ /dev/v4l/by-path/
```

보통 해당 카메라의 `video-index0` 항목부터 확인합니다. `by-id`가 없다면 같은 USB 포트의 `by-path`를 사용할 수 있습니다. 아래 첫 줄에서 프롬프트가 나타나면 확인한 **전체 경로**를 붙여넣고 Enter를 누릅니다.

```bash
ls -l /dev/v4l/by-path/
```

기본 실행은 내장 컬러 카메라 `/dev/video0`을 엽니다.

```bash
ROS_DOMAIN_ID=85 bash sh/run_linux.sh
```

화면에 사용자의 얼굴과 손·팔 자세가 함께 들어오는지 확인하고 등록과 인증을 시험합니다. 다른 컬러 카메라를 쓸 때만 `--camera 장치경로`를 지정합니다.

1. 터미널에서 작업 **1**, 금고 번호 **2**, 테스트 이름, 단계 수 **1**을 순서대로 입력합니다.
2. 얼굴 창에서 얼굴을 비추고 **S**로 저장한 뒤 **Q**를 누릅니다.
3. 동작 창에서 얼굴 확인을 기다리고 손이나 팔 자세를 잡은 뒤 **P**를 누릅니다. 5초 뒤 촬영합니다.

## 4. 터미널 C에서 상태 확인하고 2번 칸 열고 닫기

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=85 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
ros2 topic echo /safe/motor_status
```

- 터미널 B의 메뉴에서 작업 **2**와 금고 번호 **2**를 선택합니다.
- 카메라 창에 얼굴이 확인되면 같은 자세를 잡고 **U**를 누릅니다. `sim:open:2`가 뜰 때까지 얼굴을 계속 비춥니다.
- 카메라 창에 초점을 두고 **C**를 누릅니다. 화면에 **가짜 모터: 2번 · 문 닫는 중 → 가짜 모터: 문 닫힘 · 대기**가 표시됩니다. 터미널 C에서는 `sim:closing:2 → sim:idle:0`이 같은 동작을 뜻합니다. C로 닫기를 시작하면 기존 인증은 끝납니다. 다시 열려면 얼굴을 확인한 후 U로 새로 인증합니다.
- **Q**를 눌러 메뉴로 돌아오고 **0**으로 프로그램을 종료합니다. 상태 터미널과 모터 터미널은 각각 **Ctrl+C**로 끝냅니다.

정상 순서는 `sim:idle:0 → sim:rotating:2 → sim:opening:2 → sim:open:2 → sim:closing:2 → sim:idle:0`입니다. 시간이 걸리거나 얼굴이 끊기면 `sim:fault:2`가 표시될 수 있으므로 모터 터미널의 오류를 확인합니다. 인증 상태는 얼굴과 패턴의 결과이고, 화면의 모터 상태 줄과 터미널 C는 문과 원판의 상태를 보여줍니다.

## 자동으로 연동 검증하기

위 수동 시험을 종료한 뒤 저장소 최상위에서 실행합니다. 이 테스트는 가짜 카메라 프레임과 제어된 얼굴·동작 인식 결과를 사용합니다. 실제 인증 흐름의 U/C 키 처리와 실제 ROS 2 토픽을 지나 별도 모의 모터 프로세스의 상태를 검증합니다.

```bash
source /opt/ros/jazzy/setup.bash
source ros2_ws/install/local_setup.bash
ROS_DOMAIN_ID=96 .venv-linux/bin/python -B ros2_ws/tests/check_camera_to_motor.py
```

마지막 출력은 `camera-to-motor OK`입니다. 원판 차단, 인증 신호 소실, 닫힘 실패 후 재시도까지 확인하려면 [모터 단독 테스트](../ros2_ws/README.md)를 실행합니다. 실제 모터 커미셔닝은 이 절차와 별개입니다.

기술적인 토픽 계약과 변경 경위는 [기존 인수인계 기록](LINUX_ROS2_HANDOFF.md)에 보관합니다.

## 한 터미널에서 카메라와 가짜 모터 시험 시작

토픽을 각각 실행하는 대신, 설치·빌드 후 저장소 루트에서 `bash sh/live-camera-session.sh`를 실행할 수 있습니다. `bash sh/live-camera-session.sh retest`로 실행하면 등록된 2번 칸의 인증 화면으로 바로 들어갑니다. 실행하는 동안 모터는 시뮬레이션으로 동작하고, 이번 시험의 로그 위치를 터미널에 표시합니다. 기존 카메라 및 모터 노드는 종료한 뒤 시작합니다.

[프로젝트 폴더 구성](PROJECT_LAYOUT.md)

실제 실행과 번호별 수동 제어 명령은 [금고 인식·모터 실행 매뉴얼](금고_인식_모터_실행_매뉴얼.md)에 정리했습니다.

## 보정된 실제 모터와 인증 앱 함께 실행

원판을 **실제 1번 칸**에 맞추고, 문은 완전 열림 또는 완전 닫힘 위치에 둡니다. 기본 카메라는 내장 컬러 카메라 `/dev/video0`입니다. 현재 로그인 세션에 `dialout` 그룹 권한이 적용되지 않았다면 다음처럼 실행합니다.

```bash
cd /home/jaegyun-jung/face_recognize/work/linux-main
sg dialout -c 'bash sh/run_hardware_safe.sh --slot1-confirmed'
```

`sh/run_hardware_safe.sh`는 두 모터의 통신과 토크 해제 상태를 확인하고, 현재 원판 엔코더 값을 1번 칸의 **논리적 0틱**으로 사용합니다. 전진 보정값은 **1→2: 5431틱, 2→3: 5612틱, 3→1: 5431틱**이며 문은 닫힘 **932틱**, 열림 **2504틱**입니다. 실제 모터 노드를 시작한 뒤 `/safe/motor_status`가 `hardware:` 모드인지 확인하고 얼굴·동작 인증 앱을 실행합니다. `--slot1-confirmed`는 사용자가 원판의 실제 1번 칸 정렬을 확인한 경우에만 사용합니다. 전원 재시작 후에도 이 확인이 필요합니다.

앱에서 금고 번호를 선택하고 얼굴·동작 인증을 마치면 해당 칸으로 원판이 이동한 뒤 문이 열립니다. 원판은 문이 닫힌 상태에서만 이동합니다. 문이 열린 상태로 시작했다면 화면의 **C**를 눌러 닫은 다음 인증합니다. 종료하면 실행기가 모터 노드에 종료 신호를 보내 토크를 해제합니다. 실기구 시험 전에는 카메라에서 선택한 금고 번호와 원판 칸이 일치하는지 현장에서 확인합니다.

설정 파일의 `hardware: false`는 기본 실행을 모의 장치로 유지합니다. 위 실행기만 실제 하드웨어를 명시적으로 켜며, 인증 앱은 `hardware:` 모터 상태가 최신일 때에만 잠금 해제 요청을 보냅니다. 이전 모의 모터 노드가 같은 `ROS_DOMAIN_ID`에서 실행 중이면 실행기가 시작을 거부합니다.
