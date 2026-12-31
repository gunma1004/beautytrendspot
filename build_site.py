import html
import json
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import quote, unquote

BASE_DIR = "beautytrendspot_rebuild"
DOMAIN = "https://beautytrendspot.com"
TODAY = "2026-12-31"
BRAND = "뷰티트렌드스팟"
DISCLAIMER = "뷰티트렌드스팟 (beautytrendspot.com) · 본 콘텐츠는 일반적인 뷰티·케어 정보이며 의료 진단을 대신하지 않습니다."

os.makedirs(os.path.join(BASE_DIR, "images"), exist_ok=True)
for asset in ("style.css", "script.js"):
  if os.path.exists(asset):
    shutil.copy2(asset, os.path.join(BASE_DIR, asset))

# favicon.svg가 없으면 기본 벡터 파일 생성
favicon_path = os.path.join(BASE_DIR, "images", "favicon.svg")
if not os.path.exists(favicon_path):
  with open(favicon_path, "w", encoding="utf-8") as f:
    f.write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img"'
        ' aria-label="뷰티트렌드스팟">\n  <rect width="64" height="64" rx="16"'
        ' fill="#7a4f38"/>\n  <circle cx="32" cy="32" r="22" fill="none"'
        ' stroke="#faf8f5" stroke-width="1.6" opacity="0.5"/>\n  <path d="M32'
        " 16 C32 16 20 30 20 38 A12 12 0 0 0 44 38 C44 30 32 16 32 16 Z\""
        ' fill="#faf8f5" opacity="0.94"/>\n  <path d="M27.5 39 C27.5 42 29.5'
        ' 44.5 32.5 44.5" fill="none" stroke="#7a4f38" stroke-width="2"'
        ' stroke-linecap="round"/>\n</svg>\n'
    )

with open("guides_part1.json", "r", encoding="utf-8") as f:
  guides1 = json.load(f)
with open("guides_part2.json", "r", encoding="utf-8") as f:
  guides2 = json.load(f)
ALL_GUIDES = guides1 + guides2
GUIDE_MAP = {g["slug"]: g for g in ALL_GUIDES}


def enc_path(path):
  if path in ("", "/"):
    return "/"
  parts = [p for p in path.strip("/").split("/") if p]
  return "/" + "/".join(quote(p, safe="-_.~") for p in parts) + "/"


def abs_url(path):
  return DOMAIN + enc_path(path)


def write_file(rel_path, content):
  full = os.path.join(BASE_DIR, rel_path)
  os.makedirs(os.path.dirname(full), exist_ok=True)
  with open(full, "w", encoding="utf-8") as f:
    f.write(content)


def render_head(
    title,
    desc,
    path,
    og_img="og-image.jpg",
    schema_graph=None,
    noindex=False,
    og_type="website",
):
  canon = abs_url(path)
  robots = (
      "noindex, follow"
      if noindex
      else "index, follow, max-image-preview:large, max-snippet:-1"
  )
  schema_tag = ""
  if schema_graph:
    schema_json = json.dumps(
        {"@context": "https://schema.org", "@graph": schema_graph},
        ensure_ascii=False,
        separators=(",", ":"),
    )
    schema_tag = '\n  <script type="application/ld+json">' + schema_json + "</script>"
  canon_tag = "" if noindex else '\n  <link rel="canonical" href="' + html.escape(canon) + '">'
  return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="robots" content="{robots}">{canon_tag}
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{html.escape(canon)}">
  <meta property="og:image" content="{DOMAIN}/images/{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(title)}">
  <meta name="twitter:description" content="{html.escape(desc)}">
  <meta name="twitter:image" content="{DOMAIN}/images/{og_img}">
  <meta name="theme-color" content="#7a4f38">
  <link rel="icon" type="image/svg+xml" href="/images/favicon.svg">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;700&display=swap">
  <link rel="stylesheet" href="/style.css">{schema_tag}
</head>"""


def render_header(active=""):
  items = [
      ("skincare", "/skincare/", "스킨케어"),
      ("ingredients", "/ingredients/", "성분 조합"),
      ("bodycare", "/bodycare/", "바디·두피"),
      ("guides", "/#skin-guides", "시술 가이드"),
      ("therapy", "/therapy/", "홈타이·테라피"),
      ("about", "/about/", "운영 기준"),
  ]
  links = []
  for key, href, label in items:
    aria = ' aria-current="page"' if key == active else ""
    links.append(f'<a href="{href}"{aria}>{label}</a>')
  nav_html = "\n        ".join(links)
  return f"""<a class="skip-link" href="#main-content">본문 바로가기</a>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/" aria-label="뷰티트렌드스팟 홈">
        <span class="brand-ko">{BRAND}</span>
        <span class="brand-en">Beauty Note</span>
      </a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="primary-nav" aria-label="메뉴 열기">메뉴</button>
      <nav class="site-nav" id="primary-nav" aria-label="주요 메뉴">
        {nav_html}
      </nav>
    </div>
  </header>"""


def render_footer():
  return f"""<footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <div>
          <strong style="color:var(--ink);font-family:var(--font-serif);font-size:1.02rem;">{BRAND}</strong>
          <div style="margin-top:4px;">계절별 스킨케어 · 성분 기준 · 바디·두피 · 홈타이·테라피 노트</div>
        </div>
        <div class="footer-links">
          <a href="/skincare/">스킨케어</a>
          <a href="/ingredients/">성분 조합</a>
          <a href="/bodycare/">바디·두피</a>
          <a href="/therapy/">홈타이·테라피</a>
          <a href="/about/">운영·편집 기준</a>
          <a href="/sitemap.xml">사이트맵</a>
        </div>
      </div>
      <p class="footer-copy">{DISCLAIMER}<br>© 2026 {BRAND}. All rights reserved. · 최종 업데이트: {TODAY}</p>
    </div>
  </footer>
  <script src="/script.js" defer></script>"""


def wrap_page(head, active, main_html, progress=False):
  prog = '<div class="read-progress" aria-hidden="true"></div>\n  ' if progress else ""
  return f"""{head}
