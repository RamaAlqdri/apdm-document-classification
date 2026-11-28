import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

// Run with the bundled Node runtime; dependency resolution is supplied by NODE_PATH
// or a node_modules symlink beside the private copy of this file.
const ROOT = process.env.APDM_PROJECT_ROOT;
if (!ROOT) throw new Error('Set APDM_PROJECT_ROOT to the project directory.');
const OUT = process.env.APDM_BUILD_DIR || '/tmp/apdm-journal-20261128/deck-build';
const HERE = path.join(ROOT, 'presentasi/penelitian-lengkap');
const content = JSON.parse(await fs.readFile(path.join(HERE, 'content.json'), 'utf8'));
const require = createRequire(import.meta.url);
try {
  const fromArtifact = createRequire(require.resolve('@oai/artifact-tool'));
  const { FontLibrary } = fromArtifact('skia-canvas');
  FontLibrary.use('Montserrat', '/Users/ramadhanial-qadri/Library/Fonts/Montserrat.ttf');
} catch {
  // Font is also installed in the user's font directory for native renderers.
}
const deck = Presentation.create({ slideSize: { width: 1440, height: 810 } });
const C = { navy: '#102448', blue: '#7F9ED6', grey: '#DFE1E5', line: '#C7CBD1', light: '#F3F5F8', text: '#102448' };
const font = 'Montserrat';

function text(s, value, x, y, w, h, size = 26, bold = false, color = C.navy, align = 'left') {
  const t = s.shapes.add({ geometry: 'textbox', name: bold ? 'heading' : 'body', position: { left: x, top: y, width: w, height: h }, fill: 'none', line: { fill: 'none', width: 0 } });
  t.text = value;
  t.text.style = { typeface: font, fontSize: size, color, bold, alignment: align, verticalAlignment: 'middle' };
  t.text.insets = 0;
  return t;
}
function rect(s, x, y, w, h, fill = C.light, stroke = C.line) {
  return s.shapes.add({ geometry: 'rect', position: { left: x, top: y, width: w, height: h }, fill, line: { fill: stroke, width: 1 } });
}
function box(s, str, x, y, w, h, fill = C.light, size = 25) {
  rect(s, x, y, w, h, fill);
  text(s, str, x + 15, y + 5, w - 30, h - 10, size, true, C.navy, 'center');
}
function arrow(s, x, y, w, h = 24) {
  s.shapes.add({ geometry: 'rightArrow', position: { left: x, top: y, width: w, height: h }, fill: C.navy, line: { fill: 'none', width: 0 } });
}
const assets = {};
for (const name of ['logo-ub', 'logo-filkom', 'logo-cs', 'background-referensi']) {
  const b = await fs.readFile(path.join(HERE, 'assets', name + '.png'));
  assets[name] = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
}
function image(s, name, x, y, w, h, fit = 'contain') {
  s.images.add({ blob: assets[name], contentType: 'image/png', alt: name, fit, position: { left: x, top: y, width: w, height: h } });
}
function logos(s) {
  image(s, 'logo-ub', 1032, 28, 58, 58);
  image(s, 'logo-filkom', 1110, 34, 207, 46);
  image(s, 'logo-cs', 1341, 33, 59, 48);
}
function table(s, headers, rows, widths, top, rowH = 52, size = 23) {
  const values = [headers, ...rows];
  const widthsScaled = widths.map(w => w * 1280 / widths.reduce((a, b) => a + b, 0));
  const t = s.tables.add({ rows: values.length, columns: headers.length, left: 80, top, width: 1280, height: rowH * values.length, columnWidths: widthsScaled, values });
  t.borders.assign({ fill: C.line, width: 1, style: 'solid' });
  for (let i = 0; i < values.length; i++) {
    t.rows[i].height = rowH;
    for (let j = 0; j < headers.length; j++) {
      const c = t.getCell(i, j);
      c.fill = i === 0 ? C.grey : '#FFFFFF';
      c.text.style = { typeface: font, fontSize: size, color: C.navy, bold: i === 0, alignment: j === 0 ? 'left' : 'center', verticalAlignment: 'middle' };
    }
  }
  return top + rowH * values.length;
}
function bullets(s, list, top, size = 29, gap = 105) {
  list.forEach((str, i) => {
    text(s, '•', 86, top + i * gap, 26, gap - 12, size);
    text(s, str, 120, top + i * gap, 1220, gap - 12, size);
  });
}

