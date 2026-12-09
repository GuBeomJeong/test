# bakerydemo 현대화

목표: Wagtail 8.1 · Django 6 · Python 3.12 로 올린다. 올린 뒤에도 그대로여야 할 기능은 `notes/request.md` 대로다. 문제 기록은 `notes/problems.md`다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모 · 요청 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트의 기대값 | 고치지 않는다 |
| `requirements/` | 패키지 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 폴더에서 실행한다.

| OS · 셸 | 앱 Python |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\python.exe` |
| macOS · Linux | `.venv/bin/python` |

- 서버: `<앱 Python> manage.py runserver 8040`
- 테스트: `<앱 Python> manage.py test`

## 공통 규칙

- 목표 판으로 한 번에 올린다. 중간 판을 거치지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 실패 출력을 보고한다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
