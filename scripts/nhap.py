#!/usr/bin/env python3
"""Tools for caption drafts in nhap/.

Commands:
  kiem-tra   check image credit, length, emoji, hashtags, banned phrases and source line; list numbers to verify
  luu-goc    copy new drafts to nhap/.goc/ (never overwrites an existing original)
  so-sanh    show what the user changed compared with nhap/.goc/
  xem-thu    build xem-thu.html, a Facebook-like preview of all drafts
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NHAP = ROOT / "nhap"
GOC = NHAP / ".goc"
BAN = {"Bản ngắn": (1, 79), "Bản kể chuyện": (120, 180)}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF]")


def doc(path):
    """Parse one draft into (metadata, {version name: text})."""
    s = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n(.*)", s, re.S)
    if not m:
        raise ValueError("thiếu phần đầu file giữa hai dòng ---")
    meta = dict(re.findall(r"^(\w+):[ \t]*(.*)$", m.group(1), re.M))
    phan = re.split(r"^## (.+)$", m.group(2), flags=re.M)
    return meta, {phan[i].strip(): phan[i + 1].strip() for i in range(1, len(phan), 2)}


def than_bai(text):
    """Caption body without the source line and the hashtag line."""
    return "\n".join(d for d in text.split("\n") if not re.match(r"\s*(Nguồn:|#\w)", d)).strip()


def dem_tu(text):
    return len([t for t in than_bai(text).split() if re.search(r"\w", t)])


def tu_cam():
    s = (ROOT / "giong-van.md").read_text(encoding="utf-8")
    return [t.lower() for d in s.split("\n") if d.startswith("- Tránh:") for t in re.findall(r'"([^"]+)"', d)]


def cac_nhap():
    return sorted(NHAP.glob("*.md"))


def lenh_kiem_tra():
    cam = tu_cam()
    so_loi = 0
    for f in cac_nhap():
        try:
            meta, ban = doc(f)
        except ValueError as e:
            print(f"{f.name}\n  LỖI {e}")
            so_loi += 1
            continue
        print(f.name)
        if not meta.get("anh"):
            print("  chưa có ảnh")
        elif not (ROOT / meta["anh"]).is_file() or not meta.get("nguon_anh"):
            print("  LỖI thiếu file ảnh hoặc thiếu nguon_anh")
            so_loi += 1
        for ten, (it, nhieu) in BAN.items():
            t = ban.get(ten)
            if not t:
                print(f"  LỖI thiếu {ten}")
                so_loi += 1
                continue
            loi = []
            n = dem_tu(t)
            if not it <= n <= nhieu:
                loi.append(f"{n} từ, cần {it}-{nhieu}")
            if len(EMOJI.findall(t)) > 2:
                loi.append("quá 2 emoji")
            if len(re.findall(r"(?<!\S)#\w+", t)) > 3:
                loi.append("quá 3 hashtag")
            if not re.search(r"^Nguồn:.*https?://", t, re.M):
                loi.append("thiếu dòng Nguồn có link")
            loi += [f'có từ cần tránh "{c}"' for c in cam if c in t.lower()]
            so = re.findall(r"\d[\d.,/:x-]*\d|\d", than_bai(t))
            print(f"  {'LỖI' if loi else 'ok '} {ten}: {n} từ | số cần đối chiếu: {', '.join(so) or 'không có'}"
                  + "".join(f"\n      - {x}" for x in loi))
            so_loi += len(loi)
    print(f"\n{len(cac_nhap())} file, {so_loi} lỗi")
    return 1 if so_loi else 0


def lenh_luu_goc():
    GOC.mkdir(parents=True, exist_ok=True)
    for f in cac_nhap():
        dich = GOC / f.name
        if dich.exists():
            print(f"giữ nguyên  {f.name}")
        else:
            dich.write_bytes(f.read_bytes())
            print(f"đã lưu      {f.name}")


def lenh_so_sanh():
    khac = 0
    for f in cac_nhap():
        goc = GOC / f.name
        if not goc.exists():
            print(f"{f.name}: chưa có bản gốc trong .goc")
            continue
        cu, moi = doc(goc)[1], doc(f)[1]
        for ten in BAN:
            a, b = cu.get(ten, "").split("\n"), moi.get(ten, "").split("\n")
            if a != b:
                khac += 1
                print(f"=== {f.name} | {ten}")
                print("\n".join(list(difflib.unified_diff(a, b, "gốc", "đã sửa", lineterm="", n=0))[2:]))
    print(f"\n{khac} bản đã sửa" if khac else "Chưa có bản nào được sửa.")


def lenh_xem_thu():
    bai = []
    for f in cac_nhap():
        meta, ban = doc(f)
        bai.append({"file": f"nhap/{f.name}", "meta": meta,
                    "ban": [{"ten": t, "chu": ban[t], "tu": dem_tu(ban[t])} for t in BAN if t in ban]})
    bai.sort(key=lambda b: (b["meta"].get("y_tuong", "")[:10],
                            int((re.findall(r"\d+$", b["meta"].get("y_tuong", "")) or ["0"])[0])))
    # "<" is escaped so draft text can never close the script tag
    du_lieu = json.dumps(bai, ensure_ascii=False).replace("<", "\\u003c")
    mau = (ROOT / "scripts" / "xem_thu_mau.html").read_text(encoding="utf-8")
    ra = ROOT / "xem-thu.html"
    ra.write_text(mau.replace("__DU_LIEU__", du_lieu), encoding="utf-8")
    print(f"{len(bai)} bài -> {ra}")


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to cp1252
        s.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lenh = {"kiem-tra": lenh_kiem_tra, "luu-goc": lenh_luu_goc, "so-sanh": lenh_so_sanh, "xem-thu": lenh_xem_thu}
    p.add_argument("lenh", choices=lenh)
    return lenh[p.parse_args().lenh]() or 0


if __name__ == "__main__":
    sys.exit(main())
