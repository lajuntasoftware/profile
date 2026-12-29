// Draws the La Junta CV as a PDF with jsPDF: the story in the main column, the facts in a navy column on the right.
// The page calls it in the browser; the sample script calls it in Node.
// cv:     {name, roles, date, facts: [{v, l}], main: [section], side: [section]}
//         main section: {title, paras?: [text], rows?: [[label, value, detail?]], jobs?: [{head, dates, place, did}]}
//         side section: {title, items: [{l, v, url?}]}
// assets: {lj: {data, w, h} (the cream monogram, for the navy column), fonts: {regular, semibold} or null}  (images as data URLs, fonts as base64 TTF)
function buildCvPdf(jsPDF, cv, assets) {
  const doc = new jsPDF({unit: "pt", format: "letter", compress: true});
  const W = 612, H = 792, SIDE = 198, SL = W - SIDE, SX = SL + 30, SR = W - 30, SW = SR - SX, MX = 42, MR = SL - 30, MW = MR - MX;
  const TOP2 = 64, BOTTOM = H - 52;
  const INK = [16, 27, 49], MUTED = [86, 96, 112], BRASS = [125, 97, 36], LINE = [214, 208, 196];
  const CREAM = [243, 238, 228], SOFT = [168, 177, 195], NAVYLINE = [62, 74, 100];

  let family = "helvetica";
  if (assets.fonts) {
    doc.addFileToVFS("HankenGrotesk-Regular.ttf", assets.fonts.regular);
    doc.addFont("HankenGrotesk-Regular.ttf", "HankenGrotesk", "normal");
    doc.addFileToVFS("HankenGrotesk-SemiBold.ttf", assets.fonts.semibold);
    doc.addFont("HankenGrotesk-SemiBold.ttf", "HankenGrotesk", "bold");
    family = "HankenGrotesk";
  }
  const type = (size, bold, color) => { doc.setFont(family, bold ? "bold" : "normal"); doc.setFontSize(size); doc.setTextColor(color[0], color[1], color[2]); };
  const rule = (x1, x2, y, color) => { const c = color || LINE; doc.setDrawColor(c[0], c[1], c[2]); doc.setLineWidth(0.75); doc.line(x1, y, x2, y); };
  const band = () => { doc.setFillColor(INK[0], INK[1], INK[2]); doc.rect(SL, 0, SIDE, H, "F"); };

  // Wraps to a width with the current font; a single word wider than the column (an email, a link) breaks by character.
  const wrap = (text, width) => {
    const out = [];
    String(text == null ? "" : text).split(/\r?\n/).forEach(par => {
      let line = "";
      par.split(/\s+/).filter(Boolean).forEach(word => {
        while (doc.getTextWidth(word) > width) {
          let n = word.length - 1;
          while (n > 1 && doc.getTextWidth(word.slice(0, n)) > width) n--;
          if (line) { out.push(line); line = ""; }
          out.push(word.slice(0, n)); word = word.slice(n);
        }
        const next = line ? line + " " + word : word;
        if (doc.getTextWidth(next) > width) { out.push(line); line = word; } else line = next;
      });
      if (line) out.push(line);
    });
    return out;
  };

  // Each column keeps its own page and height, so the side column can run on while the main one is on another page.
  const goTo = n => {
    while (doc.getNumberOfPages() < n) {
      doc.addPage(); band();
      type(8.5, false, MUTED); doc.text(cv.name || "", MX, 40);
    }
    doc.setPage(n);
  };
  const need = (c, h) => { if (c.y + h > BOTTOM) { c.page++; c.y = TOP2; } goTo(c.page); };
  const put = (c, lines, size, bold, color, lead, dx) => {
    lines.forEach(t => { need(c, 2); type(size, bold, color); doc.text(t, c.x + (dx || 0), c.y); c.y += lead; });
  };

  // Page 1: side column with La Junta's mark, main column with the name.
  band();
  const ljH = 44, ljW = ljH * assets.lj.w / assets.lj.h;
  doc.addImage(assets.lj.data, "PNG", SX, 40, ljW, ljH);
  type(13.5, true, CREAM); doc.text("La Junta", SX + ljW + 9, 68);
  const main = {x: MX, y: 0, page: 1};
  type(26, true, INK);
  let y = 72;
  wrap(cv.name || "", MW).forEach(l => { doc.text(l, MX, y); y += 30; });
  y -= 30;
  if (cv.roles) { type(11.5, false, BRASS); wrap(cv.roles, MW).forEach(l => { y += 17; doc.text(l, MX, y); }); }
  y += 22;

  // Up to four facts an owner looks for first.
  const facts = (cv.facts || []).slice(0, 4);
  if (facts.length) {
    rule(MX, MR, y);
    const tw = MW / facts.length;
    facts.forEach((f, i) => {
      let size = 16; type(size, true, INK);
      while (size > 9 && doc.getTextWidth(String(f.v)) > tw - 10) { size -= 0.5; doc.setFontSize(size); }
      doc.text(String(f.v), MX + i * tw, y + 25);
      type(8, false, MUTED); doc.text(wrap(f.l, tw - 10).slice(0, 2), MX + i * tw, y + 38);
    });
    y += 50; rule(MX, MR, y);
    y += 23;
  } else y += 6;
  main.y = y;

  const LAB = 104;
  const keep = n => (n <= 5 ? n : 3) - 1;
  const firstBlock = sec => {
    if (sec.paras && sec.paras.length) { type(10, false, INK); return (Math.min(wrap(sec.paras[0], MW).length, 2) - 1) * 13.5; }
    if (sec.rows && sec.rows.length) { const r = sec.rows[0]; type(10, false, INK); return keep(wrap(r[1], MW - LAB).length + (r[2] ? wrap(r[2], MW - LAB).length : 0)) * 13.5; }
    if (sec.jobs && sec.jobs.length) return 28;
    return 0;
  };
  const mainTitle = sec => { need(main, 22 + firstBlock(sec)); type(11, true, INK); doc.text(sec.title, MX, main.y); rule(MX, MR, main.y + 7); main.y += 22; };
  (cv.main || []).forEach(sec => {
    mainTitle(sec);
    (sec.paras || []).forEach(p => { type(10, false, INK); put(main, wrap(p, MW), 10, false, INK, 13.5); main.y += 4; });
    (sec.rows || []).forEach(row => {
      type(10, !!row[2], INK); const head = wrap(row[1], MW - LAB);
      type(10, false, INK); const rest = row[2] ? wrap(row[2], MW - LAB) : [];
      need(main, keep(head.length + rest.length) * 13.5);
      type(8.5, false, MUTED); doc.text(wrap(row[0], LAB - 10), MX, main.y);
      put(main, head, 10, !!row[2], INK, 13.5, LAB);
      put(main, rest, 10, false, INK, 13.5, LAB);
      main.y += 4;
    });
    (sec.jobs || []).forEach(job => {
      if (sec.rows && sec.rows.length && job === sec.jobs[0]) main.y += 4;
      type(10.5, true, INK); const head = wrap(job.head, MW);
      type(10, false, INK); const did = job.did ? wrap(job.did, MW) : [];
      need(main, (head.length + Math.min(did.length, 2)) * 14);
      put(main, head, 10.5, true, INK, 14);
      const sub = [job.place, job.dates].filter(Boolean).join("  |  ");
      if (sub) { type(9, false, MUTED); put(main, wrap(sub, MW), 9, false, MUTED, 14); }
      put(main, did, 10, false, INK, 14);
      main.y += 6;
    });
    main.y += 7;
  });
  // Side column.
  const side = {x: SX, y: 118, page: 1};
  (cv.side || []).forEach(sec => {
    need(side, 21 + 10.5 + 12);
    type(10, true, CREAM); doc.text(sec.title, SX, side.y); rule(SX, SR, side.y + 6, NAVYLINE);
    side.y += 21;
    sec.items.forEach(it => {
      type(9.5, false, CREAM); const lines = wrap(it.v, SW);
      need(side, 10.5 + (Math.min(lines.length, 3) - 1) * 12);
      type(7.5, false, SOFT); doc.text(it.l, SX, side.y); side.y += 10.5;
      if (it.url) {
        need(side, 2); type(9.5, false, CREAM);
        doc.textWithLink(it.v, SX, side.y, {url: it.url});
        doc.setDrawColor(CREAM[0], CREAM[1], CREAM[2]); doc.setLineWidth(0.5); doc.line(SX, side.y + 2, SX + doc.getTextWidth(it.v), side.y + 2);
        side.y += 12;
      } else put(side, lines, 9.5, false, CREAM, 12);
      side.y += 5;
    });
    side.y += 9;
  });

  const pages = doc.getNumberOfPages();
  for (let p = 1; p <= pages; p++) {
    doc.setPage(p);
    type(8, false, MUTED);
    doc.text("Presented by La Junta" + (cv.date ? ". Details confirmed by the candidate on " + cv.date + "." : ""), MX, H - 34);
    doc.text(pages > 1 ? "Page " + p + " of " + pages : "", MR, H - 34, {align: "right"});
  }
  return doc;
}
if (typeof module !== "undefined") module.exports = {buildCvPdf};
