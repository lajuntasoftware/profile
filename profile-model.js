// What a profile says, worked out from the answers. The form, the PDF and the admin page all read it from here.

function has(v) { return Array.isArray(v) ? v.length > 0 : !!(v && String(v).trim()); }

// The answers as titled blocks of label and value: the CV sheet on screen and the admin page.
function profileBlocks(s) {
  const out = [];
  const join = (a, sep) => a.filter(has).join(sep || ", ");
  const add = (title, rows) => { rows = rows.filter(r => has(r[1])); if (rows.length) out.push({title, rows}); };
  const rpp = (s.rpp || []).filter(x => x !== "Other").concat(has(s.rpp_other) ? [s.rpp_other] : (s.rpp || []).includes("Other") ? ["Other RPP course"] : []);
  add("Contact", [["Lives in", s.residence], ["Nationality", s.nationality], ["Mobile", s.phone], ["Email", s.email], ["Profile", s.link]]);
  add("Certification and education", [
    ["RPP certification", rpp.join("; ")], ["RPP number", s.rpp_no], ["Latest RPP course", s.rpp_course],
    ...s.quals.map(q => ["Also holds", join([q.title, q.body, q.year])]),
    ["Education", join([s.edu_level, s.edu_detail], ": ")]
  ]);
  add("Coaching experience", [
    ["Years coaching", s.years], ["Hours a week now", s.hours], ["Current club", s.current], ["Coaches mostly", (s.groups || []).join(", ")],
    ...s.jobs.map(j => { const head = join([j.role, j.club, j.place]); return [has(j.dates) ? j.dates : "Club", head || j.did, head ? j.did : ""]; })
  ]);
  add("Management experience", [
    ["Academy led", s.academy], ["Club managed", s.club_managed], ["Events organised", s.events], ["Sales and service", s.sales],
    ["Booking software", join([(s.software || []).join(", "), s.software_other])]
  ]);
  add("Playing career", [["Level", s.level], ["Best ranking", s.ranking], ["Results", s.results], ["Competing now", s.competing]]);
  add("Languages", [
    ["English", join([s.english, s.english_cert])], ["Lesson in English", s.teach_en], ["Spanish", s.spanish], ["Other", s.other_lang]
  ]);
  add("Availability", [
    ["For how long", s.length],
    ["Situation", join([s.situation, s.situation === "Employed" && has(s.notice) ? "notice " + s.notice : ""])],
    ["Can start", s.start],
    ["US work permit", s.permit === "Yes" ? join(["Yes", s.permit_detail], ": ") : s.permit],
    ["Passport", s.passport === "Yes" ? join(["Valid", has(s.passport_expiry) ? "until " + s.passport_expiry : ""], " ") : s.passport === "No" ? "Not valid" : ""],
    ["Driving licence", s.licence]
  ]);
  add("Video and references", [
    ["Teaching video", s.video_teach], ["Playing video", s.video_play],
    ["Reference", join([s.ref1_name, s.ref1_role, s.ref1_contact])]
  ]);
  add("In their own words", [["Wants", s.want], ["Brings", s.brings]]);
  return out;
}