function pipeline(s) {
  text(s, 'Latih encoder unimodal → ekstrak fitur / logit → bentuk prediksi fusion', 80, 177, 1280, 48, 27);
  box(s, 'Citra JPG\n384 × 384', 80, 275, 220, 105, '#E5EDFB');
  arrow(s, 315, 316, 65);
  box(s, 'MobileNetV2\nfitur: 1.280', 400, 275, 270, 105, '#E5EDFB');
  box(s, 'OCR → token\nFastText', 80, 455, 220, 105, '#FFF3D5');
  arrow(s, 315, 496, 65);
  box(s, 'CNN1D teks\nfitur: 128', 400, 455, 270, 105, '#FFF3D5');
  arrow(s, 685, 325, 53);
  arrow(s, 685, 489, 53);
  rect(s, 738, 337, 3, 164, C.navy, C.navy);
  arrow(s, 741, 325, 36);
  arrow(s, 741, 489, 36);
  box(s, 'CONCAT: proyeksi citra → 128\n[128 + 128] → FC → 10', 790, 260, 560, 125, '#E6F0E9', 25);
  box(s, 'LATE\n(logit citra + logit teks) / 2', 790, 450, 560, 125, '#E6F0E9', 27);
  text(s, 'Encoder dibekukan saat melatih head CONCAT. LATE tidak dilatih lagi.', 90, 619, 1260, 56, 27);
}
function switches(s) {
  text(s, 'Input lengkap dan penggantian informasi pada model yang sudah dilatih', 80, 177, 1280, 52, 27);
  table(s, ['Kondisi uji', 'Saklar citra', 'Saklar teks', 'Makna'], [
    ['Input lengkap', 'ON', 'ON', 'Dua input sesuai dokumen'],
    ['Informasi teks diganti', 'ON', 'DIGANTI', 'Teks kosong / rerata fitur latih'],
    ['Informasi citra diganti', 'DIGANTI', 'ON', 'Citra nol / rerata fitur latih'],
  ], [330, 210, 210, 530], 257, 92, 26);
  text(s, 'Uji ini mengukur sensitivitas terhadap input pengganti. Selisihnya bukan persentase kontribusi kausal setiap modalitas.', 90, 642, 1260, 73, 27);
}
function mean(s) {
  text(s, 'Contoh sederhana 3 dokumen latih dan 3 fitur (bukan angka hasil eksperimen)', 80, 177, 1280, 55, 27);
  table(s, ['Dokumen latih', 'Fitur 1', 'Fitur 2', 'Fitur 3'], [
    ['A', '2', '4', '6'], ['B', '4', '8', '10'], ['C', '6', '6', '8'], ['Rerata per fitur', '4', '6', '8'],
  ], [500, 260, 260, 260], 260, 65, 28);
  text(s, 'Pengganti untuk semua dokumen uji: [4, 6, 8]', 90, 607, 1250, 58, 30, true);
  text(s, 'Aktual: 128 fitur teks / 1.280 fitur citra dari 720 dokumen latih; pada LATE: 10 logit.', 90, 666, 1250, 58, 26);
}

