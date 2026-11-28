"""Build traceable manuscript tables from saved project CSVs; no model training."""
from pathlib import Path
import csv, json, re, statistics as st

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
DATA=ROOT/'reports/fase2'
def read(n):
    with (DATA/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
grid=read('grid_per_seed.csv')
conds=['qs-ocr','tesseract','easyocr','paddleocr']
names=dict(zip(conds,['QS-OCR','Tesseract-JPG','EasyOCR','PaddleOCR']))
def arr(o,m,k='oa'):return [float(r[k]) for r in grid if r['ocr']==o and r['model']==m]
def mean(o,m,k='oa'):return st.mean(arr(o,m,k))
def n(v,d=2):return f'{v:.{d}f}'
def ms(o,m,k='oa'):
    v=arr(o,m,k);return f'{st.mean(v)*100:.2f} $\\pm$ {st.pstdev(v)*100:.2f}'
def table(label,caption,headers,rows,align=None,foot='',size='small'):
    a=align or ('l'+'r'*(len(headers)-1))
    out=['\\begin{table*}[t]',f'\\caption{{{caption}}}\\label{{tab:{label}}}',f'\\centering\\{size}', '\\setlength{\\tabcolsep}{5pt}',f'\\begin{{tabular}}{{{a}}}', '\\toprule',' & '.join(headers)+r'\\',r'\midrule']
    out+=[' & '.join(map(str,r))+r'\\' for r in rows]
    out += [r'\bottomrule',r'\end{tabular}']
    if foot:out += [r'\par\vspace{3pt}\begin{minipage}{0.97\textwidth}\footnotesize '+foot+r'\end{minipage}']
    out += [r'\end{table*}']
    return '\n'.join(out)
tables={}
tables['OCR']=table('ocr','Four extraction conditions and their provenance.',['Condition','Source','Configuration'],[
['QS-OCR','Original TIFF','Released Tesseract 4.0.0-beta.1 text'],
['Tesseract-JPG','Project JPEG','Tesseract 5.4.0; English; OEM 1; PSM 3'],
['EasyOCR','Project JPEG','EasyOCR 1.7.2; English'],
['PaddleOCR','Project JPEG','PaddleOCR 3.7.0; PP-OCRv5 mobile models']],align='lll',foot='Four conditions represent three engine families. QS-OCR comparisons also change source images and engine version.')
rows=[['Shared','IMAGE',ms('qs-ocr','IMAGE'),ms('qs-ocr','IMAGE','macro_f1'),'Reference']]
for o in conds:
    for m in ['TEXT','LATE','CONCAT']:
        rows.append([names[o],m,ms(o,m),ms(o,m,'macro_f1'),'--' if m=='TEXT' else n((mean(o,m)-mean(o,'IMAGE'))*100)])
tables['MAIN']=table('main','Main performance and OA gain above IMAGE.',['OCR condition','Model','OA (\\%)','Macro-F1 (\\%)','Gain (pp)'],rows,align='llrrr',foot='Mean $\\pm$ population SD of three seeds. IMAGE is shared across OCR conditions. Gains are computed before rounding.')
tests=read('uji_h1_mcnemar_antar_ocr.csv');pairs=[('qs-ocr','tesseract'),('qs-ocr','easyocr'),('qs-ocr','paddleocr'),('tesseract','easyocr'),('tesseract','paddleocr'),('easyocr','paddleocr')]
rows=[]
for a,b in pairs:
    rr=[r for r in tests if r['model']=='TEXT' and r['a']==a and r['b']==b]
    def pf(r):
        v=float(r['p_holm']);return '$<0.001$' if v<.001 else f'{v:.3f}'
    rows.append([names[a]+' / '+names[b]]+[pf(next(r for r in rr if r['seed']==str(s))) for s in [42,43,44]]+[str(sum(r['signifikan']=='True' for r in rr))+'/3'])
tables['MCNEMAR']=table('mcnemar','Holm-adjusted exact McNemar results for TEXT OCR pairs.',['Pair','Seed 42','Seed 43','Seed 44','Significant'],rows,foot='Six comparisons are adjusted separately within each seed. Significance uses $p<0.05$; it tests paired correctness, not macro-F1.')
ftest=read('uji_h3_mcnemar_late_vs_concat.csv')
rows=[]
for o in conds:
    cells=[]
    for sd in [42,43,44]:
        rr=next(r for r in ftest if r['ocr']==o and r['seed']==str(sd))
        cells.append(n(float(rr['oa_a'])*100)+' / '+n(float(rr['oa_b'])*100)+('$^{*}$' if rr['signifikan']=='True' else ''))
    rows.append([names[o]]+cells)
tables['FUSION_SEED']=table('fusionseed','Seed-wise LATE / CONCAT OA (percent).',['OCR condition','Seed 42','Seed 43','Seed 44'],rows,foot='$^{*}$Significant paired difference after Holm correction over four OCR conditions within a seed.')
rows=[]
for o in conds:
    rows.append([names[o],n(mean(o,'TEXT')*100),n((mean(o,'LATE')-mean(o,'IMAGE'))*100),n((mean(o,'CONCAT')-mean(o,'IMAGE'))*100),n(mean(o,'ORACLE')*100),n((mean(o,'ORACLE')-mean(o,'IMAGE'))*100)])
tables['GAIN']=table('gain','Text performance, fusion gain, and oracle potential.',['OCR condition','TEXT OA (\\%)','LATE gain','CONCAT gain','Oracle OA (\\%)','Potential'],rows,foot='Means over three seeds. Gain and potential are percentage points above IMAGE. The oracle uses test labels.')
cr=read('f1_per_kelas_text.csv');ac=[60,96,76,71,79,67,62,43,97,57]
tables['CLASS_TEXT']=table('classtext','Class-wise TEXT F1 and descriptive Audebert reference (percent).',['Class','QS-OCR','Tesseract-JPG','EasyOCR','PaddleOCR','Audebert TEXT'],[[r['']]+[n(float(r[o])*100) for o in conds]+[str(ac[i])] for i,r in enumerate(cr)],foot='Project columns are three-seed means. Audebert values retain the precision of Table 3 in \\cite{audebert2020}; protocols differ. Form and Note PaddleOCR values are 74.73 and 52.86, respectively.')
pr=[88.4,98,80.1,81.8,90.5,91.9,90.1,65.5,93.8,90.2];rc=[94.9,96.7,93.4,88.6,88.1,93.8,76.1,75.5,97.8,45.8];ff=[91.6,97.4,86.2,85.1,89.3,92.8,82.5,70.2,95.7,60.7];sup=[177,461,332,437,478,145,155,204,92,201];af=[93,98,88,86,90,90,85,71,96,68]
tables['CLASS_FUSION']=table('classfusion','CONCAT--PaddleOCR seed-42 class report and descriptive reference.',['Class','Precision (\\%)','Recall (\\%)','F1 (\\%)','Support','Audebert F1 (\\%)'],[[r[''],n(pr[i],1),n(rc[i],1),n(ff[i],1),str(sup[i]),str(af[i])] for i,r in enumerate(cr)],foot='Project values are one saved run, not three-seed means, and follow its rounded classification report. The final column is Audebert FUSION Table 3 \\cite{audebert2020}.')
dd=read('uji_lanjutan_selisih.csv')
def dm(o,k):return st.mean(float(r[k]) for r in dd if r['ocr']==o)*100
rows=[]
for o in conds:
    for mod,base in [('teks','IMAGE'),('citra','TEXT')]:
        rows.append([names[o],'Text' if mod=='teks' else 'Image']+[n(dm(o,f'{m}_tanpa_{mod}_{rep}-{base}')) for m,rep in [('CONCAT','kosong'),('CONCAT','rerata'),('LATE','kosong'),('LATE','rerata')]])
tables['REPLACEMENT']=table('replacement','Replacement OA minus the surviving unimodal baseline (pp).',['OCR condition','Replaced','CONCAT blank','CONCAT mean','LATE blank','LATE mean'],rows,align='llrrrr',foot='Three-seed means. Text replacement is compared with IMAGE; image replacement with TEXT. Blank denotes encoder output for a blank input; mean denotes training features or logits.')
nr=read('uji_lanjutan_porsi_note.csv')
def nm(o,k):return st.mean(float(r[k]) for r in nr if r['ocr']==o)*100
tables['NOTE']=table('note','Mean Note prediction share under text replacement (percent).',['OCR condition','Intact','Blank','Refitted head + blank','Mean'],[[names[o]]+[n(nm(o,k)) for k in ['CONCAT','CONCAT_tanpa_teks','CONCAT_nonkosong_tanpa_teks','CONCAT_tanpa_teks_rerata']] for o in conds],foot='Refitted heads exclude blank-text examples from head training only. The actual Note share is 5.78\\% in each test split.')
tables['LITERATURE']=table('literature','Descriptive Tobacco3482 context; published systems are not reevaluated.',['Study','TEXT OA','IMAGE OA','Fusion OA','Training context'],[
[r'Audebert et al.\ \cite{audebert2020}','73.8','84.5','87.8','800 training; end-to-end'],
[r'Kanchi et al.\ \cite{kanchi2022}','--','86.0','90.3','No RVL-CDIP pretraining'],
[r'Kashyap et al.\ \cite{kashyap2026}','90.28','89.05','92.00','RVL-CDIP training'],
['This study','75.14','81.69','86.74','720 training; frozen encoders']],align='lrrrl',foot='OA in percent; project TEXT and fusion use PaddleOCR. Differences in backbone, split, training, and source data preclude direct ranking of methods.')
rows=[]
for o in conds:
    for sd in [42,43,44]:
        rr={r['model']:r for r in grid if r['ocr']==o and r['seed']==str(sd)}
        rows.append([names[o],sd]+[n(float(rr[m]['oa'])*100) for m in ['TEXT','IMAGE','LATE','CONCAT','ORACLE']])
tables['SEED']=table('seeds','Complete per-seed OA (percent) for the main configurations.',['OCR condition','Seed','TEXT','IMAGE','LATE','CONCAT','Oracle'],rows,align='lrrrrrr')
tables['SEED']=tables['SEED'].replace(r'\begin{table*}[t]',r'\begin{table}[ht]').replace(r'\end{table*}',r'\end{table}')

header=r'''% Springer Nature official sn-jnl template, December 2024 package.
% Target: SN Computer Science. Working manuscript; not submitted.
\documentclass[pdflatex,sn-mathphys-num,iicol]{sn-jnl}
\usepackage{graphicx,booktabs,multirow,amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning}
\hypersetup{pdftitle={Effects of OCR Choice on Text-Image Fusion for Document Classification},pdfauthor={Yulian Anggreaif Rudamaga; Zalzabila Rani; Ramadhani Al-Qadri; Fitra Abdurrachman Bachtiar}}
\raggedbottom
\begin{document}
\title[OCR choice and text--image fusion]{Effects of OCR Choice on Text--Image Fusion for Document Classification: An Empirical Study on Tobacco3482}
\author[1]{\fnm{Yulian Anggreaif} \sur{Rudamaga}}
\author[1]{\fnm{Zalzabila} \sur{Rani}}
\author[1]{\fnm{Ramadhani} \sur{Al-Qadri}}
\author[1]{\fnm{Fitra Abdurrachman} \sur{Bachtiar}}\email{fitra.bachtiar@ub.ac.id}
\affil[1]{\orgdiv{Faculty of Computer Science}, \orgname{Universitas Brawijaya}, \orgaddress{\city{Malang}, \country{Indonesia}}}
\abstract{\textbf{Purpose:} This study examines how OCR choice changes document-text classification and whether stronger text classifiers yield greater text--image fusion gains.
\textbf{Methods:} Four OCR conditions are evaluated on Tobacco3482 with frozen FastText embeddings, CNN1D text encoders, and MobileNetV2 image encoders. Feature concatenation on separately trained frozen encoders (CONCAT) is compared with equal-weight logit averaging (LATE). Three stratified random splits use 720 training, 80 validation, and 2,682 test documents each. Class-wise results and blank-input versus training-mean modality replacements supplement aggregate metrics.
\textbf{Results:} PaddleOCR achieves the highest text overall accuracy (OA), $75.14\pm0.43\%$, versus $69.70\pm0.47\%$ for Tesseract-JPG. Their paired correctness differs significantly on all splits after Holm correction. CONCAT with PaddleOCR obtains the highest mean fusion OA, $86.74\pm0.14\%$, and macro-F1, $85.24\pm0.16\%$, improving OA over IMAGE by 5.05 percentage points. Fusion gain is not monotonic in text accuracy, and neither fusion rule consistently wins across conditions and seeds. Replacement losses depend strongly on the substitute.
\textbf{Conclusion:} OCR should be evaluated through downstream utility, and missing-modality losses require explicit replacement controls. Findings are limited to one corpus, three potentially overlapping test splits, and a source-image difference affecting QS-OCR.}
\keywords{document classification, optical character recognition, multimodal fusion, modality replacement, Tobacco3482}
\maketitle
'''
body=(HERE/'article.body.tex').read_text()
for k,v in tables.items():
    token='@@'+k+'_TABLE@@';assert token in body,token;body=body.replace(token,v)
assert '@@' not in body
(HERE/'main.tex').write_text(header+'\n'+body+'\n\\end{document}\n')
(HERE/'results-audit.json').write_text(json.dumps({'source':'reports/fase2/grid_per_seed.csv','seeds':[42,43,44],'ddof':0,'tables':list(tables),'best_concat_oa':mean('paddleocr','CONCAT'),'image_oa':mean('paddleocr','IMAGE'),'paddle_blank_text_oa':mean('paddleocr','CONCAT_tanpa_teks'),'paddle_mean_text_oa':mean('paddleocr','IMAGE')+dm('paddleocr','CONCAT_tanpa_teks_rerata-IMAGE')/100},indent=2))
print('Generated main.tex with',len(tables),'tables from saved evidence.')