// What the PDF shows a club owner: a few facts first, then the story, with the details in a side column.
function cvData(s, date) {
  const join = (a, sep) => a.filter(has).join(sep || ", ");
  const rpp = (s.rpp || []).filter(x => x !== "Other").concat(has(s.rpp_other) ? [s.rpp_other] : []);
  const web = u => /^https?:\/\/\S+$/i.test(String(u || "").trim()) ? String(u).trim() : "";

  const facts = [];
  if (has(s.years)) facts.push({v: s.years, l: "Years coaching"});
  if (has(s.english)) facts.push({v: s.english.split(",")[0].replace(" to ", "\u2013"), l: "English"});
  const levels = rpp.map(x => (x.match(/^Level (\d)/) || [])[1]).filter(Boolean).sort();
  if (levels.length) facts.push({v: "Level " + levels[levels.length - 1], l: "RPP certification"});
  if (s.situation === "Available now") facts.push({v: "Now", l: "Available"});
  else if (has(s.start)) facts.push({v: s.start, l: "Available from"});
  if (facts.length < 4 && has(s.hours)) facts.splice(Math.min(1, facts.length), 0, {v: s.hours, l: "Lesson hours a week"});

  const main = [];
  const add = (sec) => {
    sec.paras = (sec.paras || []).filter(has);
    sec.rows = (sec.rows || []).filter(r => has(r[1]));
    sec.jobs = (sec.jobs || []).filter(j => has(j.head));
    if (sec.paras.length || sec.rows.length || sec.jobs.length) main.push(sec);
  };
  add({title: "Profile", paras: [s.want, s.brings]});
  add({title: "Coaching experience",
    rows: [["Current role", s.current], ["Coaches mostly", (s.groups || []).join(", ")], ["Lesson hours a week", facts.some(f => f.l === "Lesson hours a week") ? "" : s.hours]],
    jobs: s.jobs.map(j => ({head: join([j.role, j.club]) || j.did, place: j.place, dates: j.dates, did: has(join([j.role, j.club])) ? j.did : ""}))});
  add({title: "Management experience", rows: [["Academy led", s.academy], ["Club managed", s.club_managed], ["Events organised", s.events],
    ["Sales and member service", s.sales], ["Booking software", join([(s.software || []).join(", "), s.software_other])]]});
  add({title: "Playing career", rows: [["Level", s.level], ["Best ranking", s.ranking], ["Notable results", s.results], ["Competing now", s.competing === "Yes" ? "Yes" : ""]]});
  add({title: "Reference", rows: [["Referee", has(s.ref1_name) ? s.ref1_name : join([s.ref1_role, s.ref1_contact], "\n"), has(s.ref1_name) ? join([s.ref1_role, s.ref1_contact], "\n") : ""]]});

  const side = [];
  const sideAdd = (title, items) => { items = items.filter(i => has(i.v)); if (items.length) side.push({title, items}); };
  sideAdd("Contact and links", [{l: "Lives in", v: s.residence}, {l: "Nationality", v: s.nationality}, {l: "Mobile", v: s.phone}, {l: "Email", v: s.email},
    web(s.link) ? {l: "Online", v: "Open profile", url: web(s.link)} : {l: "Online", v: s.link},
    web(s.video_teach) ? {l: "Teaching video", v: "Watch teaching video", url: web(s.video_teach)} : {l: "Teaching video", v: s.video_teach},
    web(s.video_play) ? {l: "Playing video", v: "Watch playing video", url: web(s.video_play)} : {l: "Playing video", v: s.video_play}]);
  sideAdd("Languages", [{l: "English", v: join([s.english, s.english_cert])}, {l: "Teaching a full lesson in English", v: s.teach_en}, {l: "Spanish", v: s.spanish}, {l: "Other", v: s.other_lang}]);
  sideAdd("Certification", [{l: "RPP, Registro Profesional de P\u00e1del", v: join([rpp.join("\n"), has(s.rpp_course) && rpp.length ? s.rpp_course : ""], "\n")},
    ...s.quals.map(q => ({l: "Qualification", v: join([q.title, q.body, q.year])})), {l: "Education", v: join([s.edu_level, s.edu_detail], ": ")}]);
  sideAdd("Availability", [{l: "Commitment", v: s.length},
    {l: "Current situation", v: join([s.situation, s.situation === "Employed" && has(s.notice) ? "notice " + s.notice : ""])},
    s.situation === "Available now" ? {l: "", v: ""} : {l: "Can start", v: s.start},
    {l: "US work permit", v: s.permit === "Yes" ? join(["Yes", s.permit_detail], ": ") : s.permit === "No" ? "Arranged by La Junta" : ""},
    {l: "Documents", v: join([s.passport === "Yes" ? join(["Passport valid", has(s.passport_expiry) ? "until " + s.passport_expiry : ""], " ") : "", s.licence === "Yes" ? "Driving licence" : ""], " \u00b7 ")}]);

  return {name: s.name || "", roles: (s.roles || []).join(" \u00b7 "), date, facts, main, side};
}

if (typeof module !== "undefined") module.exports = {has, profileBlocks, cvData};