<body>
  {prog}{render_header(active)}
  <main id="main-content">
{main_html}
  </main>
  {render_footer()}
</body>
</html>
"""


def breadcrumb_schema(trail):
  return {
      "@type": "BreadcrumbList",
      "itemListElement": [
          {
              "@type": "ListItem",
              "position": i + 1,
              "name": n,
              "item": abs_url(p),
          }
          for i, (n, p) in enumerate(trail)
      ],
  }


def org_website_graph():
  return [
      {
          "@type": "Organization",
          "@id": f"{DOMAIN}/#organization",
          "name": BRAND,
          "url": f"{DOMAIN}/",
          "logo": f"{DOMAIN}/images/favicon.svg",
          "description": "계절별 스킨케어 루틴, 화장품 성분 조합, 바디·두피 관리, 피부 시술·관리 정보 및 수도권 홈타이·테라피 안내를 정리하는 뷰티 노트",
      },
      {
          "@type": "WebSite",
          "@id": f"{DOMAIN}/#website",
          "url": f"{DOMAIN}/",
          "name": BRAND,
          "inLanguage": "ko-KR",
          "publisher": {"@id": f"{DOMAIN}/#organization"},
      },
  ]


SITEMAP_URLS = []


def register_url(path, priority="0.8"):
  SITEMAP_URLS.append((abs_url(path), priority))


# 1. 메인 (index.html — 출장마사지 키워드 미포함)
home_guide_cards = []
for g in ALL_GUIDES:
  home_guide_cards.append(
      f'        <a class="guide-card" href="/{g["slug"]}/" data-category="{g["category"]}">\n'
      f'          <span class="badge">{g["category_label"]}</span>\n'
      f'          <h3>{html.escape(g["short_title"])}</h3>\n'
      f'          <p>{html.escape(g["description"])}</p>\n'
      '          <div class="guide-meta">\n'
      f'            <span>읽는 시간 약 {g["read_time"]}</span>\n'
      "            <strong>가이드 보기 →</strong>\n"
      "          </div>\n"
      "        </a>"
  )

home_schema = org_website_graph() + [{
    "@type": "ItemList",
    "name": "뷰티트렌드스팟 피부 시술·관리 가이드 10편",
    "itemListElement": [
        {
            "@type": "ListItem",
            "position": i + 1,
            "name": g["short_title"],
            "url": abs_url("/" + g["slug"] + "/"),
        }
        for i, g in enumerate(ALL_GUIDES)
    ],
}]

guide_cards_joined = "\n".join(home_guide_cards)
home_main = f"""    <section class="hero">
      <div class="container hero-grid">
        <div>
          <span class="kicker">Beauty &amp; Care Editorial</span>
          <h1>유행보다 기준 먼저,<br>덜어내는 피부 관리 노트</h1>
          <p class="hero-lead">계절별 스킨케어 루틴과 성분 조합 원칙부터 리쥬란·잡티·과색소침착·여드름·모공·진정팩 가이드 10편, 수도권 홈타이·테라피 휴식 정보까지 한곳에 차분히 정리했습니다.</p>
          <div class="hero-actions">
            <a class="btn btn-primary" href="#skin-guides">시술·관리 가이드 10편 보기</a>
            <a class="btn btn-ghost" href="/skincare/">스킨케어 루틴 시작하기</a>
          </div>
        </div>
        <div class="hero-media">
          <img src="/images/hero-beauty.webp" width="1600" height="900" alt="뷰티트렌드스팟 에디토리얼 메인 배너">
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">Core Topics</span>
            <h2>핵심 편집 카테고리</h2>
            <p>단계만 늘리기보다 현재 피부 상태에 맞는 최소 기준부터 점검해 보세요.</p>
          </div>
        </div>
        <div class="pillar-grid">
          <a class="pillar-card" href="/skincare/">
            <span class="pillar-num">01</span>
            <h3>스킨케어 루틴</h3>
            <p>계절·피부 타입별로 3~4단계에 맞춰 덜어내고 채우는 아침·저녁 기본 기준.</p>
            <span class="pillar-link">자세히 보기 →</span>
          </a>
          <a class="pillar-card" href="/ingredients/">
            <span class="pillar-num">02</span>
            <h3>성분 조합</h3>
            <p>레티놀·비타민C·나이아신아마이드·BHA 등 함께 쓰면 좋은 조합과 분리할 조합.</p>
            <span class="pillar-link">자세히 보기 →</span>
          </a>
          <a class="pillar-card" href="/bodycare/">
            <span class="pillar-num">03</span>
            <h3>바디·두피</h3>
            <p>샤워 직후 3분 보습 타이밍, 헤어라인 잔여물 관리, 두피 장벽 루틴 정리.</p>
            <span class="pillar-link">자세히 보기 →</span>
          </a>
          <a class="pillar-card" href="/about/">
            <span class="pillar-num">04</span>
            <h3>운영·편집 기준</h3>
            <p>일반 정보 작성 원칙, 의료 면책 고지, 시술·제품 정보 업데이트 기준 안내.</p>
            <span class="pillar-link">자세히 보기 →</span>
          </a>
        </div>
      </div>
    </section>

    <section class="section section-alt" id="skin-guides">
      <div class="container">
        <div class="section-head">
          <div>
            <span class="kicker">Skin Procedure &amp; Care Guides</span>
            <h2>피부 시술·관리 가이드 10편</h2>
            <p>색인된 핵심 주제 10편을 최신 편집 기준과 표·체크리스트·FAQ 구조로 전면 정비했습니다.</p>
          </div>
        </div>
        <div class="filter-bar" role="group" aria-label="가이드 카테고리 필터">
          <button class="chip is-active" type="button" data-filter="all" aria-pressed="true">전체 (10)</button>
          <button class="chip" type="button" data-filter="procedure" aria-pressed="false">시술·레이저 (4)</button>
          <button class="chip" type="button" data-filter="acne" aria-pressed="false">여드름·피지·모공 (4)</button>
          <button class="chip" type="button" data-filter="homecare" aria-pressed="false">홈케어·제품 (2)</button>
        </div>
        <div class="guide-grid">
{guide_cards_joined}
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="therapy-band">
          <div>
            <span class="kicker">Home Therapy Archive</span>
            <h2>피로 회복을 위한 홈타이·테라피 허브</h2>
            <p>수도권 9개 지역별 이용 안내와 24시간 운영 제휴 코스·기준 요금을 별도 허브에서 투명하게 확인하실 수 있습니다.</p>
            <a class="btn btn-ghost" href="/therapy/">홈타이·테라피 허브 이동 →</a>
          </div>
          <img src="/images/therapy-banner.webp" width="1600" height="900" loading="lazy" alt="수도권 홈타이·테라피 허브 안내 배너">
        </div>
      </div>
    </section>"""

write_file(
    "index.html",
    wrap_page(
        render_head(
            f"{BRAND} | 스킨케어·성분 조합·피부 시술 가이드 노트",
            "계절별 스킨케어 루틴, 화장품 성분 조합, 바디·두피 케어와 리쥬란·잡티·과색소침착·여드름·모공·보습 앰플·진정팩 가이드 10편을 정리한 뷰티 노트입니다.",
            "/",
            og_img="og-image.jpg",
            schema_graph=home_schema,
        ),
        active="",
        main_html=home_main,
    ),
)
register_url("/", "1.0")

# 2. 핵심 4페이지
CORE_PAGES = [
    {
        "slug": "skincare",
        "nav": "skincare",
        "crumb": "스킨케어",
        "kicker": "Skincare Routine",
        "title": "계절·피부 타입별 스킨케어 루틴 단순화 가이드",
        "page_title": f"스킨케어 루틴 가이드 | {BRAND}",
        "desc": "클렌징·보습·자외선 차단 3단계 원칙을 중심으로 지성·건성·민감성 피부와 계절별 스킨케어 루틴 단순화 기준을 정리했습니다.",
        "lead": "트러블이나 건조감이 이어질수록 제품을 더하기보다 클렌징·보습·자외선 차단 3축만 남긴 뒤 1가지씩 검증하는 편이 빠릅니다.",
        "body": """
      <div class="summary-box">
        <strong class="box-title">루틴 단순화 3원칙</strong>
        <ul>
          <li><strong>세안은 하루 2회, 미온수로:</strong> 뽀득거리는 과세안은 장벽 손상과 반동성 당김·유분 불균형의 흔한 출발점입니다.</li>
          <li><strong>세안 직후 3분 안에 보습 시작:</strong> 수분 앰플·로션 뒤 크림으로 덮어야 증발이 줄어듭니다.</li>
          <li><strong>아침 자외선 차단은 연중 유지:</strong> 색소침착·모공 탄력·연고 사용기 모두 선크림이 기본 방어선입니다.</li>
        </ul>
      </div>
      <h2>1. 피부 타입별 아침·저녁 기본 구성</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>피부 타입</th><th>아침 루틴</th><th>저녁 루틴</th><th>피할 습관</th></tr></thead>
          <tbody>
            <tr><td>건성·민감성</td><td>미온수 또는 약산성 세안 → 판테놀·세라마이드 앰플 → 장벽 크림 → 무기자차 선크림</td><td>저자극 클렌징 → 밀키 보습 앰플 → 리치 장벽 크림</td><td>잦은 스크럽·강한 향료·뜨거운 물 세안</td></tr>
            <tr><td>지성·수부지</td><td>약산성 젤 클렌저 → 가벼운 히알루론산 앰플 → 산뜻한 로션 → 플루이드 선크림</td><td>선크림 제거 후 약산성 세안 → 주 2~3회 BHA/처방 외용제 → 젤크림</td><td>보습 완전 생략·하루 3회 이상 세안</td></tr>
            <tr><td>복합성 (T존 유분/U존 건조)</td><td>약산성 세안 → 수분 앰플 전체 → U존 위주 크림 → 선크림</td><td>전체 세안 → T존에만 피지·모공 케어, 볼엔 진정 보습</td><td>고영양 크림을 T존까지 두껍게 도포</td></tr>
          </tbody>
        </table>
      </div>
      <h2>2. 함께 읽으면 좋은 상세 가이드</h2>
      <ul>
        <li><a class="inline-link" href="/보습-앰플-사용법과-추천-제품/">보습 앰플 사용법과 추천 제품 고르는 기준</a></li>
        <li><a class="inline-link" href="/피부과용-진정팩-종류와-사용법/">피부과용 진정팩 종류와 사용법</a></li>
        <li><a class="inline-link" href="/이마에-생긴-여드름-없애는-법/">이마에 생긴 여드름 없애는 법</a></li>
        <li><a class="inline-link" href="/잡티-없애는-레이저-시술-추천/">잡티 없애는 레이저 시술 추천</a></li>
      </ul>""",
    },
    {
        "slug": "ingredients",
        "nav": "ingredients",
        "crumb": "성분 조합",
        "kicker": "Ingredient Pairing",
        "title": "화장품 성분 조합 원칙: 함께 쓰면 좋은 조합과 분리할 조합",
        "page_title": f"화장품 성분 조합 가이드 | {BRAND}",
        "desc": "레티놀·비타민C·나이아신아마이드·AHA·BHA·판테놀·세라마이드를 자극 없이 활용하기 위한 아침·저녁 분리 원칙과 병용 주의사항을 정리했습니다.",
        "lead": "좋은 성분이라도 한 번에 여러 고함량 활성 성분을 겹치면 따가움과 장벽 저하가 먼저 옵니다. 역할별 궁합과 시간대 분리가 핵심입니다.",
        "body": """
      <div class="summary-box">
        <strong class="box-title">가장 안전한 기본 규칙</strong>
        <ul>
          <li>한 루틴에 강한 활성 성분(레티노이드, 고농도 순수 비타민C, AHA/BHA)은 <strong>1가지만</strong> 배치합니다.</li>
          <li>아침은 항산화·보습·자외선 차단, 밤은 각질·모공·재생(레티놀·BHA·아다팔렌 등)으로 역할을 나눕니다.</li>
          <li>새 성분은 최소 1~2주 간격으로 1개씩 도입해 자극 원인을 분리 확인합니다.</li>
        </ul>
      </div>
      <h2>1. 대표 성분 병용 표</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>핵심 성분</th><th>함께 쓰면 좋은 짝</th><th>같은 시간대 주의·분리</th><th>활용 팁</th></tr></thead>
          <tbody>
            <tr><td>레티놀 · 아다팔렌</td><td>세라마이드, 판테놀, 히알루론산</td><td>AHA/BHA 고농도, 벤조일퍼옥사이드(복합제 제외)</td><td>밤 1회, 초기엔 격일 + 보습 먼저</td></tr>
            <tr><td>비타민C (순수)</td><td>비타민E, 페룰릭애씨드, 선크림</td><td>고농도 레티놀·AHA/BHA·민감기 동시 사용</td><td>아침 사용 후 자외선 차단 병행</td></tr>
            <tr><td>나이아신아마이드</td><td>히알루론산, 판테놀, 세라마이드, 아연</td><td>고함량(10% 이상) 다중 레이어링 따가움 주의</td><td>2~5% 중저농도도 유수분·톤 보조에 무난</td></tr>
            <tr><td>살리실산 (BHA)</td><td>병풀(시카), 판테놀, 가벼운 수분 로션</td><td>레티놀·스크럽·강한 물리 필링 동시 사용</td><td>지성·면포 부위 주 2~3회부터 적응</td></tr>
            <tr><td>판테놀 · 세라마이드</td><td>대부분의 활성 성분과 무난하게 병용</td><td>특별한 상충 적음 (제형 밀림만 체크)</td><td>자극기·시술 후 완충 레이어로 활용</td></tr>
          </tbody>
        </table>
      </div>
      <h2>2. 관련 상세 가이드</h2>
      <ul>
        <li><a class="inline-link" href="/여드름-연고-종류와-바르는-법/">여드름 연고 종류와 바르는 법</a></li>
        <li><a class="inline-link" href="/보습-앰플-사용법과-추천-제품/">보습 앰플 사용법과 추천 제품 고르는 기준</a></li>
        <li><a class="inline-link" href="/피부-과색소침착을-없애는-시술/">피부 과색소침착을 없애는 시술</a></li>
      </ul>""",
    },
    {
        "slug": "bodycare",
        "nav": "bodycare",
        "crumb": "바디·두피",
        "kicker": "Body & Scalp Care",
        "title": "바디 보습 3분 타이밍과 두피 장벽 관리 루틴",
        "page_title": f"바디·두피 관리 가이드 | {BRAND}",
        "desc": "샤워 직후 3분 바디 보습 타이밍, 등·가슴·이마 트러블을 줄이는 세안 순서, 두피 장벽과 열감을 관리하는 샴푸·건조 습관을 정리했습니다.",
        "lead": "얼굴만큼 피지선과 장벽 스트레스가 큰 곳이 두피와 바디입니다. 씻는 순서와 건조 온도만 바꿔도 간지러움과 잔여 트러블이 눈에 띄게 줄어듭니다.",
        "body": """
      <div class="summary-box">
        <strong class="box-title">샤워 직후 3분 규칙</strong>
        <ul>
          <li>뜨거운 물 장시간 샤워 대신 미온수로 10분 안팎 마무리합니다.</li>
          <li>수건으로 톡톡 눌러 물기를 남긴 뒤 <strong>3분 안에</strong> 바디 로션·크림을 바릅니다.</li>
          <li><strong>샴푸·트리트먼트 헹굼 → 바디·얼굴 세안</strong> 순서를 지켜 헤어제품 오일막이 등·이마에 남지 않게 합니다.</li>
        </ul>
      </div>
      <h2>1. 부위별 기본 케어 표</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>부위</th><th>자주 생기는 고민</th><th>기본 관리 기준</th><th>주의 포인트</th></tr></thead>
          <tbody>
            <tr><td>팔·다리 바디</td><td>하얀 각질, 가려움, 건조함</td><td>세라마이드·우레아·글리세린 로션 3분 도포</td><td>약산성 바디워시, 때 밀기 중단</td></tr>
            <tr><td>등·가슴</td><td>피지·땀 트러블</td><td>린스 헹굼 후 바디 워시 마무리, 통기성 잠옷</td><td>오일리한 바디 버터·스크럽 과사용 주의</td></tr>
            <tr><td>두피</td><td>열감, 유분, 각질, 가려움</td><td>미온수 애벌 헹굼 → 지문 세정 → 미지근한 바람 건조</td><td>젖은 두피로 취침 금지</td></tr>
            <tr><td>헤어라인·이마</td><td><a class="inline-link" href="/이마에-생긴-여드름-없애는-법/">앞머리·왁스 좁쌀</a></td><td>헤어오일은 모발 끝에만 소량, 취침 전 앞머리 고정</td><td>스프레이·오일 베개 오염 점검</td></tr>
          </tbody>
        </table>
      </div>""",
    },
    {
        "slug": "about",
        "nav": "about",
        "crumb": "운영·편집 기준",
        "kicker": "Editorial Policy",
        "title": "운영 및 편집 기준 안내",
        "page_title": f"운영·편집 기준 | {BRAND}",
        "desc": "뷰티트렌드스팟(beautytrendspot.com)의 콘텐츠 작성 원칙, 의료 정보 면책 사항, 업데이트 기준 및 제휴 정보 표기 원칙을 안내합니다.",
        "lead": "뷰티트렌드스팟은 유행성 과장 문구 대신 피부 관리·성분·시술의 기본 원리와 확인 포인트를 차분하게 정리하는 독립 뷰티 노트입니다.",
        "body": """
      <h2>1. 콘텐츠 작성 원칙</h2>
      <ul>
        <li><strong>역할·원리 중심 설명:</strong> 특정 제품이나 시술을 단정하지 않고 피부 상태·기전·다운타임·주의점을 표와 체크리스트로 비교합니다.</li>
        <li><strong>과장 표현 배제:</strong> "완치", "100% 제거" 대신 개인차와 현실적인 기대 범위를 함께 안내합니다.</li>
      </ul>
      <h2>2. 의료 정보 면책 고지</h2>
      <div class="warn-box">
        <strong class="box-title">의료 진단·처방 대체 불가 안내</strong>
        <p>본 사이트의 모든 스킨케어·성분·시술·연고 글은 일반적인 정보입니다. 개인의 피부 질환·복약·임신·수유·알레르기 여부에 따른 진단과 처방은 반드시 피부과 전문의 또는 담당 의료진과 상담하시기 바랍니다.</p>
      </div>
      <h2>3. 사이트 개편 이력</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>날짜</th><th>주요 변경 내용</th></tr></thead>
          <tbody>
            <tr><td>2026-12-31</td><td>핵심 15페이지 구조 유지 + 기존 색인 피부 시술·관리 가이드 10편 통합 (총 25페이지, sitemap·llms.txt·netlify.toml 정비)</td></tr>
          </tbody>
        </table>
      </div>""",
    },
]

for p in CORE_PAGES:
  schema = [
      {
          "@type": "AboutPage" if p["slug"] == "about" else "CollectionPage",
          "name": p["title"],
          "description": p["desc"],
          "url": abs_url("/" + p["slug"] + "/"),
          "inLanguage": "ko-KR",
          "dateModified": TODAY,
      },
      breadcrumb_schema([("홈", "/"), (p["crumb"], "/" + p["slug"] + "/")]),
  ]
  main_html = f"""    <div class="container">
      <nav class="breadcrumb" aria-label="현재 위치">
        <a href="/">홈</a><span>›</span><span aria-current="page">{p["crumb"]}</span>
      </nav>
    </div>
    <section class="page-hero">
      <div class="read-wrap">
        <span class="kicker">{p["kicker"]}</span>
        <h1>{html.escape(p["title"])}</h1>
        <p class="lead">{html.escape(p["lead"])}</p>
        <div class="meta-row"><span>{BRAND} 에디토리얼</span><span>업데이트: {TODAY}</span></div>
      </div>
    </section>
    <article class="article-body">
      <div class="read-wrap">
{p["body"]}
        <div class="disclaimer-inline">{DISCLAIMER}</div>
      </div>
    </article>"""
  write_file(
      p["slug"] + "/index.html",
      wrap_page(
          render_head(
              p["page_title"],
              p["desc"],
              "/" + p["slug"] + "/",
              schema_graph=schema,
          ),
          active=p["nav"],
          main_html=main_html,
          progress=True,
      ),
  )
  register_url("/" + p["slug"] + "/", "0.8")

# 3. 피부 시술·관리 가이드 10편
for g in ALL_GUIDES:
  slug = g["slug"]
  path = f"/{slug}/"
  toc_items = "\n          ".join(
      f'<li><a href="#{s["id"]}">{html.escape(s["heading"])}</a></li>'
      for s in g["sections"]
  )
  sec_html = "\n".join(
      f'        <section id="{s["id"]}">\n'
      f'          <h2>{html.escape(s["heading"])}</h2>\n'
      f'{s["html"].strip()}\n'
      "        </section>"
      for s in g["sections"]
  )
  faq_html = "\n".join(
      '          <details class="faq-item">\n'
      f'            <summary>{html.escape(faq["q"])}</summary>\n'
      f'            <p>{html.escape(faq["a"])}</p>\n'
      "          </details>"
      for faq in g["faqs"]
  )
  related_cards = []
  for rel in g["related"]:
    if rel in GUIDE_MAP:
      rg = GUIDE_MAP[rel]
      related_cards.append(
          f'        <a class="related-card" href="/{rg["slug"]}/">\n'
          f'          <span>{rg["category_label"]}</span>\n'
          f'          <strong>{html.escape(rg["short_title"])}</strong>\n'
          "        </a>"
      )
    elif rel == "ingredients/":
      related_cards.append(
          '        <a class="related-card" href="/ingredients/">\n'
          "          <span>핵심 카테고리</span>\n"
          "          <strong>화장품 성분 조합 원칙</strong>\n"
          "        </a>"
      )
    elif rel == "bodycare/":
      related_cards.append(
          '        <a class="related-card" href="/bodycare/">\n'
          "          <span>핵심 카테고리</span>\n"
          "          <strong>바디 보습 3분 타이밍과 두피 장벽 관리</strong>\n"
          "        </a>"
      )
  summary_lis = "\n            ".join(
      f"<li>{html.escape(pt)}</li>" for pt in g["summary_points"]
  )
  related_joined = "\n".join(related_cards)
  schema = [
      {
          "@type": "Article",
          "headline": g["title"],
          "description": g["description"],
          "url": abs_url(path),
          "mainEntityOfPage": abs_url(path),
          "inLanguage": "ko-KR",
          "datePublished": TODAY,
          "dateModified": TODAY,
          "image": f"{DOMAIN}/images/og-image.jpg",
          "author": {"@type": "Organization", "name": BRAND, "url": f"{DOMAIN}/"},
          "publisher": {
              "@type": "Organization",
              "name": BRAND,
              "logo": {
                  "@type": "ImageObject",
                  "url": f"{DOMAIN}/images/favicon.svg",
              },
          },
      },
      {
          "@type": "FAQPage",
          "mainEntity": [
              {
                  "@type": "Question",
                  "name": faq["q"],
                  "acceptedAnswer": {"@type": "Answer", "text": faq["a"]},
              }
              for faq in g["faqs"]
          ],
      },
      breadcrumb_schema([("홈", "/"), (g["short_title"], path)]),
  ]
  main_html = f"""    <div class="container">
      <nav class="breadcrumb" aria-label="현재 위치">
        <a href="/">홈</a><span>›</span><a href="/#skin-guides">시술·관리 가이드</a><span>›</span><span aria-current="page">{html.escape(g["short_title"])}</span>
      </nav>
    </div>
    <section class="page-hero">
      <div class="read-wrap">
        <span class="badge">{g["category_label"]}</span>
        <h1>{html.escape(g["title"])}</h1>
        <p class="lead">{html.escape(g["description"])}</p>
        <div class="meta-row">
          <span>{BRAND} 에디토리얼</span>
          <span>읽는 시간 약 {g["read_time"]}</span>
          <span>업데이트: {TODAY}</span>
        </div>
      </div>
    </section>
    <article class="article-body">
      <div class="read-wrap">
        <div class="summary-box">
          <strong class="box-title">핵심 요약</strong>
          <ul>
            {summary_lis}
          </ul>
        </div>
        <nav class="toc-box" aria-label="목차">
          <strong>이 글의 목차</strong>
          <ol>
          {toc_items}
            <li><a href="#faq">자주 묻는 질문 (FAQ)</a></li>
          </ol>
        </nav>
{sec_html}
        <section id="faq">
          <h2>자주 묻는 질문 (FAQ)</h2>
          <div class="faq-list">
{faq_html}
          </div>
        </section>
        <div class="disclaimer-inline">{DISCLAIMER}</div>
      </div>
    </article>
    <section class="related-section" aria-label="함께 읽으면 좋은 가이드">
      <div class="read-wrap">
        <span class="kicker">Related Guides</span>
        <h2 style="margin:0 0 18px;font-family:var(--font-serif);font-size:1.3rem;">함께 읽으면 좋은 글</h2>
        <div class="related-grid">
{related_joined}
        </div>
      </div>
    </section>"""
  write_file(
      slug + "/index.html",
      wrap_page(
          render_head(
              f'{g["short_title"]} | {BRAND}',
              g["description"],
              path,
              og_img="og-image.jpg",
              schema_graph=schema,
              og_type="article",
          ),
          active="guides",
          main_html=main_html,
          progress=True,
      ),
  )
  register_url(path, "0.9")

# 4. 홈타이·테라피 허브 + 9개 지역 페이지
REGIONS = [
    {"slug": "gangnam", "name": "강남", "full": "서울 강남구", "desc": "강남역·신논현·역삼·삼성·선릉·청담·논현 권역"},
    {"slug": "gangseo", "name": "강서", "full": "서울 강서구", "desc": "마곡·발산·화곡·까치산·등촌·염창·김포공항 인근"},
    {"slug": "suwon", "name": "수원", "full": "경기 수원시", "desc": "인계동·수원역·영통·광교·권선·장안 권역"},
    {"slug": "gimpo", "name": "김포", "full": "경기 김포시", "desc": "구래·장기·운양·사우·풍무·고촌 권역"},
    {"slug": "goyang", "name": "고양", "full": "경기 고양시", "desc": "일산 라페스타·화정·백석·주엽·대화·삼송 권역"},
    {"slug": "ansan", "name": "안산", "full": "경기 안산시", "desc": "중앙동·고잔·선부·본오·상록수·초지 권역"},
    {"slug": "pyeongtaek", "name": "평택", "full": "경기 평택시", "desc": "평택역·송탄·고덕·비전동·소사벌 권역"},
    {"slug": "anyang", "name": "안양", "full": "경기 안양시", "desc": "범계·평촌·안양역·인덕원·석수·관양 권역"},
    {"slug": "seongnam", "name": "성남", "full": "경기 성남시", "desc": "분당 서현·정자·야탑·모란·판교·수진 권역"},
]

PARTNERS = [
    {
        "name": "퀸즈홈테라피",
        "phone": "0507-1280-3296",
        "tag": "건식·아로마·스웨디시",
        "hours": "24시간 운영",
        "desc": "건식 및 아로마 힐링 코스를 중심으로 수도권 방문 홈케어를 운영합니다.",
        "courses": [
            ("건식 타이 코스 (60분~)", "60,000원~"),
            ("전신 아로마 코스 (60분~)", "70,000원~"),
            ("스웨디시 힐링 코스 (60분~)", "140,000원~"),
        ],
    },
    {
        "name": "오늘밤테라피",
        "phone": "0507-1280-3223",
        "tag": "타이·아로마·스웨디시",
        "hours": "24시간 운영",
        "desc": "기본 타이 코스부터 아로마·스웨디시 집중 코스까지 폭넓게 구성했습니다.",
        "courses": [
            ("타이 코스 (60분)", "60,000원"),
            ("전신 아로마 코스 (60분)", "70,000원"),
            ("스웨디시 코스 (60분)", "140,000원"),
        ],
    },
    {
        "name": "주주테라피",
        "phone": "0507-1280-3193",
        "tag": "타이·아로마·스웨디시",
        "hours": "24시간 운영",
        "desc": "야간·새벽 시간대 포함 수도권 주요 권역 방문 안내를 지원합니다.",
        "courses": [
            ("타이 코스 (60분)", "60,000원"),
            ("전신 아로마 코스 (60분)", "70,000원"),
            ("스웨디시 코스 (60분)", "140,000원"),
        ],
    },
    {
        "name": "한국골든테라피",
        "phone": "0507-1280-3360",
        "tag": "프리미엄·스웨디시",
        "hours": "24시간 운영",
        "desc": "프리미엄 복합 프로그램과 스웨디시 관리 코스 중심으로 운영됩니다.",
        "courses": [
            ("프리미엄 코스 (60분)", "110,000원"),
            ("스웨디시 코스 (60분)", "140,000원"),
        ],
    },
]


def render_partner_cards():
  cards = []
  for pt in PARTNERS:
    price_lis = "\n            ".join(
        f"<li><span>{label}</span><strong>{price}</strong></li>"
        for label, price in pt["courses"]
    )
    cards.append(f"""        <article class="partner-card">
          <div class="partner-head">
            <div>
              <h3>{pt["name"]}</h3>
              <div style="font-size:0.84rem;color:var(--muted);margin-top:2px;">{pt["hours"]} · 방문 홈케어</div>
            </div>
            <span class="partner-tag">{pt["tag"]}</span>
          </div>
          <p style="margin:0;font-size:0.92rem;color:var(--ink-soft);">{pt["desc"]}</p>
          <ul class="price-list">
            {price_lis}
          </ul>
          <a class="partner-tel" href="tel:{pt["phone"]}">문의 {pt["phone"]}</a>
        </article>""")
  return "\n".join(cards)


def render_region_grid(current_slug=None):
  items = []
  for r in REGIONS:
    cur = ' aria-current="page"' if r["slug"] == current_slug else ""
    items.append(
        f'        <a class="region-card"{cur} href="/therapy/{r["slug"]}/">\n'
        f'          <strong>{r["full"]}</strong>\n'
        f'          <span>{r["desc"]}</span>\n'
        "        </a>"
    )
  return "\n".join(items)


therapy_hub_schema = [
    {
        "@type": "CollectionPage",
        "name": f"수도권 9개 지역 홈타이·테라피 안내 | {BRAND}",
        "description": "수도권 9개 지역 홈타이·테라피 코스 가격과 24시간 운영 제휴 정보를 정리했습니다.",
        "url": abs_url("/therapy/"),
        "inLanguage": "ko-KR",
        "dateModified": TODAY,
    },
    breadcrumb_schema([("홈", "/"), ("홈타이·테라피", "/therapy/")]),
]
therapy_hub_main = f"""    <div class="container">
      <nav class="breadcrumb" aria-label="현재 위치">
        <a href="/">홈</a><span>›</span><span aria-current="page">홈타이·테라피</span>
      </nav>
    </div>
    <section class="page-hero">
      <div class="container">
        <span class="kicker">Home Therapy Hub</span>
        <h1>수도권 9개 지역 홈타이·테라피 안내</h1>
        <p class="lead">수도권 9개 지역 허브 페이지와 24시간 운영 제휴 4곳의 기준 코스·요금을 모았습니다.</p>
        <div class="therapy-banner">
          <img src="/images/therapy-banner.webp" width="1600" height="900" alt="수도권 홈타이·테라피 허브 배너">
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head"><div><span class="kicker">Regions</span><h2>지역별 이용 안내 (9개 권역)</h2></div></div>
        <div class="region-grid">
{render_region_grid()}
        </div>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="section-head"><div><span class="kicker">Partner Directory</span><h2>제휴 홈케어 코스·기준 요금 안내</h2></div></div>
        <div class="partner-grid">
{render_partner_cards()}
        </div>
        <div class="disclaimer-inline">{DISCLAIMER}</div>
      </div>
    </section>"""

write_file(
    "therapy/index.html",
    wrap_page(
        render_head(
            f"수도권 홈타이·테라피 안내 (9개 지역) | {BRAND}",
            "수도권 9개 지역 홈타이·테라피 허브 및 제휴 4곳의 코스 구성과 기준 요금을 확인하세요.",
            "/therapy/",
            og_img="og-therapy.jpg",
            schema_graph=therapy_hub_schema,
        ),
        active="therapy",
        main_html=therapy_hub_main,
    ),
)
register_url("/therapy/", "0.8")

for r in REGIONS:
  r_path = f'/therapy/{r["slug"]}/'
  r_schema = [
      {
          "@type": "CollectionPage",
          "name": f'{r["name"]} 출장마사지·홈타이 안내 | {BRAND}',
          "description": f'{r["full"]}({r["desc"]}) 출장마사지 및 홈타이 방문 케어 이용 안내와 제휴 코스·요금표.',
          "url": abs_url(r_path),
          "inLanguage": "ko-KR",
          "dateModified": TODAY,
      },
      {
          "@type": "ItemList",
          "name": f'{r["full"]} 제휴 홈케어 목록',
          "itemListElement": [
              {
                  "@type": "ListItem",
                  "position": idx + 1,
                  "item": {
                      "@type": "LocalBusiness",
                      "name": pt["name"],
                      "telephone": pt["phone"],
                      "areaServed": r["full"],
                      "openingHours": "Mo-Su 00:00-24:00",
                  },
              }
              for idx, pt in enumerate(PARTNERS)
          ],
      },
      breadcrumb_schema([("홈", "/"), ("홈타이·테라피", "/therapy/"), (r["name"], r_path)]),
  ]
  r_main = f"""    <div class="container">
      <nav class="breadcrumb" aria-label="현재 위치">
        <a href="/">홈</a><span>›</span><a href="/therapy/">홈타이·테라피</a><span>›</span><span aria-current="page">{r["full"]}</span>
      </nav>
    </div>
    <section class="page-hero">
      <div class="container">
        <span class="kicker">{r["full"]} Home Therapy</span>
        <h1>{r["name"]} 출장마사지·홈타이 이용 안내</h1>
        <p class="lead">{r["desc"]} 중심으로 24시간 방문 홈케어 이용 기준과 제휴 4곳의 코스·요금을 안내합니다.</p>
        <div class="meta-row"><span>대상 권역: {r["full"]}</span><span>운영 기준: 24시간</span><span>업데이트: {TODAY}</span></div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="partner-grid">
{render_partner_cards()}
        </div>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="section-head"><div><span class="kicker">Other Regions</span><h2>다른 수도권 지역 바로가기</h2></div></div>
        <div class="region-grid">
{render_region_grid(current_slug=r["slug"])}
        </div>
        <div class="disclaimer-inline">{DISCLAIMER}</div>
      </div>
    </section>"""
  write_file(
      f'therapy/{r["slug"]}/index.html',
      wrap_page(
          render_head(
              f'{r["name"]} 출장마사지·홈타이 안내 | {BRAND}',
              f'{r["full"]}({r["desc"]}) 출장마사지·홈타이 방문 홈케어 제휴 4곳의 코스 구성과 기준 요금입니다.',
              r_path,
              og_img="og-therapy.jpg",
              schema_graph=r_schema,
          ),
          active="therapy",
          main_html=r_main,
      ),
  )
  register_url(r_path, "0.7")

# 5. 404.html
e404_main = """    <section class="section" style="padding:84px 0;">
      <div class="read-wrap" style="text-align:center;">
        <span class="kicker">404 Not Found</span>
        <h1 style="font-family:var(--font-serif);font-size:2.1rem;margin:0 0 14px;">요청하신 페이지를 찾을 수 없습니다</h1>
        <p style="color:var(--muted);margin:0 0 28px;">사이트 구조 정비로 주소가 변경되었거나 삭제된 페이지입니다.</p>
        <div class="hero-actions" style="justify-content:center;">
          <a class="btn btn-primary" href="/">메인 페이지로 이동</a>
          <a class="btn btn-ghost" href="/#skin-guides">시술·관리 가이드 10편</a>
          <a class="btn btn-ghost" href="/therapy/">홈타이·테라피 허브</a>
        </div>
      </div>
    </section>"""
write_file(
    "404.html",
    wrap_page(
        render_head(
            f"페이지를 찾을 수 없습니다 | {BRAND}",
            "요청하신 페이지가 이동되었거나 삭제되었습니다.",
            "/404.html",
            noindex=True,
        ),
        active="",
        main_html=e404_main,
    ),
)

# 6. 설정 파일 (netlify.toml, robots.txt, sitemap.xml, llms.txt)
write_file(
    "netlify.toml",
    """[build]
  publish = "."