await fs.mkdir(path.join(OUT, 'renders'), { recursive: true });
for (const [index, d] of content.entries()) {
  const s = deck.slides.add();
  s.background.fill = '#FFFFFF';
  s.speakerNotes.text = d.note + (d.source ? '\n\nSumber: ' + d.source : '');
  if (d.kind === 'cover') {
    image(s, 'background-referensi', 0, 0, 1440, 810, 'cover');
    logos(s);
    text(s, 'ANALISIS DAN PEMROSESAN DATA MULTIMODAL', 92, 146, 1270, 40, 22, true);
    text(s, d.title, 92, 220, 1270, 218, 46, true);
    text(s, d.lead, 92, 459, 1270, 50, 26);
    text(s, 'Yulian Anggreaif Rudamaga  •  Zalzabila Rani  •  Ramadhani Al-Qadri', 92, 551, 1270, 55, 24);
    text(s, 'Dr.Eng. Fitra Abdurrachman Bachtiar, S.T., M.Eng.', 92, 660, 1270, 44, 26, true);
    text(s, 'fitra.bachtiar@ub.ac.id', 92, 709, 1270, 38, 24);
  } else if (d.kind === 'closing') {
    s.background.fill = C.blue;
    text(s, 'ANALISIS DAN PEMROSESAN DATA MULTIMODAL', 90, 65, 1260, 45, 23, false, '#FFFFFF');
    rect(s, 90, 175, 1260, 2, '#FFFFFF', '#FFFFFF');
    text(s, 'Terima kasih', 90, 310, 1260, 130, 83, true, '#FFFFFF');
    text(s, 'Pengaruh Mesin OCR terhadap Klasifikasi Dokumen Multimodal', 90, 459, 1260, 88, 30, false, '#FFFFFF');
    rect(s, 90, 655, 1260, 2, '#FFFFFF', '#FFFFFF');
  } else {
    logos(s);
    text(s, d.title, 75, 95, 1290, 69, d.title.length > 62 ? 35 : 39, true);
    let y = 185;
    if (d.kind === 'pipeline') pipeline(s);
    else if (d.kind === 'switch') switches(s);
    else if (d.kind === 'mean') mean(s);
    else {
      if (d.lead) { text(s, d.lead, 80, y, 1280, 58, 25); y += 76; }
      if (d.rows) {
        const n = d.rows.length + 1;
        let rh = n >= 10 ? 41 : n >= 7 ? 58 : n >= 6 ? 62 : n >= 5 ? 74 : 96;
        if (d.bullets) rh = Math.min(rh, 56);
        const size = Math.min(d.size || 24, n >= 10 ? 22 : 26);
        y = table(s, d.headers, d.rows, d.widths, y, rh, size);
        if (d.bullets) bullets(s, d.bullets, y + 20, 25, 73);
      } else if (d.bullets) {
        const gap = d.bullets.length >= 5 ? 88 : d.bullets.length >= 4 ? 110 : 135;
        bullets(s, d.bullets, y + 10, d.bullets.length >= 5 ? 27 : 30, gap);
      }
    }
    if (d.take) text(s, d.take, 80, 727, 1280, 66, 24, true);
    text(s, String(index + 1), 1374, 761, 36, 26, 15, false, '#667085', 'right');
  }
}
await (await PresentationFile.exportPptx(deck)).save(path.join(OUT, 'candidate.pptx'));
console.log('Exported editable PPTX with', content.length, 'slides.');
const selected = process.env.APDM_RENDER_SLIDES ? process.env.APDM_RENDER_SLIDES.split(',').map(Number) : content.map((_, i) => i + 1);
for (const n of selected) {
  const slide = deck.slides.items[n - 1];
  const png = await deck.export({ slide, format: 'png', scale: 1 });
  await fs.writeFile(path.join(OUT, 'renders', `slide-${String(n).padStart(2, '0')}.png`), new Uint8Array(await png.arrayBuffer()));
  console.log('Rendered', n);
}
await fs.writeFile(path.join(OUT, 'table-owners.json'), JSON.stringify(content.flatMap((d, i) => d.rows || ['switch', 'mean'].includes(d.kind) ? [i + 1] : [])));
