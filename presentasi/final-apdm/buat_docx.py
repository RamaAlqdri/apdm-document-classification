"""Google Docs draft of the report: laporan.tex -> laporan-sementara-gdocs.docx (needs pandoc).

    ../../venv/bin/python buat_docx.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def args(s, i, n):
    """The n brace groups starting at s[i], and the index after them."""
    out = []
    for _ in range(n):
        while s[i].isspace():
            i += 1
        assert s[i] == "{", s[i - 40:i + 20]
        depth, j = 1, i + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0) if s[j - 1] != "\\" else 0
            j += 1
        out.append(s[i + 1:j - 1])
        i = j
    return out, i


def expand(s, macro, n, fn):
    while (i := s.find("\\" + macro + "{")) >= 0:
        a, j = args(s, i + len(macro) + 1, n)
        s = s[:i] + fn(*a) + s[j:]
    return s


def read(name):
    p = HERE / name
    s = (p if p.suffix else p.with_suffix(".tex")).read_text()
    return re.sub(r"\\input\{([^}]+)\}", lambda m: "PIPELINE" if m[1] == "pipeline" else read(m[1]), s)


src = read("laporan.tex")
profil = HERE / "profil.tex"  # local only: biographies and photos
src = src.replace(r"\InputIfFileExists{profil}{}{}", profil.read_text() if profil.exists() else "")
src = src[src.index(r"\section*{Ringkasan}"):src.index(r"\printbibliography")]
src = re.sub(r"\\newcommand\{\\isi\}.*?(?=\\section\{Profil)", "", src, flags=re.S)
labels, count = {}, {"Tabel": 0, "Gambar": 0}


def caption(kind, label, text):
    count[kind] += 1
    labels[label] = count[kind]
    return "\n\n\\textbf{%s %d. %s}\n\n" % (kind, count[kind], text)


def figure(label, text, body):
    name = re.search(r"grafik-\w+", body)
    path = f"gambar/{name[0]}.png" if name else "pipeline.png"
    return "\n\n\\includegraphics[width=14cm]{%s}\n" % path + caption("Gambar", label, text)


# floats in document order, so the numbers match the PDF
while m := re.search(r"\\(tabel|gambar)\{(?=tab:|fig:)", src):
    a, j = args(src, m.end() - 1, 4 if m[1] == "tabel" else 3)
    new = (caption("Tabel", a[0], a[1]) + a[2] + "\n\nSumber: " + a[3] + "\n\n") if m[1] == "tabel" else figure(*a)
    src = src[:m.start()] + new + src[j:]
src = re.sub(r"\\ref\{([^}]+)\}", lambda m: str(labels[m[1]]), src)
src = expand(src, "profil", 5, lambda foto, nama, nim, bio, peran:
             "\n\\subsection*{%s}\n\n\\includegraphics[width=3cm,height=4cm]{gambar/%s.jpg}\n\nNIM %s\n\n"
             "\\textbf{Biografi singkat}\n\n%s\n\n\\textbf{Peran keseluruhan pada tugas besar}\n\n%s\n\n"
             % (nama, foto, nim, bio, peran))
src = src.replace("\\tbl", "").replace("\\clearpage", "")


def plain_table(m):  # pandoc does not know the Y and L columns; give it relative widths
    cols = re.findall(r"L\{[^}]*\}|[Yr]", m[1])
    weight = [3 if c == "Y" else 1.4 if c == "r" else 2 for c in cols]
    return r"\begin{tabular}{%s}" % "".join(
        r"p{%.3f\linewidth}" % (w / sum(weight)) for w in weight)  # a >{...} prefix makes pandoc eat digits


src = re.sub(r"\\begin\{tabularx\}\{\\linewidth\}\{((?:[^{}]|\{[^{}]*\})*)\}", plain_table, src)
src = src.replace(r"\end{tabularx}", r"\end{tabular}")
src = re.sub(r"\\multicolumn\{\d\}\{@\{\}l\}\{(\\textit\{\w+\})\}", r"\1", src)
# plain numbers instead of equation objects, so they survive the Docs import
src = re.sub(r"\$([^$\n]*)\$", lambda m: "$" + m[1] + "$" if re.search(r"\\(?!pm|times|%)[a-z]", m[1]) else
             m[1].replace("{,}", ",").replace(r"\pm", " ± ").replace(r"\times", "×")
             .replace("p<", "p < ").replace("-", "−"), src)
src = re.sub(r"\\\[\\widehat y.*?\\\]", "\n\nŷ = argmax [ (z IMAGE + z TEXT) / 2 ]\n\n", src, flags=re.S)
src = re.sub(r"\\path\{([^}]*)\}", lambda m: r"\texttt{%s}" % m[1].replace("_", r"\_"), src)
src = re.sub(r"\\begin\{enumerate\}\[label=\\textbf\{RM.*?\\item (.*?)\\item (.*?)\\end\{enumerate\}",
             lambda m: "\\textbf{RM1.} %s\n\n\\textbf{RM2.} %s\n\n" % m.groups(), src, flags=re.S)

head = r"""\textbf{ANALISIS \& PEMROSESAN DATA MULTIMODAL}

