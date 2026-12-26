MDKR 겨울 고정 + LEGENDARY 전곡 AP 업데이트

[GitHub]
index.html, mdkr_winter.js, mdkr_winter.css 3개를 저장소 최상단에 덮어쓰기.
이미 업로드된 mdkr_winter_banner.webp는 유지.
겨울 배너, 배경 및 쌓인 눈은 항상 표시되고 버튼은 눈송이 움직임만 끕니다.
기존 배너 접기 기능은 유지. 이전 배너 이미지 파일은 저장소에서 삭제하지 않았으나 표시되지 않습니다.
기존 이미지까지 삭제하고 싶다면 styles.css에서 assets/hero/latest_update_cover.png 참조를 mdkr_winter_banner.webp로 교체한 다음 기존 이미지 삭제 가능.

[Supabase SQL Editor]
mdkr_legendary_all_ap.sql 전체를 한 번 실행. 기존 mdkr_available_titles 함수의 LEGENDARY 분기에만 두 조건을 추가합니다.
PEROPERO: 현재 사이트 Lv.12 15채보 전부 승인 AP.
MUSE DASH: 현재 사이트 Lv.11 139채보 + Lv.12 15채보 전부 승인 AP.
같은 곡의 MASTER/HIDDEN은 각각 별도 채보로 계산.
과거 승인 기록도 적용. 제출/포인트/랭킹 테이블 수정 없음.
기존 함수가 예상과 다른 경우 SQL 전체 롤백 및 오류 표시.
새 악곡 출시 이후 Lv.11/12가 추가되면 mdkr_title_required_charts에 해당 ID와 레벨을 관리자 SQL로 추가해야 합니다. 자동 수집 Actions는 Supabase를 쓰지 않으므로 자동 반영되지 않습니다.
운영 DB 실 실행 미검증.
