import os
import io
import json
import re
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin
import requests
from PIL import Image
from playwright.sync_api import sync_playwright

BOARD_URL = "https://www.centum.org/?idx=c65f8e88d2084f/c65f8e997208a8"
KST = timezone(timedelta(hours=9))
SPLIT_MODE = os.environ.get("SPLIT_MODE", "auto")
PAGE_ORDER = [0, 1, 2, 3]


def download_image(url: str, cookies: list) -> Image.Image:
    session = requests.Session()
    for c in cookies:
        session.cookies.set(c["name"], c["value"], domain=c.get("domain", ""))
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": BOARD_URL,
    }
    resp = session.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    return Image.open(io.BytesIO(resp.content)).convert("RGB")


def split_into_4_pages(images: list) -> list:
    if len(images) >= 4:
        return images[:4]

    if len(images) == 2:
        pages = []
        for img in images:
            w, h = img.size
            pages.append(img.crop((0, 0, w // 2, h)))
            pages.append(img.crop((w // 2, 0, w, h)))
        return [pages[i] for i in PAGE_ORDER]

    img = images[0]
    w, h = img.size
    ratio = w / h

    mode = SPLIT_MODE
    if mode == "auto":
        if ratio >= 2.3:
            mode = "1x4"
        elif ratio <= 0.45:
            mode = "4x1"
        else:
            mode = "2x2"

    print(f"[INFO] 1장 원본 크기: {w}x{h} (비율 {ratio:.2f}) -> 분할 모드: {mode}")

    if mode == "1x4":
        step = w // 4
        pages = [img.crop((i * step, 0, (i + 1) * step, h)) for i in range(4)]
    elif mode == "4x1":
        step = h // 4
        pages = [img.crop((0, i * step, w, (i + 1) * step)) for i in range(4)]
    else:
        mw, mh = w // 2, h // 2
        pages = [
            img.crop((0, 0, mw, mh)),
            img.crop((mw, 0, w, mh)),
            img.crop((0, mh, mw, h)),
            img.crop((mw, mh, w, h)),
        ]

    return [pages[i] for i in PAGE_ORDER]


def main():
    os.makedirs("images", exist_ok=True)
    title_text = ""
    img_urls = []
    cookies = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()

        print(f"[INFO] 게시판 접속: {BOARD_URL}")
        page.goto(BOARD_URL, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(3000)

        jubo_btn = page.locator("text=주보보기").first
        if jubo_btn.count() == 0:
            raise RuntimeError("게시판에서 '주보보기' 버튼을 찾지 못했습니다.")

        body_text = page.inner_text("body")
        m = re.search(r"(20\d{2}년\s*\d{1,2}월\s*\d{1,2}일\s*주보)", body_text)
        title_text = m.group(1) if m else datetime.now(KST).strftime("%Y년 %m월 %d일 주보")
        print(f"[INFO] 최신 주보 감지: {title_text}")

        try:
            with context.expect_page(timeout=5000) as new_page_info:
                jubo_btn.click()
            detail_page = new_page_info.value
            detail_page.wait_for_load_state("networkidle", timeout=30000)
        except Exception:
            detail_page = page
            detail_page.wait_for_load_state("networkidle", timeout=30000)

        detail_page.wait_for_timeout(3000)
        detail_url = detail_page.url
        print(f"[INFO] 상세 페이지 이동 완료: {detail_url}")

        imgs = detail_page.eval_on_selector_all(
            "img",
            """els => els.map(e => ({
                src: e.currentSrc || e.src,
                w: e.naturalWidth,
                h: e.naturalHeight
            }))"""
        )
        for item in imgs:
            src = item.get("src", "")
            if not src or src.startswith("data:"):
                continue
            if item.get("w", 0) >= 400 and item.get("h", 0) >= 400:
                full_url = urljoin(detail_url, src)
                if full_url not in img_urls:
                    img_urls.append(full_url)

        cookies = context.cookies()
        browser.close()

    if not img_urls:
        raise RuntimeError("상세 페이지에서 주보 원본 이미지를 찾지 못했습니다.")

    print(f"[INFO] 주보 이미지 {len(img_urls)}장 발견: {img_urls}")
    downloaded = [download_image(u, cookies) for u in img_urls]
    downloaded[0].save("images/raw_original.jpg", format="JPEG", quality=85)

    pages = split_into_4_pages(downloaded)
    for idx, pg in enumerate(pages, start=1):
        out_path = f"images/page{idx}.png"
        pg.save(out_path, format="PNG", optimize=True)
        print(f"[INFO] 저장 완료: {out_path} ({pg.size[0]}x{pg.size[1]})")

    meta = {
        "title": title_text,
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "source_url": BOARD_URL,
        "pages": [
            {"id": 1, "label": "1. 예배순서", "file": "images/page1.png"},
            {"id": 2, "label": "2. 교회소식", "file": "images/page2.png"},
            {"id": 3, "label": "3. 사랑방·예물", "file": "images/page3.png"},
            {"id": 4, "label": "4. 봉사안내", "file": "images/page4.png"},
        ],
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("[INFO] data.json 업데이트 완료")


if __name__ == "__main__":
    main()
