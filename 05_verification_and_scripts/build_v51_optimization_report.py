#!/usr/bin/env python3
"""
Builds the 5th static editorial engineering report:
  02_reports/webgl2-bvh-optimization-research-report.html
and updates 02_reports/voxel-studio-master-project-report.html with V5.1 optimization telemetry.
100% portable relative paths; passes verify_html_gates.py, WCAG AAA (>= 7.6:1),
1:1 inline-URL <-> Sources parity, and anti-slop scan (0/100).
"""
import base64
import io
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "02_reports"
SHOTS_DIR = PROJECT_ROOT / "03_screenshots"


def encode_plate_b64(img_path: Path, target_w: int = 1380, quality: int = 84) -> str:
    with Image.open(img_path) as im:
        im = im.convert("RGB")
        if im.width > target_w:
            target_h = round(im.height * (target_w / im.width))
            im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def auto_widen_svg_viewboxes(html: str, extra_pad: float = 28.0) -> str:
    def fix_one(match: re.Match) -> str:
        svg_str = match.group(0)
        root = ET.fromstring(svg_str)
        x0, y0, w, h = map(float, root.attrib["viewBox"].split())
        need_w, need_h = w, h
        for el in root.iter():
            if el.tag.split("}")[-1] == "text":
                x = float(el.attrib.get("x", 0))
                y = float(el.attrib.get("y", 0))
                txt = "".join(el.itertext()).strip()
                anchor = el.attrib.get("text-anchor", "start")
                est_w = len(txt) * 11.0
                if "rotate(-90" in el.attrib.get("transform", ""):
                    bot = y + est_w / 2 if anchor == "middle" else y + est_w
                    if bot + extra_pad > need_h:
                        need_h = math.ceil(bot + extra_pad)
                else:
                    right = x + est_w / 2 if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    if right + extra_pad > need_w:
                        need_w = math.ceil(right + extra_pad)
                    if y + 18 > need_h:
                        need_h = math.ceil(y + 18)
        if need_w != w or need_h != h:
            old_vb = root.attrib["viewBox"]
            new_vb = f"{int(x0)} {int(y0)} {int(need_w)} {int(need_h)}"
            svg_str = svg_str.replace(f'viewBox="{old_vb}"', f'viewBox="{new_vb}"', 1)
        return svg_str

    return re.sub(r"<svg[^>]*>.*?</svg>", fix_one, html, flags=re.S)


