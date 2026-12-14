# -*- coding: utf-8 -*-
"""编译脚本：南史（唐·李延寿 撰）
八十卷，纪传体。
"""
import re, os, sys, subprocess

CN_NUM = {"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}

def cn2int(s):
    units = {"十": 10, "百": 100, "千": 1000}
    s = s.replace("零", "").replace("〇", "")
    result, pending = 0, 0
    for ch in s:
        if ch in units:
            base = units[ch]
            if pending: result += pending * base; pending = 0
            else: result += base
        elif ch in CN_NUM: pending = CN_NUM[ch]
        else: return None
    return result + pending

def cn_num(n):
    digits = "零一二三四五六七八九"
    if n == 0: return "零"
    if n < 10: return digits[n]
    if n < 20: return "十" + (digits[n % 10] if n % 10 else "")
    if n < 100:
        t, o = n // 10, n % 10
        return digits[t] + "十" + (digits[o] if o else "")
    h, r = n // 100, n % 100
    result = digits[h] + "百"
    if r == 0: return result
    if r < 10: return result + "零" + digits[r]
    if r < 20: return result + "一十" + (digits[r % 10] if r % 10 else "")
    t, o = r // 10, r % 10
    return result + digits[t] + "十" + (digits[o] if o else "")
    if n < 10000:
        th, r = n // 1000, n % 1000
        result = digits[th] + "千"
        if r == 0: return result
        if r < 10: return result + "零" + digits[r]
        if r < 100:
            t, o = r // 10, r % 10
            if t == 0: return result + "零" + digits[o]
            return result + digits[t] + "十" + (digits[o] if o else "")
        h, r2 = r // 100, r % 100
        result += digits[h] + "百"
        if r2 == 0: return result
        if r2 < 10: return result + "零" + digits[r2]
        if r2 < 20: return result + "一十" + (digits[r2 % 10] if r2 % 10 else "")
        t, o = r2 // 10, r2 % 10
        return result + digits[t] + "十" + (digits[o] if o else "")
    return str(n)

def to_judu(s):
    for ch in "\u201c\u201d\u2018\u2019": s = s.replace(ch, "")
    s = s.replace("《", "").replace("》", "")
    s = s.replace("（", "").replace("）", "")
    s = s.replace("(", "").replace(")", "")
    s = s.replace("…", "")
    s = s.replace("；", "、")
    s = s.replace("：", "。")
    s = s.replace("！", "。")
    s = s.replace("？", "。")
    s = s.replace("，", "、")
    return s

def tex_escape(s):
    s = s.replace("\\", r"\textbackslash{}")
    for ch, rep in (("#", r"\#{}"), ("%", r"\%{}"), ("&", r"\&{}"), ("_", r"\_{}"),
                    ("{", r"\{}"), ("}", r"\}"), ("$", r"\$"),
                    ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        s = s.replace(ch, rep)
    return s

SRC = r"C:\Users\Administrator\Desktop\LaTex\南史(1).txt"
OUTDIR = r"C:\Users\Administrator\Desktop\LaTex\南史"
BOOK_NAME = "南史"
AUTHOR = "唐·李延寿　撰"
DISPLAY_PREFIX = "南史"

VOL_MARKER = re.compile(r"^卷([一二三四五六七八九十百千零〇]+)$")

def parse_volumes(text):
    lines = text.split("\n")
    vols = {}
    cur_no, cur = None, []
    for ln in lines:
        s = ln.strip()
        m = VOL_MARKER.match(s)
        if m:
            n = cn2int(m.group(1))
            if cur_no is not None:
                vols[cur_no] = cur
            cur_no, cur = n, []
            continue
        if cur_no is None: continue
        body = s.lstrip("　").strip()
        if body: cur.append(body)
    if cur_no is not None:
        vols[cur_no] = cur
    return vols

HEADER_TEMPLATE = r"""\documentclass{zhvt-classic}

\usepackage{xcolor}
\usepackage{tikz}
\usepackage{graphicx}
\definecolor{sealbrown}{HTML}{874434}
\ExplSyntaxOn
\color_set:nnn { sealbrown } { HTML } { 874434 }
\ExplSyntaxOff

\zhvtset{
  grid color       = sealbrown,
  main font        = GenRyuMin2TW-SB,
  main font path   = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\title{__BOOK_NAME__}[__DISPLAY__][2.2]\author{__AUTHOR__}
\maker{闲叟漫記·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}
\xeCJKDeclareCharClass{CJK}{"25A0}
\xeCJKDeclareCharClass{CJK}{"25CB}
\xeCJKDeclareCharClass{CJK}{"25CE}
\xeCJKDeclareCharClass{CJK}{"2500}
\xeCJKDeclareCharClass{CJK}{"2506}
\xeCJKDeclareCharClass{CJK}{"3013}
\xeCJKDeclareCharClass{CJK}{"3016,"3017}
\xeCJKDeclareCharClass{CJK}{"3005}
\xeCJKDeclareCharClass{CJK}{"2237}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } { \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png } }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{sealbrown} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
    { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number } { \color{sealbrown}\vbox{\vskip 9.2pt\hbox to \l__zhvt_shukou_chapter_title_height_dim{\hfil\fontsize{16pt}{16pt}\selectfont \zhnum { page }\hfil}} }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

% ===== 目录 =====
\gridall
__TOC__

% ===== 封面 =====
\clearpage
\ExplSyntaxOn
\tl_set:Nn \l__zhvt_chapter_title_tl { __FIRST_VOL__ }
\tl_set:Nn \l__zhvt_title_display_tl { __FIRST_VOL__ }
\ExplSyntaxOff
\maketitle
"""

def build_tex(vols, split_size=None, book_name=BOOK_NAME):
    vol_nums = sorted(vols.keys())
    n_vols = len(vol_nums)
    lo, hi = vol_nums[0], vol_nums[-1]

    display = "%s　卷%s至卷%s" % (DISPLAY_PREFIX, cn_num(lo), cn_num(hi))

    toc_lines = []
    toc_lines.append("\\par\\hspace{3.5em}%s　凡%s卷" % (book_name, cn_num(n_vols)))
    for n in vol_nums:
        toc_lines.append("\\par\\hspace{3.5em}卷第%s" % cn_num(n))
    toc_lines.append("\\par\\hspace{3.5em}凡%s卷　卷%s至卷%s" % (cn_num(n_vols), cn_num(lo), cn_num(hi)))
    toc_str = "\n".join(toc_lines)

    first_vol = "卷第%s" % cn_num(lo)

    header = (HEADER_TEMPLATE
              .replace("__BOOK_NAME__", book_name)
              .replace("__DISPLAY__", display)
              .replace("__AUTHOR__", AUTHOR)
              .replace("__TOC__", toc_str)
              .replace("__FIRST_VOL__", first_vol))

    if split_size is None:
        total_chars = sum(len(re.findall(r"[\u4e00-\u9fff]", p)) for paras in vols.values() for p in paras)
        if n_vols > 60 or total_chars > 2000000:
            split_size = max(30, n_vols // 3)
        else:
            split_size = n_vols

    parts_list = []
    for i in range(0, n_vols, split_size):
        chunk_nums = vol_nums[i:i+split_size]
        chunk_vols = {n: vols[n] for n in chunk_nums}
        parts = [header]
        for n in chunk_nums:
            paras = chunk_vols[n]
            title_str = "卷第%s" % cn_num(n)
            parts.append("\\chapter{%s}" % title_str)
            for p in paras:
                p = to_judu(p)
                p = tex_escape(p)
                parts.append("\\hspace*{2em}%s\\\\" % p)
            parts.append("\\par")
        parts.append("\\end{document}")

        jobname = "%s_%d" % (book_name, i // split_size + 1)
        tex_path = os.path.join(OUTDIR, "%s.tex" % jobname)
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write("\n".join(parts))

        print("  tex: %s (%d字节)" % (tex_path, os.path.getsize(tex_path)), flush=True)
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                            "-jobname=" + jobname, tex_path], capture_output=True)
        log_path = os.path.join(OUTDIR, "%s.log" % jobname)
        log = open(log_path, encoding="utf-8", errors="ignore").read()
        errs = len(re.findall(r"^! ", log, re.M))
        print("  %s: 错误=%d" % (jobname, errs), flush=True)
        if not errs:
            pdf_path = os.path.join(OUTDIR, "%s.pdf" % jobname)
            if os.path.exists(pdf_path):
                print("  ✓ %s: %d字节" % (jobname, os.path.getsize(pdf_path)), flush=True)
        parts_list.append((jobname, errs))

    return parts_list

def merge_pdfs(parts_list, book_name=BOOK_NAME):
    from pypdf import PdfWriter, PdfReader

    pdf_parts = [os.path.join(OUTDIR, "%s.pdf" % jn) for jn, _ in parts_list]
    output = os.path.join(OUTDIR, "%s.pdf" % book_name)

    writer = PdfWriter()
    total_pages = 0
    for p in pdf_parts:
        if not os.path.exists(p):
            print("  ⚠ 缺少: %s" % p)
            continue
        reader = PdfReader(p)
        n = len(reader.pages)
        total_pages += n
        print("  %s: %d pages" % (os.path.basename(p), n))
        for page in reader.pages:
            writer.add_page(page)

    with open(output, "wb") as f:
        writer.write(f)
    print("  合并: %s (%d pages, %d bytes)" % (book_name, total_pages, os.path.getsize(output)))

def make_cover(vols, book_name=BOOK_NAME):
    vol_nums = sorted(vols.keys())
    n_vols = len(vol_nums)
    lo, hi = vol_nums[0], vol_nums[-1]

    display = "%s　卷%s至卷%s" % (DISPLAY_PREFIX, cn_num(lo), cn_num(hi))

    toc_lines = []
    toc_lines.append("\\par\\hspace{3.5em}%s　凡%s卷" % (book_name, cn_num(n_vols)))
    for n in vol_nums:
        toc_lines.append("\\par\\hspace{3.5em}卷第%s" % cn_num(n))
    toc_lines.append("\\par\\hspace{3.5em}凡%s卷　卷%s至卷%s" % (cn_num(n_vols), cn_num(lo), cn_num(hi)))
    toc_str = "\n".join(toc_lines)

    first_vol = "卷第%s" % cn_num(lo)

    header = (HEADER_TEMPLATE
              .replace("__BOOK_NAME__", book_name)
              .replace("__DISPLAY__", display)
              .replace("__AUTHOR__", AUTHOR)
              .replace("__TOC__", toc_str)
              .replace("__FIRST_VOL__", first_vol))

    tex_path = os.path.join(OUTDIR, "%s_封面总目录.tex" % book_name)
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(header + "\n\\end{document}")

    r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                        "-jobname=%s_封面总目录" % book_name, tex_path], capture_output=True)
    log_path = os.path.join(OUTDIR, "%s_封面总目录.log" % book_name)
    log = open(log_path, encoding="utf-8", errors="ignore").read()
    errs = len(re.findall(r"^! ", log, re.M))
    if not errs:
        pdf_path = os.path.join(OUTDIR, "%s_封面总目录.pdf" % book_name)
        if os.path.exists(pdf_path):
            print("  ✓ 封面+目录: %d字节" % os.path.getsize(pdf_path))

def main():
    print("=== 南史 ===", flush=True)
    text = open(SRC, encoding="utf-8").read()

    vols = parse_volumes(text)
    print("  解析到卷: %d" % len(vols), flush=True)

    vol_nums = sorted(vols.keys())
    total_chars = 0
    for n in vol_nums:
        paras = vols[n]
        chars = sum(len(re.findall(r"[\u4e00-\u9fff]", p)) for p in paras)
        total_chars += chars
        print("  卷%s: %d段, %d汉字" % (cn_num(n), len(paras), chars), flush=True)
    print("  总汉字: %d" % total_chars, flush=True)

    # 全量编译：80卷，分3部分
    print("\n=== 全量编译（80卷，分3部分）===", flush=True)
    parts_list = build_tex(vols, split_size=27, book_name=BOOK_NAME)

    # 合并PDF
    if len(parts_list) > 1:
        print("\n=== 合并PDF ===", flush=True)
        merge_pdfs(parts_list, book_name=BOOK_NAME)

    # 生成封面+目录
    print("\n=== 生成封面+目录 ===", flush=True)
    make_cover(vols, book_name=BOOK_NAME)

    print("\n=== 全部完成 ===", flush=True)

if __name__ == "__main__":
    main()
