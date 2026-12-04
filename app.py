#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""六级翻译笔记 · 本地勾选收录服务"""
import json
import os
import re
import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "data.json")
NOTE_FILE = os.path.join(BASE, "notes.md")
INDEX_FILE = os.path.join(BASE, "index.html")
SENT_FILE = os.path.join(BASE, "sentences.json")
WORD_FILE = os.path.join(BASE, "words.json")
ESSAY_FILE = os.path.join(BASE, "essays.json")

START = "<!-- AUTO:START -->"
END = "<!-- AUTO:END -->"

HEADER = """# 六级翻译笔记

> 本文件的「已收录」区块由本地页面自动写入（http://127.0.0.1:8765）。
> 手动改这个区块会在下次保存时被覆盖；想长期保留的内容写在区块外面。

"""


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def index_items(data):
    m = {}
    for g in data:
        for it in g["items"]:
            m[it["id"]] = it
    return m


def read_saved():
    """返回 {id: 收录日期}"""
    if not os.path.exists(NOTE_FILE):
        return {}
    with open(NOTE_FILE, "r", encoding="utf-8") as f:
        txt = f.read()
    m = re.search(re.escape(START) + r"(.*?)" + re.escape(END), txt, re.S)
    if not m:
        return {}
    block = m.group(1)
    saved = {}
    # 逐条解析
    for hit in re.finditer(r"<!-- id:([A-Za-z0-9]+) -->(.*?)(?=<!-- id:|\Z)", block, re.S):
        iid, body = hit.group(1), hit.group(2)
        d = re.search(r"收录：(\d{4}-\d{2}-\d{2})", body)
        saved[iid] = d.group(1) if d else datetime.date.today().isoformat()
    return saved


TAG_ICON = {
    "稳": "🏅",
    "加分": "⭐",
    "亮点": "✨",
    "慎用": "⚠️",
}

TAG_ORDER = {"稳": 0, "加分": 1, "亮点": 2, "慎用": 3}


def render_block(data, saved):
    idx = index_items(data)
    lines = []
    total = 0
    for g in data:
        sel = [it for it in g["items"] if it["id"] in saved]
        if not sel:
            continue
        sel.sort(key=lambda it: (TAG_ORDER.get(it.get("tag", ""), 9), it["id"]))
        lines.append("### %s %s" % (g["key"], g["title"]) if g.get("key") else "### " + g["title"])
        lines.append("")
        for it in sel:
            total += 1
            tag = it.get("tag", "")
            lines.append("<!-- id:%s -->" % it["id"])
            lines.append("#### ✅ %s · `%s`" % (it["id"], it["en"]))
            lines.append("")
            lines.append("- **中文**：%s" % it["zh"])
            if it.get("pos"):
                lines.append("- **词性**：%s" % it["pos"])
            lines.append("- **侧重**：%s" % it["brief"])
            lines.append("- **后接宾语**：%s" % it["obj"])
            lines.append("- **例句**：")
            for n, eg in enumerate(it.get("egs") or [it.get("eg", "")], 1):
                lines.append("  %d. %s" % (n, eg))
            lines.append("- **详解**：%s" % it["detail"])
            lines.append("- **标签**：%s %s" % (TAG_ICON.get(tag, ""), tag))
            lines.append("- **收录**：%s" % saved[it["id"]])
            lines.append("")
        lines.append("")
    if total == 0:
        lines.append("_（还没有收录任何表达，去页面勾选吧）_")
        lines.append("")
    return "\n".join(lines), total


def write_note(data, saved):
    block, total = render_block(data, saved)
    body = HEADER + "## 已收录（%d 条）\n\n" % total + START + "\n" + block + "\n" + END + "\n"
    # 保留区块外的手工内容
    tail = ""
    if os.path.exists(NOTE_FILE):
        with open(NOTE_FILE, "r", encoding="utf-8") as f:
            old = f.read()
        m = re.search(re.escape(END) + r"(.*)$", old, re.S)
        if m:
            tail = m.group(1)
    with open(NOTE_FILE, "w", encoding="utf-8") as f:
        f.write(body + tail)
    return total


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            with open(INDEX_FILE, "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif path == "/api/items":
            data = load_data()
            self._send(200, json.dumps(
                {"groups": data, "saved": read_saved()}, ensure_ascii=False))
        elif path == "/api/state":
            data = load_data()
            saved = read_saved()
            self._send(200, json.dumps({"saved": saved, "count": len(saved)}, ensure_ascii=False))
        elif path == "/api/sentences":
            sents = []
            if os.path.exists(SENT_FILE):
                with open(SENT_FILE, "r", encoding="utf-8") as f:
                    sents = json.load(f)
            self._send(200, json.dumps({"sentences": sents}, ensure_ascii=False))
        elif path == "/api/words":
            words = []
            if os.path.exists(WORD_FILE):
                with open(WORD_FILE, "r", encoding="utf-8") as f:
                    words = json.load(f)
            self._send(200, json.dumps({"words": words}, ensure_ascii=False))
        elif path == "/api/essays":
            essays = []
            if os.path.exists(ESSAY_FILE):
                with open(ESSAY_FILE, "r", encoding="utf-8") as f:
                    essays = json.load(f)
            self._send(200, json.dumps({"essays": essays}, ensure_ascii=False))
        elif path == "/note":
            if os.path.exists(NOTE_FILE):
                with open(NOTE_FILE, "r", encoding="utf-8") as f:
                    self._send(200, f.read(), "text/plain; charset=utf-8")
            else:
                self._send(404, "还没有笔记")
        elif path.startswith("/previews/"):
            rel = path[len("/previews/"):]
            if ".." in rel or rel.startswith("/"):
                self._send(404, "nope")
                return
            fp = os.path.join(BASE, "previews", rel) if rel else os.path.join(BASE, "previews", "index.html")
            if os.path.isfile(fp):
                with open(fp, "rb") as f:
                    self._send(200, f.read(), "text/html; charset=utf-8")
            else:
                self._send(404, "not found")
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            payload = {}
        ids = [str(x) for x in (payload.get("ids") or [])]
        data = load_data()
        valid = index_items(data)
        saved = read_saved()
        today = datetime.date.today().isoformat()

        if path == "/api/save":
            added = []
            for i in ids:
                if i in valid and i not in saved:
                    saved[i] = today
                    added.append(i)
            total = write_note(data, saved)
            self._send(200, json.dumps(
                {"ok": True, "added": added, "total": total, "saved": saved}, ensure_ascii=False))
        elif path == "/api/remove":
            removed = []
            for i in ids:
                if i in saved:
                    saved.pop(i, None)
                    removed.append(i)
            total = write_note(data, saved)
            self._send(200, json.dumps(
                {"ok": True, "removed": removed, "total": total, "saved": saved}, ensure_ascii=False))
        elif path == "/api/clearlog":
            write_note(data, saved)
            self._send(200, json.dumps({"ok": True}, ensure_ascii=False))
        else:
            self._send(404, json.dumps({"error": "not found"}))


def main():
    port = int(os.environ.get("PORT", "8765"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("serving on http://127.0.0.1:%d" % port, flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
