#!/usr/bin/env python3
"""오늘의 실속노트 — 새 글 발행 도우미.

사용법 (life-notes 폴더에서):
    python3 scripts/new_post.py /path/to/post.json

post.json 형식:
{
  "slug": "winter-cold-wave-blanket",     # 파일명: posts/{date}-{slug}.html
  "date": "2026-12-25",
  "title": "글 제목",
  "description": "메타 설명 (120~160자 권장)",
  "excerpt": "홈 카드에 보일 1~2문장 요약",
  "excerpt_meta": "한파 · 방한용품 · 무릎담요",
  "keywords": "쉼표로 구분된 키워드",
  "category": "겨울·리빙",                 # 전체/겨울·리빙/데스크·업무/정리·수납/트렌드·절약
  "extra_categories": ["트렌드·절약"],       # 선택
  "read_minutes": 7,
  "source_label": "연합뉴스·네이버 데이터랩",
  "summary_html": "<li>...</li>",
  "body_html": "<h2>...</h2><p>...</p>",
  "sources": [{"title": "기사 제목", "url": "https://...", "meta": "2026-12-25"}],
  "tags": ["#태그1", "#태그2"],
  "related": [{"href": "posts/...html", "category": "데스크·업무", "title": "..."}]
}

하는 일:
  1) templates/post-template.html 로 posts/{date}-{slug}.html 생성
  2) index.html 의 POST_CARDS_START~END 사이 맨 위에 카드 추가
  3) sitemap.xml 에 URL 추가, rss.xml 맨 위에 item 추가
"""
import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://jthnail7-ho.github.io/ongil-korea-travel-hub/life-notes"
CATEGORIES = {"겨울·리빙", "데스크·업무", "정리·수납", "트렌드·절약"}


def esc(s):
    return html.escape(str(s), quote=True)


