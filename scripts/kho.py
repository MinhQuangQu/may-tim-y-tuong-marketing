#!/usr/bin/env python3
"""Idea store: fetch RSS, keep a SQLite store, prevent duplicates.

Commands (JSON goes in through stdin, JSON comes out through stdout):
  lay --ngay 14   fetch `kieu: rss` sources, print a per-source status table
  them            add articles Claude found: [{url, tieu_de, tom_tat, nguon, ngay_dang}]
  moi             list unreviewed articles + campaign codes already chosen
  cap-nhat        set score/status/code: [{id|url, diem, trang_thai, ma_chien_dich}]
  chu-de          print the next rotating topic and advance the pointer
"""
import argparse
import calendar
import html
import json
import re
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "kho.db"
NGUON = ROOT / "nguon.yaml"
TIMEOUT = 15
USER_AGENT = "tim-y-tuong/1.0 (personal RSS reader)"
TRANG_THAI = ("moi", "loai", "chon", "da_viet", "da_dang")
DA_DUNG = ("chon", "da_viet", "da_dang")
TRACKING = re.compile(r"^(utm_.*|fbclid|gclid|mc_cid|mc_eid)$", re.I)


def chuan_hoa(url):
    """Normalize a link: drop tracking params, fragment and trailing slash."""
    p = urlsplit(url.strip())
    if p.scheme not in ("http", "https") or not p.netloc:
        raise ValueError(f"link không hợp lệ: {url!r}")
    query = urlencode([(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
                       if not TRACKING.match(k)])
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), query, ""))


def khoa(url):
    """Comparison key: http/https and www/non-www count as the same page."""
    return re.sub(r"^https?://(www\.)?", "", url)


