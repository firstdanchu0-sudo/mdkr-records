MDKR RECORDS v3.0 — 2026-12-26
프로필/플레이어 랭킹 레이아웃 복구 + AP 세부 정밀도 + MuseDash.moe 7레벨 이상 최신곡 자동 수집

[반드시 먼저 읽어주세요]
이 ZIP은 아직 GitHub 저장소에 자동 배포된 상태가 아닙니다.
먼저 GitHub 저장소를 백업하고 아래 파일을 업로드해야 합니다.
기존 서버 기록, 전일 순위, 포인트 수식, 제출 DB를 수정하는 SQL은 없습니다.

1) 저장소 최상단에 파일 복사/덮어쓰기
  index.html                         [기존 교체]
  mdkr_pack_explorer_v2.js           [기존 교체: 최신 두 신규 팩 구분]
  mdkr_profile_precision_v3.js       [새 파일]
  mdkr_profile_precision_v3.css      [새 파일]

2) 저장소 내부 경로를 유지하며 다음 파일 추가
  scripts/sync_moe_charts.py                     [새 파일]
  .github/workflows/sync-moe-charts.yml          [새 파일]

   GitHub 웹에서 .github 경로 업로드가 어려우면:
   Add file -> Create new file -> .github/workflows/sync-moe-charts.yml
   파일 본문을 ZIP 속 동명의 YAML 파일에서 복사해 주세요.

3) GitHub Commit 후 Actions 에서 "Sync MuseDash.moe Lv.7+ charts and verified note counts"
   -> Run workflow -> Run workflow (main) 1회 실행.
   https://github.com/firstdanchu0-sudo/mdkr-records/actions/workflows/sync-moe-charts.yml
   초록색 성공 여부와 data/songs.json 변경/커밋 여부를 확인하세요.
   이 워크플로는 매주 월요일 오후 12:17(KST) 자동 갱신합니다.
   (UTC 월요일 03:17 = 한국 월요일 12:17)

4) GitHub Pages 배포 완료 뒤 Ctrl + Shift + R.

[포함 기능]
(1) #view에 남는 mdkr-activity-layout 홈 전용 2열 클래스 정리:
   플레이어 랭킹/프로필/관리자/제출 창 전체 너비 회복.
   프로필의 아바타/랭킹/통계 카드 가로 정렬과 모바일 반응형 보정.
(2) AP(ALL PERFECT)만 세부 정밀도 적용:
   100 - (세부값 / 총 노트 수) * 10.
   1401노트에서 21개 = 99.8501%.
   곡별 TOP10 랭킹 '세부' 셀 또는 E/L 셀에 작은 정밀도 텍스트,
   프로필 평균 AP 세부 정밀도(확인된 노트 수가 있는 AP 채보 기준),
   프로필 최근 승인 기록의 AP 정밀도 추가.
   노트 수를 확보하지 못한 채보는 자동으로 제외하거나 '노트 수 확인 중' 표시합니다.
   정확도 100%인 AP 기록 외에는 이 점수를 적용하지 않습니다.
(3) 전체 MuseDash.moe 공식 악곡팩을 확인해 Lv.7+ 숫자 난이도 채보를 안전하게 추가:
   - 현재 기존 data/songs.json을 읽고 신규 chart_id만 추가합니다.
   - 기존 chart_id/점수/노출 레벨/커스텀 이름/로컬 자켓은 보존합니다.
   - 기존 Lv. 변경 발견 시 로그만 남기고 관리자의 확인 전에는 바꾸지 않습니다.
   - 소스 팩 중 하나라도 실패하면 JSON은 수정되지 않습니다(부분 수집 방지).
   - 한국어 앨범/악곡명 및 신규 팩 이미지 주소를 포함합니다.
   - 별도 수집기: 일본 뮤즈대시 Wiki 공개 표의 곡명, 난이도 인덱스, Lv가 정확히
     일치하는 경우에만 노트 수 필드를 연결합니다. Wiki 접속 실패 시 노트 수는 빈 채로 유지.
   - MuseDash.moe 소스 난이도가 E/?? 등 숫자가 아닌 숨김 채보는 Lv.를 확정할
     수 없어 자동 등록하지 않습니다. 기존에 이미 등록된 숨김 채보는 유지됩니다.
   - GitHub Action을 처음 실행한 뒤에야 추가곡이 사이트에 나옵니다.

[중요 제한]
- 이번 ZIP만 올려서는 7+ 신곡 수집은 완료되지 않습니다. GitHub Actions 최초 실행 필수.
- 세부 정밀도는 노트 수를 검증할 수 있는 곡에만 표시됩니다.
- 100% AP의 세부값이 노트 수보다 높아 90% 아래로 계산되는 비정상 자료는 90%에 제한합니다.
- 운영 Supabase와 GitHub Actions의 실제 실행은 여기서 직접 완료하지 않았습니다.
- 기존 전일 랭킹/포인트/제출 SQL 스키마를 변경하지 않습니다.

개발자 검증:
  node --check mdkr_profile_precision_v3.js
  node --check mdkr_pack_explorer_v2.js
  python -m unittest discover -s tests -v