def build(data):
    slug = re.sub(r"[^a-z0-9\-]+", "-", data["slug"].lower()).strip("-")
    date = data["date"]
    filename = f"{date}-{slug}.html"
    canonical = f"{BASE}/posts/{filename}"
    category = data["category"]
    if category not in CATEGORIES:
        raise SystemExit(f"category must be one of {sorted(CATEGORIES)}")
    cats = [category] + [c for c in data.get("extra_categories", []) if c in CATEGORIES and c != category]
    date_dt = datetime.strptime(date, "%Y-%m-%d")
    date_dot = date_dt.strftime("%Y.%m.%d")
    date_iso = date_dt.strftime("%Y-%m-%dT08:30:00+09:00")
    badge_class = " warm" if category == "겨울·리빙" else ""

    summary = "\n".join(f"        <li>{line.strip()}</li>" for line in data["summary_html"].split("\n") if line.strip()) \
        if isinstance(data["summary_html"], str) else "\n".join(f"        <li>{x}</li>" for x in data["summary_html"])

    sources = "\n".join(
        f'        <li><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["title"])}</a>'
        f' <span class="src-meta">({esc(s.get("meta", ""))})</span></li>'
        if s.get("meta") else
        f'        <li><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["title"])}</a></li>'
        for s in data.get("sources", [])
    )
    tags = "".join(f"<li>{esc(t)}</li>" for t in data.get("tags", []))
    related = "\n".join(
        f'          <a href="{esc(r["href"])}">\n'
        f'            <span class="r-cat">{esc(r["category"])}</span>\n'
        f'            <span class="r-title">{esc(r["title"])}</span>\n'
        f'          </a>' for r in data.get("related", [])
    )

    jsonld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": data["title"],
        "description": data["description"],
        "datePublished": date_iso,
        "dateModified": date_iso,
        "inLanguage": "ko-KR",
        "articleSection": category,
        "keywords": data.get("keywords", ""),
        "author": {"@type": "Organization", "name": "오늘의 실속노트"},
        "publisher": {"@type": "Organization", "name": "금나와"},
        "mainEntityOfPage": canonical,
    }

    tpl = (ROOT / "templates" / "post-template.html").read_text(encoding="utf-8")
    repl = {
        "{{TITLE}}": esc(data["title"]),
        "{{DESCRIPTION}}": esc(data["description"]),
        "{{KEYWORDS}}": esc(data.get("keywords", "")),
        "{{CANONICAL}}": canonical,
        "{{DATE_DOT}}": date_dot,
        "{{DATE_ISO}}": date_iso,
        "{{CATEGORY}}": esc(category),
        "{{BADGE_CLASS}}": badge_class,
        "{{READ_MINUTES}}": str(data.get("read_minutes", 7)),
        "{{SOURCE_LABEL}}": esc(data.get("source_label", "본문 출처 참고")),
        "{{SUMMARY_HTML}}": summary,
        "{{BODY_HTML}}": data["body_html"].strip(),
        "{{SOURCES_HTML}}": sources,
        "{{TAGS_HTML}}": tags,
        "{{RELATED_HTML}}": related,
        "{{JSONLD}}": json.dumps(jsonld, ensure_ascii=False, indent=2),
    }
    page = tpl
    for k, v in repl.items():
        page = page.replace(k, v)
    (ROOT / "posts" / filename).write_text(page, encoding="utf-8")

    # index.html 카드 추가
    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    marker = "<!-- POST_CARDS_START -->"
    if marker not in index:
        raise SystemExit("index.html 에 POST_CARDS_START 마커가 없습니다")
    if f'href="posts/{filename}"' in index:
        raise SystemExit(f"이미 카드가 있습니다: {filename}")
    card = f"""
      <article class="post-card" data-cats="{' '.join(cats)}">
        <div class="card-top">
          <span class="badge{badge_class}">{esc(category)}</span>
          <span>{date_dot}</span>
          <span>·</span>
          <span>읽는 시간 {data.get('read_minutes', 7)}분</span>
        </div>
        <h3><a href="posts/{filename}">{esc(data['title'])}</a></h3>
        <p>{esc(data.get('excerpt') or data['description'])}</p>
        <div class="card-foot">
          <span>{esc(data.get('excerpt_meta', category))}</span>
          <a class="read-more" href="posts/{filename}">읽기 →</a>
        </div>
      </article>
"""
    index = index.replace(marker, marker + card, 1)
    index_path.write_text(index, encoding="utf-8")

    # sitemap.xml 추가
    sm_path = ROOT / "sitemap.xml"
    sm = sm_path.read_text(encoding="utf-8")
    if canonical not in sm:
        entry = (f"  <url>\n    <loc>{canonical}</loc>\n    <lastmod>{date}</lastmod>\n"
                 f"    <changefreq>monthly</changefreq>\n    <priority>0.9</priority>\n  </url>\n")
        sm = sm.replace("</urlset>", entry + "</urlset>")
        sm_path.write_text(sm, encoding="utf-8")

    # rss.xml 맨 위 item 추가
    rss_path = ROOT / "rss.xml"
    if rss_path.exists():
        rss = rss_path.read_text(encoding="utf-8")
        if canonical not in rss:
            dt_rfc = date_dt.strftime("%a, %d %b %Y") + " 08:30:00 +0900"
            item = (f"  <item>\n    <title>{esc(data['title'])}</title>\n    <link>{canonical}</link>\n"
                    f"    <guid>{canonical}</guid>\n    <category>{esc(category)}</category>\n"
                    f"    <pubDate>{dt_rfc}</pubDate>\n    <description>{esc(data['description'])}</description>\n  </item>\n")
            rss = rss.replace("  <item>", item + "  <item>", 1)
            rss = re.sub(r"<lastBuildDate>.*?</lastBuildDate>", f"<lastBuildDate>{dt_rfc}</lastBuildDate>", rss, count=1)
            rss_path.write_text(rss, encoding="utf-8")

    print(f"OK posts/{filename}")
    print(f"URL {canonical}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    build(data)
