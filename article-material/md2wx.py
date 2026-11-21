#!/usr/bin/env python3
"""把 noodle-上手实录.md 转成微信公众号可粘贴的 HTML。
内联样式（公众号会剥离 <style> 标签），图片内嵌 base64。"""
import base64
import html
import os
import re
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "noodle-上手实录.md")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "noodle-上手实录-公众号版.html")
IMG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")

MIME = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif"}


def img_data_uri(path):
    ext = path.rsplit(".", 1)[-1].lower()
    mime = MIME.get(ext, "image/png")
    with open(path, "rb") as f:
        return f"data:{mime};base64,{base64.b64encode(f.read()).decode()}"


def inline(text):
    """行内元素：代码、加粗、链接、图片占位不处理（图片独立成段）。"""
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`",
                  r'<code style="background:#f2f4f7;color:#c7254e;padding:2px 5px;'
                  r'border-radius:3px;font-size:14px;font-family:Menlo,Consolas,monospace;">\1</code>',
                  text)
    text = re.sub(r"\*\*([^*]+)\*\*",
                  r'<strong style="color:#111;">\1</strong>', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
                  r'<a href="\2" style="color:#1a73e8;">\1</a>', text)
    return text


P_STYLE = 'font-size:15px;color:#3f3f3f;line-height:1.85;letter-spacing:.3px;margin:14px 0;text-align:justify;'
H2_STYLES = [
    'margin:34px 0 16px;font-size:17.5px;font-weight:bold;color:#111;line-height:1.5;',
    'margin:34px 0 16px;font-size:17.5px;font-weight:bold;color:#111;line-height:1.5;',
]


def h2_block(num, title):
    return (
        f'<h2 style="margin:38px 0 6px;">'
        f'<section style="display:flex;align-items:center;">'
        f'<section style="background:#111;color:#fff;font-size:13px;font-weight:bold;'
        f'padding:3px 10px;border-radius:4px 0 0 4px;">{num}</section>'
        f'<section style="background:#ffd60a;color:#111;font-size:15.5px;font-weight:bold;'
        f'padding:3px 12px;border-radius:0 4px 4px 0;">{title}</section>'
        f'</section></h2>'
    )


def render_code(code, lang=""):
    rows = []
    for line in code.rstrip("\n").split("\n"):
        line = line or ""
        rows.append(
            f'<section style="font-size:12.5px;line-height:1.7;color:#24292e;'
            f'font-family:Menlo,Consolas,monospace;white-space:pre-wrap;word-break:break-all;">'
            f'{html.escape(line) or "&nbsp;"}</section>'
        )
    return (
        '<section style="background:#f6f8fa;border-radius:6px;padding:12px 14px;margin:14px 0;'
        'border:1px solid #e1e4e8;">'
        f'<section style="font-size:11px;color:#8b949e;margin-bottom:6px;'
        f'font-family:Menlo,monospace;">{html.escape(lang) if lang else "CODE"}</section>'
        + "".join(rows) + "</section>"
    )


def render_image(uri, caption):
    cap = (
        f'<section style="text-align:center;font-size:12.5px;color:#888;'
        f'margin:6px 0 18px;line-height:1.6;">{inline(caption)}</section>'
        if caption else ""
    )
    return (
        '<section style="text-align:center;margin:18px 0 4px;">'
        f'<img src="{uri}" style="max-width:100%;border-radius:6px;'
        'box-shadow:0 2px 12px rgba(0,0,0,.12);"/>'
        "</section>" + cap
    )


def render_quote(inner):
    return (
        '<section style="border-left:4px solid #ffd60a;background:#fffbe6;'
        'padding:10px 14px;margin:16px 0;border-radius:0 6px 6px 0;">'
        f'<p style="{P_STYLE}margin:0;">{inner}</p></section>'
    )


def render_list(items, ordered):
    out = []
    for i, it in enumerate(items, 1):
        prefix = f"{i}. " if ordered else "• "
        out.append(
            f'<section style="{P_STYLE}margin:8px 0 8px 4px;padding-left:2px;">'
            f'<span style="color:#111;font-weight:bold;">{prefix}</span>{it}</section>'
        )
    return "".join(out)


def main():
    with open(SRC, encoding="utf-8") as f:
        md = f.read()

    lines = md.split("\n")
    body = []
    i = 0
    h2n = 0
    para = []

    def flush_para():
        if para:
            text = inline(" ".join(para).strip())
            if text:
                body.append(f'<p style="{P_STYLE}">{text}</p>')
            para.clear()

    while i < len(lines):
        line = lines[i]
        s = line.strip()

        # 图片
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", s)
        if m:
            flush_para()
            img_path = os.path.join(os.path.dirname(SRC), m.group(2))
            body.append(render_image(img_data_uri(img_path), m.group(1)))
            i += 1
            continue

        # 代码块
        if s.startswith("```"):
            flush_para()
            lang = s[3:].strip()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            body.append(render_code("\n".join(code_lines), lang))
            continue

        # 标题
        if s.startswith("## "):
            flush_para()
            h2n += 1
            title = inline(s[3:].strip())
            # 拆分中英文编号，如 "一、Noodle 是个啥？"
            mm = re.match(r"^(【[^】]+】|[一二三四五六七八九十]+、)\s*(.*)$", s[3:].strip())
            if mm:
                body.append(h2_block(mm.group(1), inline(mm.group(2))))
            else:
                body.append(
                    f'<h2 style="{H2_STYLES[0]}">'
                    f'<span style="border-bottom:3px solid #ffd60a;padding-bottom:4px;">{title}</span></h2>'
                )
            i += 1
            continue

        if s.startswith("### "):
            flush_para()
            body.append(
                f'<h3 style="margin:26px 0 12px;font-size:15.5px;color:#111;font-weight:bold;">'
                f'<span style="color:#c7254e;">▎</span>{inline(s[4:].strip())}</h3>'
            )
            i += 1
            continue

        if s.startswith("# "):
            flush_para()
            body.append(
                f'<h1 style="margin:8px 0 20px;font-size:21px;font-weight:bold;'
                f'color:#111;line-height:1.5;text-align:center;">{inline(s[2:].strip())}</h1>'
            )
            i += 1
            continue

        # 引用
        if s.startswith("> "):
            flush_para()
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].strip())
                i += 1
            body.append(render_quote(inline(" ".join(quote_lines))))
            continue

        # 列表
        if re.match(r"^[-*] ", s) or re.match(r"^\d+\. ", s):
            flush_para()
            ordered = bool(re.match(r"^\d+\. ", s))
            items = []
            while i < len(lines):
                t = lines[i].strip()
                if ordered and re.match(r"^\d+\. ", t):
                    items.append(re.sub(r"^\d+\. ", "", t))
                elif not ordered and re.match(r"^[-*] ", t):
                    items.append(re.sub(r"^[-*] ", "", t))
                else:
                    break
                i += 1
            body.append(render_list([inline(x) for x in items], ordered))
            continue

        # 分隔线
        if s == "---":
            flush_para()
            body.append(
                '<section style="border-top:1px dashed #d0d7de;margin:26px 0;"></section>'
            )
            i += 1
            continue

        # 空行
        if not s:
            flush_para()
            i += 1
            continue

        para.append(s)
        i += 1

    flush_para()

    wrapper = (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        "<title>Noodle 上手实录</title></head>"
        '<body style="margin:0;padding:0;background:#fff;">'
        '<section id="js_content" style="max-width:677px;margin:0 auto;padding:28px 18px;'
        'font-family:-apple-system,BlinkMacSystemFont,"Helvetica Neue",'
        '"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;">'
        + "".join(body) +
        '<section style="text-align:center;color:#999;font-size:12.5px;margin-top:34px;">'
        "— 完 —</section></section></body></html>"
    )

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(wrapper)
    size_mb = os.path.getsize(OUT) / 1048576
    print(f"OK -> {OUT}  ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