def sach(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    return re.sub(r"\s+", " ", text).strip()


def mo_kho():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript("""
        CREATE TABLE IF NOT EXISTS bai (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL UNIQUE,
            tieu_de TEXT NOT NULL,
            tom_tat TEXT,
            nguon TEXT,
            ngay_dang TEXT,
            ngay_lay TEXT NOT NULL,
            ma_chien_dich TEXT,
            diem INTEGER,
            trang_thai TEXT NOT NULL DEFAULT 'moi'
        );
        CREATE TABLE IF NOT EXISTS cau_hinh (khoa TEXT PRIMARY KEY, gia_tri TEXT);
    """)
    return con


def cac_khoa(con):
    return {khoa(r["url"]): r["id"] for r in con.execute("SELECT id, url FROM bai")}


def them_bai(con, da_co, url, tieu_de, tom_tat, nguon, ngay_dang):
    """Insert one article. Returns (id, is_new)."""
    url = chuan_hoa(url)
    k = khoa(url)
    if k in da_co:
        return da_co[k], False
    cur = con.execute(
        "INSERT INTO bai (url, tieu_de, tom_tat, nguon, ngay_dang, ngay_lay) VALUES (?,?,?,?,?,?)",
        (url, sach(tieu_de), sach(tom_tat)[:1000], nguon, ngay_dang, date.today().isoformat()))
    da_co[k] = cur.lastrowid
    return cur.lastrowid, True


def doc_nguon():
    import yaml
    return yaml.safe_load(NGUON.read_text(encoding="utf-8"))


def tai_rss(url):
    """Download and parse one feed. TIMEOUT caps the whole download, not just each read."""
    import feedparser
    import requests

    het_gio = time.monotonic() + TIMEOUT
    du_lieu = bytearray()
    with requests.get(url, timeout=TIMEOUT, stream=True, headers={"User-Agent": USER_AGENT}) as r:
        r.raise_for_status()
        for khuc in r.iter_content(65536):
            du_lieu += khuc
            if time.monotonic() > het_gio:
                raise TimeoutError(f"quá {TIMEOUT} giây")
    bai = feedparser.parse(bytes(du_lieu)).entries
    if not bai:
        raise ValueError("không đọc được bài nào trong RSS")
    return bai


def lenh_lay(con, args):
    moc = datetime.now(timezone.utc) - timedelta(days=args.ngay)
    nguon = doc_nguon()["nguon"]
    rss = [n for n in nguon if n["kieu"] == "rss" and not n.get("bi_chan")]
    with ThreadPoolExecutor(max_workers=max(1, min(8, len(rss)))) as pool:
        viec = {n["ten"]: pool.submit(tai_rss, n["url"]) for n in rss}

    da_co = cac_khoa(con)
    bang = []
    for n in nguon:
        ten = n["ten"]
        if n.get("bi_chan"):
            bang.append((ten, "BỎ QUA", n["bi_chan"]))
            continue
        if n["kieu"] != "rss":
            bang.append((ten, "WEB", "Claude tự đọc bằng WebFetch"))
            continue
        try:
            trong_han = moi = 0
            for e in viec[ten].result():
                t = e.get("published_parsed") or e.get("updated_parsed")
                ngay = datetime.fromtimestamp(calendar.timegm(t), timezone.utc) if t else None
                if (ngay and ngay < moc) or not e.get("link") or not e.get("title"):
                    continue
                trong_han += 1
                try:
                    _, la_moi = them_bai(con, da_co, e.link, e.title, e.get("summary", ""), ten,
                                         ngay.date().isoformat() if ngay else None)
                    moi += la_moi
                except ValueError:
                    continue
            bang.append((ten, "OK", f"{trong_han} bài trong {args.ngay} ngày, {moi} bài mới"))
        except Exception as loi:  # one broken source must not stop the run
            bang.append((ten, "LỖI", str(loi)[:120]))
    con.commit()  # one commit for the whole run: each one waits for the disk
    rong = max(len(b[0]) for b in bang)
    for ten, tt, chi_tiet in bang:
        print(f"{ten:<{rong}}  {tt:<7}  {chi_tiet}")


def doc_stdin():
    du_lieu = json.loads(sys.stdin.read())
    return du_lieu if isinstance(du_lieu, list) else [du_lieu]


def lenh_them(con, args):
    da_co = cac_khoa(con)
    ket_qua = []
    for b in doc_stdin():
        try:
            if not b.get("tieu_de"):
                raise ValueError("thiếu tieu_de")
            id_, la_moi = them_bai(con, da_co, b["url"], b["tieu_de"], b.get("tom_tat"),
                                   b.get("nguon"), b.get("ngay_dang"))
            tt = con.execute("SELECT trang_thai FROM bai WHERE id=?", (id_,)).fetchone()[0]
            ket_qua.append({"id": id_, "moi_them": la_moi, "trang_thai": tt, "url": b["url"]})
        except (KeyError, ValueError) as loi:
            ket_qua.append({"loi": str(loi), "url": b.get("url")})
    con.commit()
    in_json(ket_qua)


def lenh_moi(con, args):
    ma = [r[0] for r in con.execute(
        f"SELECT DISTINCT ma_chien_dich FROM bai WHERE ma_chien_dich IS NOT NULL "
        f"AND trang_thai IN ({','.join('?' * len(DA_DUNG))}) ORDER BY 1", DA_DUNG)]
    bai = [{"id": r["id"], "tieu_de": r["tieu_de"], "tom_tat": (r["tom_tat"] or "")[:200],
            "nguon": r["nguon"], "ngay": r["ngay_dang"], "link": r["url"]}
           for r in con.execute("SELECT * FROM bai WHERE trang_thai='moi' "
                                "ORDER BY nguon, ngay_dang DESC, id")]
    print(json.dumps({"ma_da_chon": ma}, ensure_ascii=False))
    for b in bai:  # one article per line keeps the output compact
        print(json.dumps(b, ensure_ascii=False))


def lenh_cap_nhat(con, args):
    da_co = cac_khoa(con)
    loi = []
    xong = 0
    for c in doc_stdin():
        try:
            id_ = c.get("id") or da_co.get(khoa(chuan_hoa(c["url"])))
            r = con.execute("SELECT * FROM bai WHERE id=?", (id_,)).fetchone()
            if r is None:
                raise ValueError("không có bài này trong kho")
            tt = c.get("trang_thai", r["trang_thai"])
            ma = c.get("ma_chien_dich", r["ma_chien_dich"])
            if tt not in TRANG_THAI:
                raise ValueError(f"trạng thái lạ: {tt}")
            if ma and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ma):
                raise ValueError(f"mã chiến dịch phải không dấu, nối bằng gạch ngang: {ma}")
            if tt in DA_DUNG:
                if not ma:
                    raise ValueError("bài được chọn phải có ma_chien_dich")
                trung = con.execute(
                    f"SELECT id FROM bai WHERE ma_chien_dich=? AND id<>? "
                    f"AND trang_thai IN ({','.join('?' * len(DA_DUNG))})", (ma, id_, *DA_DUNG)).fetchone()
                if trung:
                    raise ValueError(f"trùng chiến dịch {ma} với bài id {trung[0]} đã chọn")
            con.execute("UPDATE bai SET diem=?, trang_thai=?, ma_chien_dich=? WHERE id=?",
                        (c.get("diem", r["diem"]), tt, ma, id_))
            xong += 1
        except (KeyError, ValueError) as e:
            loi.append({"bai": c.get("id") or c.get("url"), "loi": str(e)})
    con.commit()
    in_json({"da_cap_nhat": xong, "loi": loi})
    return 1 if loi else 0


def lenh_chu_de(con, args):
    ds = doc_nguon()["chu_de_xoay_vong"]
    r = con.execute("SELECT gia_tri FROM cau_hinh WHERE khoa='chu_de'").fetchone()
    i = int(r[0]) % len(ds) if r else 0
    con.execute("INSERT OR REPLACE INTO cau_hinh VALUES ('chu_de', ?)", (str(i + 1),))
    con.commit()
    print(ds[i])


def in_json(x):
    print(json.dumps(x, ensure_ascii=False, indent=1))


def main():
    for s in (sys.stdin, sys.stdout, sys.stderr):  # Windows consoles default to cp1252
        s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="lenh", required=True)
    lay = sub.add_parser("lay")
    lay.add_argument("--ngay", type=int, default=14)
    for ten in ("them", "moi", "cap-nhat", "chu-de"):
        sub.add_parser(ten)
    args = p.parse_args()
    ham = {"lay": lenh_lay, "them": lenh_them, "moi": lenh_moi,
           "cap-nhat": lenh_cap_nhat, "chu-de": lenh_chu_de}[args.lenh]
    con = mo_kho()
    try:
        return ham(con, args) or 0
    finally:
        con.close()


if __name__ == "__main__":
    sys.exit(main())
