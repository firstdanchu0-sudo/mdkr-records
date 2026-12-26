MDKR RECORDS · 2026 겨울 테마

GitHub 저장소 최상단에 아래 4개 파일을 올리세요.
https://github.com/firstdanchu0-sudo/mdkr-records

  index.html                 기존 파일 교체 (기존 모든 스크립트 유지)
  mdkr_winter.css            새 파일
  mdkr_winter.js             새 파일
  mdkr_winter_banner.webp    새 파일 (제공받은 이미지 원본 그대로)

Commit 후 Pages 배포 완료를 확인하고 Ctrl+Shift+R을 누르세요.
기본적으로 겨울 테마 ON. 상단 BGM 옆 눈송이 버튼을 클릭하면
기존 테마/배너로 돌아가며 선택값은 브라우저에 저장됩니다.
기존 배너 접기 설정은 유지합니다. 접혀 있다면 '배너 펼치기'를 누르세요.

눈 효과: PC 최대 52개 / 모바일 23개, 초당 최대 약 30프레임,
비활성 탭 및 시스템의 동작 줄이기 설정에서 애니메이션 정지.
클릭/입력 가림 방지(pointer-events:none). 기존 #view, Supabase, 기록,
곡 데이터, 랭킹, 포인트, BGM, 자동 수집 파일은 수정하지 않습니다.
SQL, Actions 수동 실행은 필요 없습니다. Pages의 일반 배포만 필요합니다.

시즌 종료 시: index.html의 mdkr_winter.css, mdkr_winter.js 링크 두 줄을
제거하면 전체 사이트가 원래 테마로 돌아갑니다. 기존 배너 원본은 보존됩니다.

검증: JS 문법 검사, Chromium 모의 화면(PC/모바일), 토글, 입력 유지,
저장값 복원(모의 저장소), reduced-motion, 가로 넘침 검사 통과.
실제 운영 사이트에서의 배포/통합 테스트는 미실시.