\textbf{LAPORAN AKHIR}

\textbf{Pengaruh Mesin OCR terhadap Pemanfaatan Modalitas Teks pada Klasifikasi Dokumen Multimodal}

Disusun oleh:

\begin{tabular}{ll}
Yulian Anggreaif Rudamaga & 256150100011001 \\
Zalzabila Rani & 256150100011008 \\
Ramadhani Al-Qadri & 256150100011010 \\
\end{tabular}

Dosen Pengampu: Dr. Eng. Fitra Abdurrachman Bachtiar, S.T., M.Eng.

PROGRAM STUDI MAGISTER ILMU KOMPUTER · DEPARTEMEN TEKNIK INFORMATIKA · FAKULTAS ILMU KOMPUTER · UNIVERSITAS BRAWIJAYA

\textit{Laporan sementara (draf GDocs), versi 0.1. Versi berformat UB: laporan-akhir.pdf}

"""
# number headings by hand: Docs does not number them
n = [0, 0]


def number(m):
    if m[2]:
        return m[0]
    n[0], n[1] = (n[0], n[1] + 1) if m[1] else (n[0] + 1, 0)
    return "\\%ssection{%s %s}" % (m[1] or "", f"{n[0]}.{n[1]}" if m[1] else n[0], m[3])


src = re.sub(r"\\(sub)?section(\*)?\{([^}]*)\}", number, src)
tex = head + src + "\n\\section*{Daftar Referensi}\n"
with tempfile.TemporaryDirectory() as tmp:
    fig = Path(tmp) / "pipeline"
    fig.with_suffix(".tex").write_text(
        r"\documentclass[border=4pt]{standalone}\usepackage[T1]{fontenc}\usepackage{helvet,tikz}"
        r"\renewcommand\familydefault{\sfdefault}\usetikzlibrary{arrows.meta,positioning,calc}"
        r"\definecolor{ink}{HTML}{24334C}\definecolor{bluewash}{HTML}{E6EEF9}\definecolor{warm}{HTML}{FFF3DF}"
        r"\definecolor{greenwash}{HTML}{E2F1EA}\begin{document}" + (HERE / "pipeline.tex").read_text() + r"\end{document}")
    subprocess.run(["pdflatex", "-interaction=batchmode", fig.name], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["pdftoppm", "-r", "200", "-png", "-singlefile", "pipeline.pdf", "pipeline"], cwd=tmp, check=True)
    (Path(tmp) / "lap.tex").write_text(tex)
    subprocess.run(["pandoc", f"{tmp}/lap.tex", "-f", "latex", "--citeproc", "-M", "lang=id",
                    f"--bibliography={HERE / 'referensi.bib'}", f"--resource-path={HERE}:{tmp}",
                    "-o", str(HERE / "laporan-sementara-gdocs.docx")], check=True)
text = subprocess.run(["pandoc", str(HERE / "laporan-sementara-gdocs.docx"), "-t", "plain", "--wrap=none"],
                      capture_output=True, text=True, check=True).stdout
for f in (HERE / "tabel").glob("*.tex"):
    lost = [x for x in re.findall(r"\d+,\d+", f.read_text()) if not re.search(rf"(?<![\d,]){x}(?!\d)", text)]
    assert not lost, (f.name, lost[:5])
print("tabel", count["Tabel"], "gambar", count["Gambar"])
