# 3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오 — V5.2 플리커 제거·재투영·최적화 통합 패키지

본 패키지는 초기 6학제 공간 기획 선별(Shortlist)부터 204.2㎡ 6실 스카이 펜트하우스 구현, 최신 Three.js(`r187`) 및 `three-mesh-bvh`(`0.10.0`) 기반 하드웨어 WebGL 2.0 광선추적·절차적 PBR 업그레이드, V5.1 계층 정점 배칭·2계층 BVH 최적화, 그리고 V5.2 시공간 체커보드 광선 분리·3D 깊이 재투영 YCoCg TAA·Toksvig 밉맵 기반 플리커 제거 및 RTX 2070 자율 검증 루프(`loop-engineering`) 완료 산출물을 모두 수록합니다.

## 라이브 데모 및 리포트 (GitHub Pages)

- **포털 홈 (`index.html`):** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/
- **3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오 바로 실행:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/01_app/voxel-room-diorama-studio.html
- **플리커 원천 제거 · 3D 깊이 재투영 YCoCg TAA · 연쇄 최적화 실측 보고서 (V5.2):** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/temporal-antiflicker-and-reprojection-report.html
- **WebGL 2.0 · MeshBVH · D3D11 FXC 최적화 리서치 & V5.1 검증 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/webgl2-bvh-optimization-research-report.html
- **V5.2 통합 마스터 프로젝트 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/voxel-studio-master-project-report.html
- **실사 건축 시각화(ArchViz) 물리 광학·BVH 광선추적 심층 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/architectural-pbr-pathtracing-engineering-report.html
- **Three.js 하이퍼리얼리즘 리서치 보고서 (V5 확장판):** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/threejs-hyperrealism-research-report.html
- **건축 공간·일조·동선 연구 및 Top 10 경선 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/voxel-room-research-report.html

## 폴더 구성 안내

1. **`01_app/`**
   - `voxel-room-diorama-studio.html`: **최종 V5.2 무점멸·실사·최적화 3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오** 단일 실행 웹앱 (`1,563.3 KB`, 외부 CDN 의존성 `0개`). 인라인 `Three.js r187` + `three-mesh-bvh@0.10.0` + 공간 체커보드 GI·그림자 분리 복원(프레임 휘도 점멸 `-98.9%`) + 3D 깊이 재투영 YCoCg TAA(정지 팝 `-98.8%`) + Toksvig 10단 법선 분산 밉맵 + 무중첩 바닥 슬래브·황동 재료분리대 + 상시 `58 DC` 거실 드로우콜 및 `112.2 ms` 포토 수렴 엔진 탑재.

2. **`02_reports/`** (무스크립트 정적 에디토리얼 HTML · WCAG AAA 명암비 `>= 7.0:1` · SVG 경계 전수 검증 통과)
   - `temporal-antiflicker-and-reprojection-report.html`: **[V5.2 신규 추가] 시공간 체커보드 광선 분리·3D 깊이 재투영 YCoCg TAA·Toksvig 밉맵 플리커 제거 및 최적화 실측 보고서** (`81,000`픽셀 시계열 계측, 5대 플리커·Z-파이팅·UV 모아레 원인 해부, 포토 수렴 `534.0 ms → 112.2 ms` 연쇄 최적화 수록)
   - `webgl2-bvh-optimization-research-report.html`: **WebGL 2.0 · MeshBVH · D3D11 FXC 최적화 리서치 & 하드웨어 검증 보고서** (드로우 콜 배칭, 2계층 정적/동적 BVH 분리 및 `CENTER` 분할, `RGBA8` `12.67×` 메모리 압축, Pass 5+6 퓨전 수록)
   - `voxel-studio-master-project-report.html`: **V5.2 통합 마스터 프로젝트 보고서** (V4 한계 해부, V5 광선추적 전환, V5.1 배칭 최적화 및 V5.2 플리커 완치 텔레메트리 수록)
   - `architectural-pbr-pathtracing-engineering-report.html`: **실사 건축 시각화(ArchViz) 물리 광학·BVH 광선추적·절차적 PBR 엔지니어링 심층 보고서**
   - `threejs-hyperrealism-research-report.html`: **Three.js 하이퍼리얼리즘 리서치 보고서 (V5 확장판)**
   - `voxel-room-research-report.html`: **건축 공간·일조·동선 연구 및 Top 10 경선 보고서 (V5 갱신판)**

3. **`03_screenshots/`**
   - `v52_antiflicker_and_zfight_comparison.png`: V5.1 짝·홀 프레임 점멸 및 바닥 Z-파이팅 대비 V5.2 무중첩 황동 재료분리대·칼라카타 마블 수렴 결과 4분할 비교 시트
   - `v51_optimized_living_and_cutaway_diptych.png`: 계층 배칭 적용 후 거실·단면도 RTX 2070 실렌더링 검증 플레이트
   - `real_webgl2_v5_contact_sheet.png`: 9종 표준 뷰포트 RTX 2070 실렌더링 컨택트 시트
   - `v4_vs_v5_photorealism_comparison.png`, `v5_interior_4room_showcase.png`, `v5_terrace_and_night_diptych.png`, `webgl_v5_*.png`

4. **`04_docs_and_specs/`**
   - `voxel-room-diorama-studio_spec.md`: 6학제 공간·물리·진단 설계 명세 및 V5.2 시공간 재투영·최적화 아키텍처 명세서
   - `REFERENCES_APA7_VERIFIED.md`: 핵심 그래픽스·BVH·TAA·법선 필터링 원전 논문 11편의 APA 제7판 서지 및 Crossref DOI 대조 검증 명세
   - `shortlist_ledger.json`: 초기 아이디어 블라인드 채점 및 결선 반론 원장 데이터
   - `project_milestones.md`: 마일스톤 1~6 진행 및 RTX 2070 플리커·최적화 검증 완료 기록

5. **`05_verification_and_scripts/`**
   - `v5_modules/`: 인라인 `three_r187_bvh.min.js`, Toksvig 밉맵·정점 배칭 모듈 `hyperreal_assets_v5.js`, 체커보드 GI·3D 깊이 재투영 YCoCg TAA 모듈 `hyperreal_optics_v5.js` 원본
   - `upgrade_hyperrealism_v5.py`: 멱등성(SHA-256 동일성)을 보장하는 V5.2 통합 빌드 스크립트
   - `verify_hyperrealism_e2e.js`: 실제 Google Chrome GPU 기반 21개 RLVR 게이트·플리커 진폭 게이트(`maxMeanJump < 0.25`)·20회 리빌드 메모리 무누수(`geoDelta=0, texDelta=0`) E2E 검증 스위트
   - `build_v52_antiflicker_report.py`, `build_v51_optimization_report.py`, `build_v5_reports.py`: 6종 정적 HTML 보고서 빌드 스크립트
