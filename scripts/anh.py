#!/usr/bin/env python3
"""Get illustration images for drafts. Always record the credit in the draft's `nguon_anh`.

Commands:
  liet-ke <page url>            list images on a page with caption/credit text
  tai <image url> <name>        download to anh/<name>.jpg   (--cat left,top,right,bottom as 0-1 fractions)
  chup <page url> <name>        fallback when downloading is refused: open the page in a normal
                                browser and screenshot its largest image (--chon "css" to pick one)

`chup` needs: pip install playwright && playwright install chromium
It does not log in, solve captchas or disguise itself. If the page still refuses, use another image.
"""
import argparse
import html
import io
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
THU_MUC = ROOT / "anh"
UA = {"User-Agent": "tim-y-tuong/1.0"}
RONG_TOI_DA = 2048
BO_QUA = re.compile(r"\.svg|logo|avatar|icon|pixel|gravatar|banner|/ads?/", re.I)


def link_hop_le(url):
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"link không hợp lệ: {url}")
    return url


def tai_ve(url):
    import requests
    r = requests.get(link_hop_le(url), headers=UA, timeout=25)
    if r.status_code in (401, 403, 429, 503):
        raise ValueError(f"trang chặn tải ({r.status_code}). Thử: python scripts/anh.py chup <link trang> <tên>")
    r.raise_for_status()
    return r


def luu(du_lieu, ten, cat=None):
    from PIL import Image
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ten):
        raise ValueError("tên ảnh phải không dấu, nối bằng gạch ngang")
    im = Image.open(io.BytesIO(du_lieu)).convert("RGB")
    if cat:
        t, tr, p, d = (float(x) for x in cat.split(","))
        im = im.crop((round(t * im.width), round(tr * im.height), round(p * im.width), round(d * im.height)))
    im.thumbnail((RONG_TOI_DA, RONG_TOI_DA))
    THU_MUC.mkdir(exist_ok=True)
    ra = THU_MUC / f"{ten}.jpg"
    im.save(ra, quality=90)
    print(f"anh/{ra.name}  {im.width}x{im.height}")


def chu(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def lenh_liet_ke(a):
    s = tai_ve(a.url).text
    thay = set()

    def in_ra(u, mo_ta):
        u = urljoin(a.url, html.unescape(u))
        if u.startswith("http") and u not in thay and not BO_QUA.search(u):
            thay.add(u)
            print(f"{u}\n    {mo_ta[:200] or '(không có chú thích)'}")

    for t in re.findall(r"<meta\b[^>]*og:image[\"'][^>]*>", s):
        if m := re.search(r'content=["\']([^"\']+)', t):
            in_ra(m.group(1), "ảnh đại diện của bài")

    def cac_anh(doan):
        for t in re.findall(r"<img\b[^>]*>", doan):
            tt = dict((k.lower(), v) for k, v in re.findall(r'([\w-]+)=["\']([^"\']*)["\']', t))
            if u := tt.get("data-original") or tt.get("data-src") or tt.get("src"):
                yield u, chu(tt.get("alt", ""))

    for f in re.findall(r"(?is)<figure\b.*?</figure>", s):
        for u, alt in cac_anh(f):
            in_ra(u, chu(f) or alt)
    for u, alt in cac_anh(s):
        if len(thay) >= 25:
            break
        in_ra(u, alt)


def lenh_tai(a):
    luu(tai_ve(a.url).content, a.ten, a.cat)


def lenh_chup(a):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
            r = pg.goto(link_hop_le(a.url), wait_until="domcontentloaded", timeout=30000)
            if r and r.status >= 400:
                raise ValueError(f"trình duyệt cũng bị chặn ({r.status}). Bỏ ảnh này, tìm ảnh ở trang khác")
            pg.wait_for_timeout(2500)
            if a.chon:
                o = pg.locator(a.chon).first
            else:
                i = pg.evaluate("""() => { const d = [...document.images].map((e, i) => {
                    const r = e.getBoundingClientRect(); return [r.width * r.height, i]; });
                    d.sort((x, y) => y[0] - x[0]); return d.length && d[0][0] > 60000 ? d[0][1] : -1; }""")
                if i < 0:
                    raise ValueError("không thấy ảnh đủ lớn trên trang")
                o = pg.locator("img").nth(i)
            o.scroll_into_view_if_needed(timeout=8000)
            pg.wait_for_timeout(1000)
            anh = o.screenshot(timeout=15000)
        finally:
            b.close()
    luu(anh, a.ten, a.cat)


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
        s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="lenh", required=True)
    for ten in ("liet-ke", "tai", "chup"):
        q = sub.add_parser(ten)
        q.add_argument("url")
        if ten != "liet-ke":
            q.add_argument("ten")
            q.add_argument("--cat")
        if ten == "chup":
            q.add_argument("--chon")
    a = p.parse_args()
    try:
        {"liet-ke": lenh_liet_ke, "tai": lenh_tai, "chup": lenh_chup}[a.lenh](a)
    except Exception as e:
        print(f"LỖI {str(e)[:300]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