[[redirects]]
  from = "https://www.beautytrendspot.com/*"
  to = "https://beautytrendspot.com/:splat"
  status = 301
  force = true

[[redirects]]
  from = "http://www.beautytrendspot.com/*"
  to = "https://beautytrendspot.com/:splat"
  status = 301
  force = true

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    X-Frame-Options = "SAMEORIGIN"
    Referrer-Policy = "strict-origin-when-cross-origin"

[[headers]]
  for = "/images/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"
""",
)

write_file(
    "robots.txt",
    f"""User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: Yeti
Allow: /

User-agent: Bingbot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

Sitemap: {DOMAIN}/sitemap.xml
""",
)

sitemap_entries = "\n".join(
    "  <url>\n"
    f"    <loc>{html.escape(url)}</loc>\n"
    f"    <lastmod>{TODAY}</lastmod>\n"
    "    <changefreq>weekly</changefreq>\n"
    f"    <priority>{prio}</priority>\n"
    "  </url>"
    for url, prio in SITEMAP_URLS
)
write_file(
    "sitemap.xml",
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + sitemap_entries
    + "\n</urlset>\n",
)

llms_guides = "\n".join(
    f'- [{g["short_title"]}]({abs_url("/" + g["slug"] + "/")}): {g["description"]}'
    for g in ALL_GUIDES
)
llms_regions = "\n".join(
    f'- [{r["full"]}]({abs_url("/therapy/" + r["slug"] + "/")}): {r["desc"]} 방문 홈케어 안내'
    for r in REGIONS
)
write_file(
    "llms.txt",
    f"""# {BRAND} (beautytrendspot.com)

