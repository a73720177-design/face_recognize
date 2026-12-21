# 브랜치 버전과 태그

기존 태그가 없어 현재 브랜치 끝을 기준으로 버전을 처음 지정했습니다. 태그는 각 브랜치의 해당 시점 커밋을 가리키며, 이후 브랜치가 이동해도 태그는 바뀌지 않습니다. 접미사가 붙은 이전 브랜치 태그는 보관용 스냅샷입니다.

| 브랜치 | 태그 | 설명 |
| --- | --- | --- |
| `main` (PR #9·#10 병합 전) | `v0.1.0` | 작업 시작 시점의 기본 브랜치 |
| `main` | `v0.2.0-rc.0` | PR #9·#10 병합 직후, 정리 작업 전 |
| `chore/align-local-layout` | `v0.1.0-align-local-layout` | 병합 전 폴더 구성 작업 |
| `fix/linux-close-reauth` | `v0.1.0-linux-close-reauth` | 병합 전 인증 해제 수정 |
| `work/linux-integration` | `v0.1.0-linux-integration` | 위 브랜치와 동일한 커밋의 작업 별칭 |
| `fix/require-mounted-camera` | `v0.1.0-require-mounted-camera` | 이전 카메라 경로 요구 작업 |
| `work/safe-mounted-camera` | `v0.2.0-rc.1` | 내장 카메라·실제 모터 연동, 사용하지 않는 단일 칸 시험 도구 정리 |

최근 브랜치의 `VERSION`은 `0.2.0-rc.1`입니다. 카메라와 모터 시뮬레이션은 검증했지만 최근 수정 뒤 실제 모터 왕복 동작은 아직 재시험하지 않아 후보 버전으로 표기했습니다. 얼굴·동작 사용자 데이터가 있는 `data/`는 버전과 태그에 포함하지 않습니다.