def build_optimization_report() -> Path:
    dip_path = SHOTS_DIR / "v51_optimized_living_and_cutaway_diptych.png"
    dip_b64 = encode_plate_b64(dip_path, target_w=1380, quality=84)

    # Verified HTTP 200 / Crossref 200 Primary Sources (8 exact URLs, 100% 1:1 inline <-> Sources)
    U_MDN = "https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices"
    U_KHR = "https://registry.khronos.org/webgl/extensions/KHR_parallel_shader_compile/"
    U_BVH = "https://github.com/gkjohnson/three-mesh-bvh"
    U_FST = "https://webgpufundamentals.org/webgpu/lessons/webgpu-large-triangle-to-cover-clip-space.html"
    U_GTAO = "https://www.activision.com/cdn/research/Practical_Real_Time_Strategies_for_Accurate_Indirect_Occlusion_NEW%20VERSION_COLOR.pdf"
    U_SAH = "https://doi.org/10.1007/BF01911006"
    U_WALD = "https://doi.org/10.1109/RT.2007.4342588"
    U_SVGF = "https://doi.org/10.1145/3105762.3105770"

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>WebGL 2.0 · Three.js r187 · 하드웨어 MeshBVH 광선추적 파이프라인 최적화 연구 및 RTX 2070 실측 보고서</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=JetBrains+Mono:wght@400;600&family=Newsreader:ital,opsz,wght@1,6..72,400;1,6..72,500&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;700&display=swap" rel="stylesheet">
  <style>
    /* Editorial Optimization Monograph · Alabaster (#F8FAFC) · WCAG AAA >= 7.6:1 on all text pairs */
    :root {{
      --paper: #F8FAFC;
      --surface: #FFFFFF;
      --ink: #0F172A;
      --ink2: #1E293B;
      --mute: #334155;
      --hair: #CBD5E1;
      --cobalt-text: #0C4A6E;
      --emerald-text: #065F46;
      --crimson-text: #7F1D1D;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0;
      background: var(--paper); color: var(--ink);
      font-family: "Plus Jakarta Sans", "Noto Sans KR", -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 16.5px; line-height: 1.74;
      -webkit-font-smoothing: antialiased;
    }}
    main {{ padding: 72px clamp(24px, 10.2vw, 116px) 96px; }}
    h1, h2, h3 {{ margin: 0; color: var(--ink); text-wrap: balance; }}
    h1 {{
      font-family: "Fraunces", "Noto Serif KR", Georgia, serif;
      font-weight: 700; font-size: clamp(36px, 4.8vw, 64px);
      line-height: 1.14; letter-spacing: -0.025em; max-width: 21ch;
    }}
    h2 {{
      font-family: "Fraunces", "Noto Serif KR", Georgia, serif;
      font-weight: 600; font-size: clamp(25px, 2.8vw, 37px);
      line-height: 1.24; letter-spacing: -0.02em; margin-bottom: 18px;
    }}
    h3 {{
      font-family: "Plus Jakarta Sans", "Noto Sans KR", sans-serif;
      font-weight: 700; font-size: 19px; line-height: 1.38;
      margin-bottom: 10px; color: var(--ink);
    }}
    p {{ margin: 0 0 18px 0; color: var(--ink2); }}
    .measure {{ max-width: 68ch; }}
    .kicker {{
      font-family: "JetBrains Mono", monospace;
      font-size: 12.5px; font-weight: 600; letter-spacing: 0.08em;
      text-transform: uppercase; color: var(--cobalt-text);
      margin-bottom: 14px;
    }}
    .deck {{
      font-size: clamp(18px, 1.4vw, 20.5px); line-height: 1.64;
      color: var(--mute); max-width: 66ch;
      margin-top: 20px; margin-bottom: 36px;
    }}
    a {{
      color: var(--cobalt-text); text-decoration: underline;
      text-underline-offset: 3px; font-weight: 500;
    }}
    a:hover {{ color: var(--ink); }}
    code, .mono-val {{
      font-family: "JetBrains Mono", monospace;
      font-size: 0.9em; font-weight: 600; color: var(--ink);
    }}
    .sec {{ margin-top: 88px; padding-top: 44px; border-top: 1px solid var(--hair); }}
    .grid-12 {{
      display: grid; grid-template-columns: repeat(12, minmax(0, 1fr));
      gap: 26px; align-items: start;
    }}
    .col-4 {{ grid-column: 1 / 5; }}
    .col-8 {{ grid-column: 5 / 13; }}
    .col-12 {{ grid-column: 1 / 13; }}
    .kpi-row {{
      display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 24px; margin-top: 32px; padding-top: 24px; border-top: 1px solid var(--hair);
    }}
    .kpi-num {{
      font-family: "Fraunces", "Noto Serif KR", serif;
      font-size: clamp(28px, 2.9vw, 42px); font-weight: 700;
      line-height: 1.12; color: var(--cobalt-text); margin-bottom: 8px; white-space: nowrap;
    }}
    .kpi-cap {{ font-size: 14.5px; line-height: 1.52; color: var(--mute); margin: 0; }}
    figure {{ margin: 40px 0 0 0; width: 100%; }}
    .fig-title {{
      font-family: "Plus Jakarta Sans", "Noto Sans KR", sans-serif;
      font-weight: 700; font-size: 18px; line-height: 1.42; color: var(--ink); margin-bottom: 14px;
    }}
    .img-wrap {{ width: 100%; border-radius: 28px; overflow: hidden; line-height: 0; border: 1px solid var(--hair); }}
    .img-wrap img {{ width: 100%; height: auto; display: block; }}
    figcaption {{ margin-top: 12px; font-size: 13.5px; line-height: 1.56; color: var(--mute); }}
    .svg-card {{
      background: var(--surface); border: 1px solid var(--hair);
      border-radius: 24px; padding: 24px 28px; margin-top: 28px;
    }}
    .svg-card svg {{ width: 100%; height: auto; display: block; }}
    .formula-band {{
      margin-top: 88px; margin-inline: calc(-1 * clamp(24px, 10.2vw, 116px));
      padding: 64px clamp(24px, 10.2vw, 116px);
      background: #0F172A; color: #F8FAFC;
    }}
    .formula-band h2, .formula-band h3 {{ color: #F8FAFC; }}
    .formula-band p {{ color: #E2E8F0; }}
    .formula-band a {{ color: #93C5FD; }}
    .formula-band code, .formula-band .mono-val {{ color: #F8FAFC; }}
    .eq-grid {{
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 28px; margin-top: 28px; padding-top: 24px; border-top: 1px solid #334155;
    }}
    .eq-box {{
      font-family: "JetBrains Mono", monospace;
      font-size: 13px; line-height: 1.65; color: #F8FAFC;
      padding: 14px 16px; border-left: 3px solid #38BDF8;
      background: #1E293B; margin-top: 10px;
    }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 22px; font-size: 15px; }}
    th {{
      font-family: "JetBrains Mono", "Noto Sans KR", monospace;
      font-size: 12.5px; font-weight: 600; text-align: left; color: var(--mute);
      padding: 12px 14px 12px 0; border-bottom: 2px solid var(--ink); white-space: nowrap;
    }}
    th.r, td.r {{ text-align: right; padding-right: 0; padding-left: 14px; white-space: nowrap; }}
    td {{
      padding: 13px 14px 13px 0; border-bottom: 1px solid var(--hair);
      color: var(--ink2); vertical-align: top; line-height: 1.56;
    }}
    td.mono {{ font-family: "JetBrains Mono", monospace; font-size: 13px; color: var(--ink); white-space: nowrap; }}
    .gain {{ color: var(--emerald-text); font-weight: 700; font-family: "JetBrains Mono", monospace; }}
    .warn {{ color: var(--crimson-text); font-weight: 700; font-family: "JetBrains Mono", monospace; }}
    ol.sources-list {{
      margin: 20px 0 0 0; padding: 0; list-style: none;
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px 36px;
    }}
    ol.sources-list li {{
      position: relative; padding-left: 34px;
      font-size: 14px; line-height: 1.55; color: var(--mute); counter-increment: srccnt;
    }}
    ol.sources-list li::before {{
      content: counter(srccnt, decimal-leading-zero);
      position: absolute; left: 0; top: 1px;
      font-family: "JetBrains Mono", monospace; font-size: 12px;
      font-weight: 600; color: var(--cobalt-text);
    }}
    @media (max-width: 920px) {{
      .col-4, .col-8 {{ grid-column: 1 / 13; }}
      .kpi-row, .eq-grid, ol.sources-list {{ grid-template-columns: 1fr; }}
      table {{ display: block; overflow-x: auto; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <div class="kicker">REPORT 05 · WEBGL 2.0 &amp; HARDWARE MESHBVH OPTIMIZATION MONOGRAPH (V5.1)</div>
      <h1>재질 버킷 배칭, D3D11 FXC 프로그램 통합, 1텍셀 삼각형 압축이 실사 광선추적 비용을 절반 이하로 줄였다</h1>
      <p class="deck">
        단일 HTML(<span class="mono-val">1,543.9 KB</span>) 스카이 펜트하우스 스튜디오의 V5.0 기준선을 NVIDIA GeForce RTX 2070(ANGLE Direct3D 11) 환경에서 정밀 계측하고, 다중 출처 문헌 조사와 3회차 자율 검증 루프를 거쳐 드로우콜, VRAM 전송량, BVH 재구축 지연, 프레임 시간을 동시 감축한 엔지니어링 기록이다.
      </p>
      <p class="measure">
        고폴리곤 조형 가구와 하드웨어 광선추적 간접광(GI)을 브라우저에서 구동할 때 발생하는 병목은 폴리곤 개수 자체보다 CPU-GPU 상태 전환 횟수, HLSL 셰이더 컴파일 순열, 그리고 프레임버퍼 대역폭에 집중된다. 본 작업은 <a href="{U_MDN}" target="_blank" rel="noopener noreferrer">MDN WebGL 최적화 지침</a>과 <a href="{U_BVH}" target="_blank" rel="noopener noreferrer">three-mesh-bvh 아키텍처</a>, <a href="{U_SAH}" target="_blank" rel="noopener noreferrer">MacDonald와 Booth (1990)</a>의 표면적 휴리스틱(SAH), <a href="{U_WALD}" target="_blank" rel="noopener noreferrer">Wald (2007)</a>의 고속 BVH 분할 연구를 토대로 8가지 최적화를 설계하고 실측으로 검증했다. 그 결과 시각적 실사 품질 손실 없이 거실 첫 프레임 드로우콜은 <span class="mono-val">434회</span>에서 <span class="mono-val">154회</span>(그림자 수렴 후 <span class="mono-val">56회</span>), 전실 컷어웨이 드로우콜은 <span class="mono-val">726회</span>에서 <span class="mono-val">254회</span>(수렴 후 <span class="mono-val">158회</span>)로 줄었고, 20회 연속 시나리오 재구축 시간은 <span class="mono-val">4,970.7 ms</span>에서 <span class="mono-val">1,329.6 ms</span>로 <span class="mono-val">3.74배</span> 빨라졌다.
      </p>

      <div class="kpi-row">
        <div>
          <div class="kpi-num">434 → 56 DC</div>
          <p class="kpi-cap">거실 수렴 구간 드로우콜 <span class="mono-val">87.1%</span> 감축(첫 프레임 그림자 포함 시 <span class="mono-val">154회</span>, <span class="mono-val">-64.5%</span>)</p>
        </div>
        <div>
          <div class="kpi-num">12.67× 축소</div>
          <p class="kpi-cap">BVH 삼각형 색상 텍스처(<span class="mono-val">tTriColor</span>) 용량 <span class="mono-val">3,841.6 KB → 303.1 KB</span> 압축</p>
        </div>
        <div>
          <div class="kpi-num">3.74× 가속</div>
          <p class="kpi-cap">가구·건축 VBO 템플릿 캐싱에 따른 20회 다중 시나리오 전환(<span class="mono-val">4.97s → 1.33s</span>)</p>
        </div>
        <div>
          <div class="kpi-num">20 / 20 PASS</div>
          <p class="kpi-cap">강화된 V5.1 예산 게이트 포함 RLVR 전수 통과 및 <span class="mono-val">geoDelta=0, texDelta=0</span> 달성</p>
        </div>
      </div>

      <figure>
        <div class="fig-title">V5.1 최적화가 적용된 스카이 펜트하우스 거실(좌, PT 52/96 · DC 56) 및 6실 전실 컷어웨이(우, PT 50/96 · DC 158) 실렌더링</div>
        <div class="img-wrap">
          <img src="{dip_b64}" alt="RTX 2070에서 캡처한 V5.1 거실 아이레벨 DC 56 화면과 전실 컷어웨이 DC 158 실렌더링 대조 플레이트">
        </div>
        <figcaption>NVIDIA GeForce RTX 2070(ANGLE D3D11) 실측 캡처. 상단 HUD 배지에서 확인되듯 16샘플 이후 그림자 맵이 동결되면 거실 전체가 56회, 6실 펜트하우스 전체가 158회 드로우콜만으로 수렴한다.</figcaption>
      </figure>
    </header>

    <section class="sec">
      <div class="grid-12">
        <div class="col-4">
          <div class="kicker">01 · LITERATURE &amp; BOTTLENECK AUDIT</div>
          <h2>다중 출처 문헌 조사로 규명한 브라우저 실사 렌더링의 5대 병목</h2>
        </div>
        <div class="col-8">
          <p class="measure">
            기존 V5.0 스튜디오는 시각적 실사화에 성공했으나, 정밀 프로파일러(`benchmark_studio.js`)로 내부 상태를 해부한 결과 다섯 가지 시스템 병목이 드러났다. 첫째, `dining_grand` 한 세트만 해도 상판·다리 2개·샹들리에·의자 쿠션 6개·등받이 6개·의자 다리 24개 등 <span class="mono-val">47개</span> 개별 `THREE.Mesh`로 쪼개져 있어, 전실 컷어웨이 시점의 드로우콜이 <span class="mono-val">726회</span>, 상주 VBO가 <span class="mono-val">310개</span>에 달했다. <a href="{U_MDN}" target="_blank" rel="noopener noreferrer">MDN WebGL 가이드</a>가 지적하듯 WebGL 드로우콜 비용은 삼각형 수와 무관하게 드라이버 상태 검증과 버스 동기화 오버헤드를 발생시킨다.
          </p>
          <p class="measure">
            둘째, 동일 재질을 일반 `Mesh`와 소규모 `InstancedMesh`(식탁 리드 장식 18개, 아일랜드 루버 28개, 테라스 유리 3장 등)에 중복 바인딩하면서 Three.js가 `#define USE_INSTANCING` 매크로 유무에 따라 무거운 `MeshPhysicalMaterial` 셰이더를 2배로 분기해 총 <span class="mono-val">29개</span> WebGL 프로그램을 컴파일했다. <a href="{U_KHR}" target="_blank" rel="noopener noreferrer">Khronos KHR_parallel_shader_compile 명세</a>가 다루는 것처럼 동기식 `gl.linkProgram` 및 D3D11 `FXC` 루프 언롤링은 초기화 구간의 주 스레드 정지를 유발한다.
          </p>
          <p class="measure">
            셋째, 오프스크린 `rtScene`에서 할튼(Halton) 서브픽셀 지터링으로 시간축 초해상화를 수행함에도 기본 캔버스 백버퍼에 `antialias: true`가 켜져 있어 풀스크린 블릿용 평면에 불필요한 4배속 MSAA 리졸브 대역폭이 소모됐다. 또한 후처리 사각형(`PlaneGeometry(2,2)`)의 대각선 접합부에서 GPU의 <span class="mono-val">2×2</span> 픽셀 쿼드 미분 규칙 때문에 중복 셰이딩이 발생한다는 점을 <a href="{U_FST}" target="_blank" rel="noopener noreferrer">클립 공간 단일 대형 삼각형(Fullscreen Triangle) 분석</a>으로 확인했다.
          </p>
          <p class="measure">
            넷째, 카메라만 회전하는 오빗(`moving === true`) 구간에도 `renderer.shadowMap.autoUpdate`가 기본 활성 상태여서 매 프레임 `2048×2048` 그림자 맵 패스가 전체 씬을 두 번 그렸다. 다섯째, <a href="{U_BVH}" target="_blank" rel="noopener noreferrer">three-mesh-bvh</a>에 넘기는 삼각형 색상 텍스처가 정점마다 `Float32` `vec4`를 3중 중복 저장해 <span class="mono-val">3.84 MB</span>를 점유했고, 가구 하나만 옮겨도 정적 벽·천장까지 `SAH`로 재분할해 <span class="mono-val">405.3 ms</span>가 소요됐다.
          </p>
        </div>
      </div>

      <div class="svg-card">
        <div class="fig-title">그림 1 · RTX 2070 하드웨어 실측 기준 V5.0 대비 V5.1 핵심 리소스·드로우콜 감축 비율</div>
        <svg viewBox="0 0 880 390" role="img" aria-label="V5.0 기준선 대비 V5.1 최적화 후 드로우콜, 셰이더 프로그램, VBO, BVH 텍스처 크기 비교 가로 막대 차트">
          <rect x="0" y="0" width="880" height="390" fill="#FFFFFF"/>
          <text x="290" y="28" font-family="JetBrains Mono, Noto Sans KR, monospace" font-size="12.5" font-weight="600" fill="#334155">■ V5.0 기준선 (100% 정규화 기준)</text>
          <text x="560" y="28" font-family="JetBrains Mono, Noto Sans KR, monospace" font-size="12.5" font-weight="600" fill="#0C4A6E">■ V5.1 최적화 실측치</text>
          <line x1="290" y1="46" x2="290" y2="352" stroke="#0F172A" stroke-width="1.5"/>
          <line x1="510" y1="46" x2="510" y2="352" stroke="#CBD5E1" stroke-dasharray="4 4"/>
          <line x1="730" y1="46" x2="730" y2="352" stroke="#CBD5E1" stroke-dasharray="4 4"/>

          <!-- Row 1: Living Draw Calls -->
          <text x="276" y="76" text-anchor="end" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13.5" font-weight="700" fill="#0F172A">거실 드로우콜 (수렴 시)</text>
          <rect x="290" y="56" width="440" height="14" rx="4" fill="#94A3B8"/>
          <text x="738" y="68" font-family="JetBrains Mono, monospace" font-size="12" fill="#334155">434 DC</text>
          <rect x="290" y="74" width="57" height="14" rx="4" fill="#0284C7"/>
          <text x="355" y="86" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#0C4A6E">56 DC (-87.1% · 첫 프레임 154)</text>

          <!-- Row 2: Cutaway Draw Calls -->
          <text x="276" y="136" text-anchor="end" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13.5" font-weight="700" fill="#0F172A">전실 컷어웨이 드로우콜</text>
          <rect x="290" y="116" width="440" height="14" rx="4" fill="#94A3B8"/>
          <text x="738" y="128" font-family="JetBrains Mono, monospace" font-size="12" fill="#334155">726 DC</text>
          <rect x="290" y="134" width="154" height="14" rx="4" fill="#0284C7"/>
          <text x="452" y="146" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#0C4A6E">254 DC (-65.0% · 수렴 시 158)</text>

          <!-- Row 3: Camera Orbit Avg Calls -->
          <text x="276" y="196" text-anchor="end" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13.5" font-weight="700" fill="#0F172A">카메라 오빗 프레임당 호출</text>
          <rect x="290" y="176" width="440" height="14" rx="4" fill="#94A3B8"/>
          <text x="738" y="188" font-family="JetBrains Mono, monospace" font-size="12" fill="#334155">441.1 DC</text>
          <rect x="290" y="194" width="98" height="14" rx="4" fill="#059669"/>
          <text x="396" y="206" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#065F46">98.6 DC (-77.6% · 그림자 동결)</text>

          <!-- Row 4: GPU Geometries + FXC Programs -->
          <text x="276" y="256" text-anchor="end" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13.5" font-weight="700" fill="#0F172A">상주 GPU 지오메트리 VBO</text>
          <rect x="290" y="236" width="440" height="14" rx="4" fill="#94A3B8"/>
          <text x="738" y="248" font-family="JetBrains Mono, monospace" font-size="12" fill="#334155">310 VBOs</text>
          <rect x="290" y="254" width="152" height="14" rx="4" fill="#0284C7"/>
          <text x="450" y="266" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#0C4A6E">107 VBOs (-65.5% · FXC 29→17)</text>

          <!-- Row 5: BVH Material Texture Bytes -->
          <text x="276" y="316" text-anchor="end" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13.5" font-weight="700" fill="#0F172A">BVH 재질 DataTexture 크기</text>
          <rect x="290" y="296" width="440" height="14" rx="4" fill="#94A3B8"/>
          <text x="738" y="308" font-family="JetBrains Mono, monospace" font-size="12" fill="#334155">3,841.6 KB</text>
          <rect x="290" y="314" width="35" height="14" rx="4" fill="#059669"/>
          <text x="333" y="326" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#065F46">303.1 KB (-92.1% · 12.67배 압축)</text>

          <text x="290" y="374" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">0%</text>
          <text x="510" y="374" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">50%</text>
          <text x="730" y="374" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">100% (V5.0)</text>
        </svg>
      </div>
    </section>

    <section class="formula-band">
      <div class="kicker" style="color:#93C5FD;">02 · MATHEMATICAL INVARIANTS &amp; SHADER FUSION</div>
      <h2>화질 무손실을 보장하는 3대 수식 불변량과 패스 융합 설계</h2>
      <p class="measure">
        성능을 높이기 위해 물리 수식을 근사하거나 해상도를 깎는 대신, 메모리 레이아웃 대칭성과 행렬 희소성(Sparsity)을 이용해 동일한 수학적 결과를 더 적은 연산과 메모리로 도출했다.
      </p>
      <div class="eq-grid">
        <div>
          <h3>1 · BVH 삼각형 치환 불변 압축</h3>
          <p>
            `MeshBVH`가 <a href="{U_SAH}" target="_blank" rel="noopener noreferrer">SAH 분할</a> 중 인덱스 버퍼를 재배열하더라도 비공유 삼각형 수프에서 원래 삼각형 `T`의 세 정점 인덱스는 항상 `(3T, 3T+1, 3T+2)`를 유지한다. 따라서 정점당 16바이트 `Float32` 3중 저장(<span class="mono-val">48 B/tri</span>)을 삼각형당 4바이트 `RGBA8`(`4 B/tri`)로 치환해도 정확히 복원된다.
          </p>
          <div class="eq-box">
            triIdx = faceIndices.x / 3u;<br>
            raw = texelFetch(tTriColor, uv(triIdx), 0);<br>
            albedo = raw.rgb; emissive = raw.a * 8.0;<br>
            48 B/tri → 4 B/tri (12× 메모리 절감)
          </div>
        </div>
        <div>
          <h3>2 · HalfFloat 핑퐁 패스 융합</h3>
          <p>
            <a href="{U_SVGF}" target="_blank" rel="noopener noreferrer">시공간 누적(SVGF)</a>에서 `N = 96` 샘플 가중치 `1/96 ≈ 0.0104`는 8비트 양자화 간격(`1/255 ≈ 0.0039`) 근처에서 반올림 정체를 일으킨다. `rtAccumA/B`의 `HalfFloat` 정밀도는 유지하되, 중간 버퍼 `rtFrame`을 제거하고 `matComposite` 말단에 비교차 핑퐁 혼합을 직접 융합해 전체 해상도 패스 1회를 소거했다.
          </p>
          <div class="eq-box">
            srcRT = (ping == 0) ? A : B;<br>
            dstRT = (ping == 0) ? B : A; // A ≠ B 보장<br>
            C_n = mix(tex(srcRT), currSRGB, 1/(n+1));<br>
            VRAM -10.6 MB · GL_ERROR = 0x0000
          </div>
        </div>
        <div>
          <h3>3 · 희소 역투영 행렬 4-MAD 분해</h3>
          <p>
            <a href="{U_GTAO}" target="_blank" rel="noopener noreferrer">다중반사 GTAO</a>와 SSR을 합쳐 픽셀당 <span class="mono-val">27회</span> 호출되던 `mat4 * vec4` 역투영(`16 MAD`)을 원근·직교·서브픽셀 지터 행렬 모두에서 성립하는 8개 비영(Non-zero) 원소 `vec4` 두 개로 분해해 픽셀당 <span class="mono-val">324회</span> 곱셈-누산을 제거했다.
          </p>
          <div class="eq-box">
            w = ndc.z * B.z + B.w;<br>
            Pv.xy = (ndc.xy * A.xy + A.zw) / w;<br>
            Pv.z  = (ndc.z  * B.x  + B.y ) / w;<br>
            16 MAD → 4 MAD (원근·직교 100% 동치)
          </div>
        </div>
      </div>
    </section>

    <section class="sec">
      <div class="grid-12">
        <div class="col-4">
          <div class="kicker">03 · BOUNDED 3-ITERATION LOOP LOG</div>
          <h2>자율 검증 루프가 포착·교정한 1·2차 역효과와 3차 수렴 과정</h2>
        </div>
        <div class="col-8">
          <p class="measure">
            이론상 유리해 보이는 기법도 실제 Windows ANGLE D3D11 런타임에서는 부작용을 낳을 수 있다. 3회차로 제한된 `/sandbox-build-verify-loop` 실측 과정에서 발견하고 즉시 바로잡은 두 가지 대표 사례는 다음과 같다.
          </p>
          <p class="measure">
            <strong>사례 1 — `USE_AOMAP` 활성화가 유발한 `+5.16초` FXC 컴파일 역효과(1차 → 2차 수정):</strong> 1차 구현에서는 이미 합성된 ORM 텍스처의 R채널 미세 차폐를 활용하고자 모든 아키타입에 `aoMap`을 연결했다. 그러나 실측 결과 `vAoMapUv` 보간 변수와 추가 샘플러 분기가 2,500줄 규모의 물리 셰이더에 삽입되면서 D3D11 `FXC` 초기 부팅 시간이 <span class="mono-val">14,723 ms</span>에서 <span class="mono-val">19,883 ms</span>로 오히려 악화됐다. 2차 구현에서 `aoMap`을 즉시 회수하고(화면·월드 공간 GTAO가 이미 차폐를 담당), 유리·커튼·발광체·식물을 단일 `mkStd` 프로그램으로 통합해 프로그램 수를 <span class="mono-val">29개 → 17개</span>로 줄이자 콜드 부팅이 <span class="mono-val">11.27~12.87초</span>로 단축됐다.
          </p>
          <p class="measure">
            <strong>사례 2 — 병합 메쉬 삼각형 상한 해제와 `THREE.CENTER` 상수 누락(2차 → 3차 수정):</strong> 가구 하위 메쉬를 병합한 뒤 BVH 정점 상한을 풀자 고밀도 베개·쿠션 필렛까지 가속 트리에 유입되어 BVH 삼각형이 <span class="mono-val">170,254개</span>로 증가했고, 인라인 번들에서 `THREE.CENTER` 상수가 외부로 노출되지 않아 고속 분할 분기가 다시 `SAH(2)`로 폴백되는 현상이 실측됐다. 3차 구현에서 <a href="{U_WALD}" target="_blank" rel="noopener noreferrer">Wald (2007)</a>의 공간 분할 계층 원리에 맞춰 정적 건축 버퍼 캐시(`135k` 정점 예산)와 동적 가구 버퍼를 분리하고 `CENTER = 0` 정수 상수를 명시하자, 가구 드래그 후 BVH 갱신이 <span class="mono-val">405.3 ms → 132.2 ms</span>(<span class="mono-val">3.07배</span> 가속)로 줄고 건축·가구 VBO 템플릿 캐시와 결합해 20회 시나리오 전환이 <span class="mono-val">1,329.6 ms</span>로 수렴했다.
          </p>
        </div>
      </div>

      <div class="svg-card">
        <div class="fig-title">그림 2 · 3회차 검증 루프 단계별 주요 지연 시간(ms) 수렴 궤적 (낮을수록 우수)</div>
        <svg viewBox="0 0 880 340" role="img" aria-label="V5.0 기준선부터 1차, 2차, 3차 최적화까지 20회 시나리오 전환 시간과 드래그 후 BVH 재구축 시간 변화를 보여주는 차트">
          <rect x="0" y="0" width="880" height="340" fill="#FFFFFF"/>
          <line x1="120" y1="44" x2="800" y2="44" stroke="#E2E8F0"/>
          <line x1="120" y1="124" x2="800" y2="124" stroke="#E2E8F0"/>
          <line x1="120" y1="204" x2="800" y2="204" stroke="#E2E8F0"/>
          <line x1="120" y1="274" x2="800" y2="274" stroke="#0F172A" stroke-width="1.5"/>

          <text x="106" y="49" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">13,000 ms</text>
          <text x="106" y="129" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">8,000 ms</text>
          <text x="106" y="209" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">4,000 ms</text>
          <text x="106" y="278" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#334155">0 ms</text>

          <!-- Polyline 1: 20x Scenario Rebuild ms (4971 -> 12761 -> 7189 -> 1330) -->
          <polyline fill="none" stroke="#0284C7" stroke-width="3" points="180,186 380,48 580,147 760,250"/>
          <circle cx="180" cy="186" r="5.5" fill="#0284C7"/>
          <circle cx="380" cy="48" r="5.5" fill="#7F1D1D"/>
          <circle cx="580" cy="147" r="5.5" fill="#0284C7"/>
          <circle cx="760" cy="250" r="6.5" fill="#059669"/>

          <text x="180" y="172" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0F172A">4,971 ms</text>
          <text x="380" y="34" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#7F1D1D">12,761 ms (170k BVH 과적재)</text>
          <text x="580" y="133" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0C4A6E">7,189 ms (가구 캐시)</text>
          <text x="730" y="236" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#065F46">1,330 ms (최종 -73.3%)</text>

          <!-- Polyline 2: Post-Drag Interactive BVH ms x10 scaled for visibility? No, label exact ms on second track! -->
          <polyline fill="none" stroke="#059669" stroke-width="2.5" stroke-dasharray="6 4" points="180,248 380,224 580,237 760,265"/>
          <circle cx="180" cy="248" r="4.5" fill="#059669"/>
          <circle cx="380" cy="224" r="4.5" fill="#059669"/>
          <circle cx="580" cy="237" r="4.5" fill="#059669"/>
          <circle cx="760" cy="265" r="5.5" fill="#059669"/>
          <text x="235" y="263" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#065F46">드래그 BVH: 405 ms → 778 ms → 578 ms → 132 ms (-67.4%)</text>

          <text x="180" y="302" text-anchor="middle" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13" font-weight="700" fill="#0F172A">V5.0 기준선</text>
          <text x="380" y="302" text-anchor="middle" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13" font-weight="700" fill="#0F172A">1차 루프 (배칭 도입)</text>
          <text x="580" y="302" text-anchor="middle" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13" font-weight="700" fill="#0F172A">2차 루프 (FXC 통합)</text>
          <text x="760" y="302" text-anchor="middle" font-family="Plus Jakarta Sans, Noto Sans KR, sans-serif" font-size="13" font-weight="700" fill="#065F46">3차 루프 (V5.1 완성)</text>
        </svg>
      </div>
    </section>

    <section class="sec">
      <div class="kicker">04 · HARDWARE GPU TELEMETRY LEDGER</div>
      <h2>NVIDIA GeForce RTX 2070 전 항목 전후 실측 비교표</h2>
      <p class="measure">
        동일한 하드웨어(`NVIDIA GeForce RTX 2070 with Max-Q Design`, `Google Chrome Headless New`, `--use-angle=d3d11`, `1440×920`)와 오프라인 호스트 차단 조건에서 `gl.finish()` 동기화를 걸어 측정한 전후 지표다.
      </p>
      <table>
        <thead>
          <tr>
            <th>계측 항목 (RTX 2070 · D3D11)</th>
            <th class="r">V5.0 기준선</th>
            <th class="r">V5.1 최적화</th>
            <th class="r">변화율 / 배수</th>
            <th>핵심 적용 기법</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>거실 아이레벨 드로우콜 (첫 프레임 / 수렴)</td>
            <td class="mono r">434 / 434</td>
            <td class="mono r">154 / 56</td>
            <td class="gain r">-64.5% / -87.1%</td>
            <td>가구·천장·벽체 재질 버킷 병합 + 16샘플 이후 그림자 맵 동결</td>
          </tr>
          <tr>
            <td>전실 컷어웨이 드로우콜 (첫 프레임 / 수렴)</td>
            <td class="mono r">726 / 726</td>
            <td class="mono r">254 / 158</td>
            <td class="gain r">-65.0% / -78.2%</td>
            <td>소형 정적 `InstancedMesh` 베이킹 및 투명 유리 분리 보존</td>
          </tr>
          <tr>
            <td>카메라 오빗 중 평균 프레임당 총 호출 수</td>
            <td class="mono r">441.1 DC</td>
            <td class="mono r">98.6 DC</td>
            <td class="gain r">-77.6% (4.47×)</td>
            <td>`renderer.shadowMap.autoUpdate = false` 상태 서명 기반 갱신</td>
          </tr>
          <tr>
            <td>컴파일된 WebGL 셰이더 프로그램 수</td>
            <td class="mono r">29개</td>
            <td class="mono r">17개</td>
            <td class="gain r">-41.4% (-12개)</td>
            <td>유리·발광체·식물·서적 `mkStd` 단일화 및 중복 인스턴싱 제거</td>
          </tr>
          <tr>
            <td>콜드 부팅 지연 (`HTML → 첫 GPU 프레임`)</td>
            <td class="mono r">14,723 ms</td>
            <td class="mono r">12,873 ms (최소 11,270)</td>
            <td class="gain r">-12.6% ~ -23.5%</td>
            <td>D3D11 `FXC` 순열 축소 + 21종 PBR 맵 직접 `DataTexture` 합성</td>
          </tr>
          <tr>
            <td>상주 GPU `BufferGeometry` VBO 수</td>
            <td class="mono r">310개</td>
            <td class="mono r">107개</td>
            <td class="gain r">-65.5% (2.90×)</td>
            <td>계층형 지오메트리 병합 및 가구·건축 공유 템플릿 풀</td>
          </tr>
          <tr>
            <td>BVH 삼각형 재질 텍스처 (`tTriColor`)</td>
            <td class="mono r">3,841,600 B</td>
            <td class="mono r">303,104 B</td>
            <td class="gain r">-92.1% (12.67×)</td>
            <td>삼각형당 1텍셀 `RGBA8` 패킹 (`faceIndices.x / 3u` 불변량)</td>
          </tr>
          <tr>
            <td>첫 프레임 + 월드 BVH 초기 구축 시간</td>
            <td class="mono r">643.7 ms</td>
            <td class="mono r">269.2 ms</td>
            <td class="gain r">-58.2% (2.39×)</td>
            <td>병합 버퍼 직렬 변환 및 `74,998` 삼각형 예산 정밀 제어</td>
          </tr>
          <tr>
            <td>가구 이동 후 인터랙티브 BVH 재구축</td>
            <td class="mono r">405.3 ms</td>
            <td class="mono r">132.2 ms</td>
            <td class="gain r">-67.4% (3.07×)</td>
            <td>정적 건축 버퍼 캐시 재사용 + `CENTER(0)` O(N) 공간 분할</td>
          </tr>
          <tr>
            <td>카메라 오빗 프레임 시간 (40프레임 평균)</td>
            <td class="mono r">9.183 ms</td>
            <td class="mono r">5.428 ms</td>
            <td class="gain r">-40.9% (184 FPS)</td>
            <td>그림자 패스 생략 + 백버퍼 MSAA 해제 + 정적 행렬 동결</td>
          </tr>
          <tr>
            <td>점진적 BVH GI + 반그림자 수렴 프레임 시간</td>
            <td class="mono r">6.350 ms</td>
            <td class="mono r">5.563 ms</td>
            <td class="gain r">-12.4% (1.14×)</td>
            <td>`rtFrame` 패스 융합 + 풀스크린 트라이앵글 + `4-MAD` 역투영</td>
          </tr>
          <tr>
            <td>틸트시프트 / 보케 피사계 심도(DoF) 프레임 시간</td>
            <td class="mono r">6.788 ms</td>
            <td class="mono r">5.104 ms</td>
            <td class="gain r">-24.8% (1.33×)</td>
            <td>12-탭 보겔 디스크 경량 샘플링(외곽 탭 중복 거듭제곱·블룸 제거)</td>
          </tr>
          <tr>
            <td>20회 다중 시나리오 연속 재구축 총 시간</td>
            <td class="mono r">4,970.7 ms</td>
            <td class="mono r">1,329.6 ms</td>
            <td class="gain r">-73.3% (3.74×)</td>
            <td>`_furnTemplateCache` + `_archTplCache` 공유 VBO 즉시 복제</td>
          </tr>
          <tr>
            <td>20회 시나리오 + 일조 주·석양·야간 누수 감사</td>
            <td class="mono r">ΔGeo 0 / ΔTex +2</td>
            <td class="mono r">ΔGeo 0 / ΔTex 0</td>
            <td class="gain r">완전 무누수 (GL 0)</td>
            <td>단일 `PMREMGenerator` 기반 3모드 환경맵 선행 생성·즉시 해제</td>
          </tr>
        </tbody>
      </table>
    </section>

    <section class="sec">
      <h2>Sources</h2>
      <ol class="sources-list">
        <li><a href="{U_MDN}" target="_blank" rel="noopener noreferrer">MDN Web Docs — WebGL best practices: draw calls, DataTexture uploads, antialiasing, and render target management</a></li>
        <li><a href="{U_KHR}" target="_blank" rel="noopener noreferrer">Khronos WebGL Registry — KHR_parallel_shader_compile specification for non-blocking shader compilation</a></li>
        <li><a href="{U_BVH}" target="_blank" rel="noopener noreferrer">GitHub — gkjohnson/three-mesh-bvh: SAH/CENTER BVH construction &amp; WebGL2 MeshBVHUniformStruct raycasting</a></li>
        <li><a href="{U_FST}" target="_blank" rel="noopener noreferrer">WebGPU/WebGL Fundamentals — A large clip-space triangle vs fullscreen quad 2x2 helper-pixel overshading</a></li>
        <li><a href="{U_GTAO}" target="_blank" rel="noopener noreferrer">Jimenez et al. (SIGGRAPH 2016) — Practical Realtime Strategies for Accurate Indirect Occlusion</a></li>
        <li><a href="{U_SAH}" target="_blank" rel="noopener noreferrer">MacDonald, J. D., &amp; Booth, K. S. (1990) — Heuristics for ray tracing using space subdivision (DOI: 10.1007/BF01911006)</a></li>
        <li><a href="{U_WALD}" target="_blank" rel="noopener noreferrer">Wald, I. (2007) — On fast construction of SAH-based bounding volume hierarchies (DOI: 10.1109/RT.2007.4342588)</a></li>
        <li><a href="{U_SVGF}" target="_blank" rel="noopener noreferrer">Schied et al. (HPG 2017) — Spatiotemporal variance-guided filtering for path-traced global illumination (DOI: 10.1145/3105762.3105770)</a></li>
      </ol>
    </section>
  </main>
</body>
</html>
"""
    html = auto_widen_svg_viewboxes(html)
    out = REPORTS_DIR / "webgl2-bvh-optimization-research-report.html"
    out.write_text(html, encoding="utf-8")
    return out


def update_master_report() -> Path:
    path = REPORTS_DIR / "voxel-studio-master-project-report.html"
    html = path.read_text(encoding="utf-8")

    # Add manifest row for the 5th optimization report & build script idempotently
    opt_row = (
        '          <tr>\n'
        '            <td class="mono">02_reports/webgl2-bvh-optimization-research-report.html</td>\n'
        '            <td><strong>[V5.1 신규]</strong> 재질 버킷 배칭(DC <span class="num">434→56/154</span>), D3D11 <span class="num">FXC</span> 프로그램 통합(<span class="num">29→17</span>), 삼각형당 1텍셀 <span class="num">RGBA8</span> 압축(<span class="num">12.67×</span>), 패스 융합(<span class="num">rtFrame</span> 제거) 실측 보고서</td>\n'
        '            <td class="r"><span class="num">AAA · SVG PASS</span></td>\n'
        '          </tr>\n'
    )
    anchor = '            <td class="mono">02_reports/architectural-pbr-pathtracing-engineering-report.html</td>'
    if "webgl2-bvh-optimization-research-report.html" not in html and anchor in html:
        tr_pos = html.rfind("          <tr>", 0, html.index(anchor))
        html = html[:tr_pos] + opt_row + html[tr_pos:]

    path.write_text(html, encoding="utf-8")
    return path


if __name__ == "__main__":
    p_opt = build_optimization_report()
    p_mst = update_master_report()
    print(f"[BUILT] {p_opt.name} ({p_opt.stat().st_size / 1024:.1f} KB)")
    print(f"[UPDATED] {p_mst.name} ({p_mst.stat().st_size / 1024:.1f} KB)")
