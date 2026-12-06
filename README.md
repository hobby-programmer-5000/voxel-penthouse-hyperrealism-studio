# 3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오 — V5.1 하이퍼리얼리즘 & 최적화 통합 패키지

본 패키지는 초기 6학제 공간 기획 선별(Shortlist)부터 204.2㎡ 6실 스카이 펜트하우스 구현, 최신 Three.js(`r187`) 및 `three-mesh-bvh`(`0.10.0`) 기반 하드웨어 WebGL 2.0 광선추적(BVH GI·소프트 반그림자)·절차적 PBR 합성 업그레이드, 그리고 V5.1 계층 정점 배칭·2계층 BVH·셰이더/메모리 최적화 및 실제 Google Chrome + NVIDIA GeForce RTX 2070 GPU 기반 자율 검증 루프(`loop-engineering`) 완료 산출물을 모두 수록합니다.

## 라이브 데모 및 리포트 (GitHub Pages)

- **포털 홈 (`index.html`):** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/
- **3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오 바로 실행:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/01_app/voxel-room-diorama-studio.html
- **WebGL 2.0 · MeshBVH · D3D11 FXC 최적화 리서치 & V5.1 검증 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/webgl2-bvh-optimization-research-report.html
- **V5.1 통합 마스터 프로젝트 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/voxel-studio-master-project-report.html
- **실사 건축 시각화(ArchViz) 물리 광학·BVH 광선추적 심층 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/architectural-pbr-pathtracing-engineering-report.html
- **Three.js 하이퍼리얼리즘 리서치 보고서 (V5 확장판):** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/threejs-hyperrealism-research-report.html
- **건축 공간·일조·동선 연구 및 Top 10 경선 보고서:** https://hobby-programmer-5000.github.io/voxel-penthouse-hyperrealism-studio/02_reports/voxel-room-research-report.html

## 폴더 구성 안내

1. **`01_app/`**
   - `voxel-room-diorama-studio.html`: **최종 V5.1 실사·최적화 3D 스카이 펜트하우스 & 복셀 디오라마 스튜디오** 단일 실행 웹앱 (`1,543.9 KB`, 외부 CDN 의존성 `0개`). 인라인 `Three.js r187` + `RectAreaLightUniformsLib` + `three-mesh-bvh@0.10.0`(`74,998` 삼각형 2계층 SAH/CENTER 가속 구조, `303.1 KB` `RGBA8` 알베도 텍스처) + 재질별 계층 정점 배칭(거실 드로우 콜 `434 → 154 → 56`, `-87.1%`) + Pass 5+6 퓨전 단일 클립 삼각형 + `17`개 D3D11 `FXC` 프로그램 탑재.

2. **`02_reports/`** (무스크립트 정적 에디토리얼 HTML · WCAG AAA 명암비 `>= 7.0:1` · SVG 경계 전수 검증 통과)
   - `webgl2-bvh-optimization-research-report.html`: **[V5.1 신규 추가] WebGL 2.0 · MeshBVH · D3D11 FXC 최적화 리서치 & 하드웨어 검증 보고서** (드로우 콜 배칭, 2계층 정적/동적 BVH 분리 및 `CENTER` 분할, `faceIndices.x / 3u` 불변성 기반 `RGBA8` `12.67×` 메모리 압축, Pass 5+6 퓨전, D3D11 `FXC` `USE_AOMAP` 역설 실험 수록)
   - `voxel-studio-master-project-report.html`: **V5.1 통합 마스터 프로젝트 보고서** (V4 한계 해부, V5 광선추적 아키텍처 전환, V5.0 vs V5.1 RTX 2070 최적화 전후 실측 비교 수록)
   - `architectural-pbr-pathtracing-engineering-report.html`: **실사 건축 시각화(ArchViz) 물리 광학·BVH 광선추적·절차적 PBR 엔지니어링 심층 보고서** (렌더링 방정식 분해, 다중반사 GTAO 에너지 보존 수식, `256×256` 헤링본·칼라카타·부클레·Scharr 법선 합성, Windows ANGLE D3D11 `FXC` 우버 셰이더 컴파일 법칙 규명)
   - `threejs-hyperrealism-research-report.html`: **Three.js 하이퍼리얼리즘 리서치 보고서 (V5 확장판)** (10인의 크리에이터 시네마틱 기법 + `three@0.187.0`·`three-mesh-bvh@0.10.0` 스펙 및 SIGGRAPH 원전 수식 섹션 증보)
   - `voxel-room-research-report.html`: **건축 공간·일조·동선 연구 및 Top 10 경선 보고서 (V5 갱신판)** (84→10 블라인드 경선 원장, 한국 가구·동선·NOAA 일조 수식 및 인라인 `r187 + MeshBVH` 이중 엔진 명세 반영)

3. **`03_screenshots/`**
   - `v51_optimized_living_and_cutaway_diptych.png`: V5.1 계층 배칭 및 섀도우 동결 적용 후 거실(`DC 56`)·단면도(`DC 158`) RTX 2070 실렌더링 검증 플레이트
   - `real_webgl2_v5_contact_sheet.png`: 9종 표준 뷰포트(거실·주방·마스터 골든아워·서재·심야 22:00·루프탑·단면도·드래그 중·돌하우스 틸트시프트) RTX 2070 실렌더링 컨택트 시트
   - `v4_vs_v5_photorealism_comparison.png`: 동일 펜트하우스 씬의 기존 V4 대비 최종 V5 실사 품질 전후 비교 시트
   - `v5_interior_4room_showcase.png`, `v5_terrace_and_night_diptych.png`: 주요 실내 4실 및 석양·심야 조명 대조 플레이트
   - `webgl_v5_1_living_interior.png` ~ `webgl_v5_9_rooftop_terrace.png`: 9종 뷰포트 고해상도(`1440×900`) WebGL 2.0 원본 캡처 (이전 단계 비교용 `webgl_v4_*.png` 함께 보존)

4. **`04_docs_and_specs/`**
   - `voxel-room-diorama-studio_spec.md`: 6학제 공간·물리·진단 설계 명세 및 V5.1 실사 광학·최적화 아키텍처 명세서
   - `REFERENCES_APA7_VERIFIED.md`: 핵심 그래픽스·BVH 원전 논문 8편의 APA 제7판 서지 및 Crossref DOI 대조 검증 명세
   - `shortlist_ledger.json`: 초기 아이디어 블라인드 채점 및 결선 반론 원장 데이터
   - `project_milestones.md`: 마일스톤 1~5 진행 및 RTX 2070 최적화 검증 완료 기록

5. **`05_verification_and_scripts/`**
   - `v5_modules/`: 인라인 `three_r187_bvh.min.js`, 무캔버스 `Uint8Array DataTexture` PBR·정점 배칭 모듈 `hyperreal_assets_v5.js`, 2계층 BVH·Pass 5+6 퓨전 광선추적 모듈 `hyperreal_optics_v5.js` 원본
   - `upgrade_hyperrealism_v5.py`: 멱등성(SHA-256 동일성)을 보장하는 V5.1 인라인 `Three.js r187 + MeshBVH` 통합 빌드 스크립트
   - `verify_hyperrealism_e2e.js`: 실제 Google Chrome GPU 기반 9종 뷰포트 렌더링·20개 RLVR 게이트(V5.1 성능 예산 포함)·20회 리빌드 메모리 무누수(`geoDelta=0, texDelta=0`)·카오스 퍼징 E2E 검증 스위트
   - `build_v51_optimization_report.py`, `build_v5_reports.py`: 5종 정적 HTML 보고서 빌드 및 SVG 경계 검증 스크립트