> 스킨케어 루틴, 화장품 성분 조합, 바디·두피 케어, 피부 시술·관리 정보 10편 및 수도권 9개 지역 홈타이·테라피 안내를 제공하는 독립 뷰티 노트입니다.

## 핵심 카테고리
- [메인 홈]({DOMAIN}/)
- [스킨케어 루틴]({DOMAIN}/skincare/)
- [성분 조합]({DOMAIN}/ingredients/)
- [바디·두피]({DOMAIN}/bodycare/)
- [운영·편집 기준]({DOMAIN}/about/)

## 피부 시술·관리 가이드 (10편)
{llms_guides}

## 홈타이·테라피 허브 (수도권 9개 지역)
- [홈타이·테라피 허브]({DOMAIN}/therapy/)
{llms_regions}
""",
)

# 7. 검증 및 ZIP 생성
assert len(SITEMAP_URLS) == 25
ET.parse(os.path.join(BASE_DIR, "sitemap.xml"))
zip_name = "beautytrendspot_rebuild_25pages.zip"
with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zf:
  for root, _, files in os.walk(BASE_DIR):
    for fn in sorted(files):
      fp = os.path.join(root, fn)
      arc = os.path.relpath(fp, BASE_DIR).replace(os.sep, "/")
      zf.write(fp, arcname=arc)

print(f"DONE: {zip_name} ({os.path.getsize(zip_name)/1024:.1f} KB, 25 URLs)")