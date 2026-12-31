# 뷰티트렌드스팟 (beautytrendspot.com) 리빌드 버전

업데이트 기준일: 2026-12-31

## 주요 변경 내역
1. **기존 검색 색인 뷰티 글 2건 복원 (동일 URL 유지)**
   - `/리쥬란-힐러-시술-주기와-효과/`
   - `/잡티-없애는-레이저-시술-추천/`
2. **주제와 무관한 과거 블로그 URL 3건 정리 (`netlify.toml` 410 Gone)**
   - `/강아지-이빨-흔들릴-때-관리법`
   - `/사업자-등록-취소-조건과-절차`
   - `/isa-계좌와-cma-계좌-차이점`
   - ※ 메인 페이지로 리다이렉트하려면 `netlify.toml`에서 `status = 410` → `status = 301`, `to = "/"` 로 바꾸세요.
3. **이미지 경량화 (28.42MB → 약 0.6MB)**
   - `hero-beauty.webp`, `therapy-banner.webp` (1600px 이하 WebP)
   - `og-image.jpg`, `og-therapy.jpg` (1200×630 OG 표준 규격)
   - 중복 `og-image.png`, 미사용 `og-image (2).png` 제거
4. **UI·모바일·SEO 개편**
   - 반응형 햄버거 메뉴, FAQ 아코디언, 섹션 빠른 이동, 테라피 페이지 모바일 하단 고정 전화 버튼
   - 전 페이지 메타 설명 80자 이하, `JSON-LD @graph` (`FAQPage`, `Service`, `ItemList`, `Article`, `BreadcrumbList`)
   - `llms.txt`, `404.html`, 퍼센트 인코딩된 `sitemap.xml`·`rss.xml` 추가, UTF-8 BOM 제거

## GitHub Push 예시 (PowerShell)
```powershell
git status
git add .
git commit -m "Rebuild beautytrendspot with WebP assets, recovered beauty guides, and 410 cleanup"
git push origin main
```

## 배포 후 체크리스트
- Google Search Console: `sitemap.xml` 재제출, 주제 무관 URL 3건 필요 시 `삭제` 메뉴에서 임시 삭제 요청
- 네이버 서치어드바이저: `sitemap.xml` · `rss.xml` 재제출 및 주요 URL 수집 요청
- 실제 도메인에서 HTTP 상태 확인:
  ```powershell
  curl.exe -I "https://beautytrendspot.com/리쥬란-힐러-시술-주기와-효과/"
  curl.exe -I "https://beautytrendspot.com/강아지-이빨-흔들릴-때-관리법/"
  ```
