#!/usr/bin/env python3
"""Builds the La Junta careers pages into ../site: careers.html (home), roles.html, locations.html,
offer.html and hiring.html. One header, one footer and one stylesheet (careers.css) for all of them."""
import pathlib, html

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent / "site" if (HERE.parent / "site").is_dir() else HERE.parent   # the repository keeps the pages at its root
FORM = "./"          # the profile form
HOME = "careers.html"
BASE = "https://lajuntasoftware.github.io/profile/"

NAV = [("roles.html", "Roles"), ("locations.html", "Where we work"), ("offer.html", "What we offer"), ("hiring.html", "How we hire")]

import hashlib
CSSV = hashlib.sha256((SITE / "careers.css").read_bytes()).hexdigest()[:8]   # a new address whenever the styles change, so no visitor keeps an old copy
ATLANTIC = (HERE / "maps" / "atlantic.svg").read_text()
COAST = (HERE / "maps" / "coast.svg").read_text()


BODIES = {}


def pay(amount):
    return f"<b>${amount}<small>+</small></b>"


def img(name, alt, sizes="(max-width:860px) 100vw, 50vw", lazy=True):
    return (f'<img src="img/{name}.jpg" srcset="img/{name}-960.jpg 960w, img/{name}.jpg 1920w" sizes="{sizes}" '
            f'alt="{html.escape(alt, quote=True)}"{" loading=lazy" if lazy else ""} width="1920" height="1071">')


def bar(current):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    return f"""<div class="wrap bar">
  <a class="brand" href="{HOME}" aria-label="La Junta careers, home"><img src="lj-cream.png" alt=""><b>LA JUNTA</b><i>Careers</i></a>
  <nav class="nav" aria-label="Careers">{links}</nav>
  <a class="apply" href="{FORM}">Send your profile</a>
  <details class="menu"><summary>Menu</summary><div class="menu-panel">{links}<a class="btn light" href="{FORM}">Send your profile</a></div></details>
</div>"""


def head(current, crumb, h1, sub, art=None, alt=""):
    if art == "plan":
        picture = COURT_ART
    elif art:
        picture = f'<div class="band-art">{img(art, alt, "(max-width:860px) 100vw, 1500px", lazy=False)}</div>'
    else:
        picture = ""
    return f"""<header class="dark head head-{current.split('.')[0]}">
{picture}
<div class="wrap">
{bar(current)}
<div class="head-in">
  <p class="crumb"><a href="{HOME}">Careers</a><span>/</span>{crumb}</p>
  <h1>{h1}</h1>
  <p class="sub">{sub}</p>
</div>
</div>
</header>"""


def sec(inner, first=False, ident=None):
    i = f' id="{ident}"' if ident else ""
    return f'<section class="sec{" first" if first else ""}"{i}><div class="wrap"><div class="in">\n{inner}\n</div></div></section>'


def close(title="Send your profile.", text="It takes about 15 minutes and commits you to nothing. We contact you when your profile fits a role.", art=None, alt="", link=("hiring.html", "How we hire")):
    picture = f'<div class="band-art">{img(art, alt, "(max-width:860px) 100vw, 1500px")}</div>' if art else ""
    return f"""<section class="dark close" aria-labelledby="go">
{picture}
<div class="wrap"><div class="close-in">
  <h2 id="go">{title}</h2>
  <p>{text}</p>
  <div class="cta"><a class="btn light" href="{FORM}">Send your profile</a><a class="more" href="{link[0]}">{link[1]}</a></div>
</div></div>
</section>"""


def foot():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV) + f'<a href="{FORM}">Send your profile</a>'
    return f"""<footer class="foot"><div class="wrap foot-in">
  <div><a class="brand" href="{HOME}"><img src="lj-cream.png" alt=""><b>LA JUNTA</b></a><p class="tagline">Racquet sports operations</p></div>
  <nav aria-label="Careers pages">{links}</nav>
  <div class="rpp"><span>With the Registro Profesional de Pádel</span><img src="rpp.png" alt="RPP"></div>
</div></footer>"""


def page(fname, title, desc, body):
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="robots" content="noindex">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Junta">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="{BASE}img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#14223A">
<link rel="icon" href="img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="careers.css?v={CSSV}">
</head>
<body>
{body}
{foot()}
</body>
</html>
"""
    (SITE / fname).write_text(doc, encoding="utf-8")
    BODIES[fname] = body
    return len(doc)


COURT_ART = """<svg class="court-art" viewBox="0 0 760 520" aria-hidden="true"><g transform="rotate(-16 380 260)" fill="none" stroke="rgba(255,255,255,.42)" stroke-width="2">
<rect x="60" y="90" width="640" height="320"/><line x1="157.6" y1="90" x2="157.6" y2="410"/><line x1="602.4" y1="90" x2="602.4" y2="410"/><line x1="157.6" y1="250" x2="602.4" y2="250"/>
<line x1="380" y1="78" x2="380" y2="422" stroke="#C9A96B" stroke-width="3"/></g></svg>"""

# --------------------------------------------------------------------------------------- shared pieces
PLACES = [
    ("New York", "The Reserve Padel, in Manhattan: Hudson Yards and the Upper East Side.", "Two clubs", ""),
    ("Virginia Beach", "A new indoor padel club on the Atlantic coast.", "Opening", "soon"),
    ("The Hamptons and tournament venues", "The pro-am series travels, and the team travels with it.", "Events", ""),
    ("More U.S. locations", "New clubs join La Junta in 2027. Each one needs a team.", "2027", "soon"),
]


def places():
    return '<ul class="places">' + "".join(
        f'<li><h3>{n}</h3><span class="tag {c}">{t}</span><p>{p}</p></li>' for n, p, t, c in PLACES) + "</ul>"


STEPS = [
    ("Send your profile", "About 15 minutes. Add your own CV and, if you have one, a link to a video of you teaching."),
    ("Interview", "A video call with La Junta's team, in English."),
    ("Offer and work authorization", "You receive a written offer. Once you accept, we start your work authorization."),
    ("Training and certification", "You train in the La Junta method and certify with the RPP."),
    ("Start at your club", "You join La Junta's team on site."),
]

# --------------------------------------------------------------------------------------- home
def home():
    hero = f"""<header class="dark hero">
<div class="band-art">{img("hero", "Illustration: three La Junta coaches in navy polos arrive at a padel club at night, with the city skyline behind the court.", "(max-width:860px) 100vw, 1500px", lazy=False).replace('height="1071"', 'height="885" fetchpriority="high"')}</div>
<div class="wrap">
{bar(HOME)}
<div class="hero-in">
  <div class="pitch">
    <p class="crumb">Careers at La Junta</p>
    <h1>Your padel career, in the United States.</h1>
    <p class="sub">La Junta hires padel professionals from Spain to coach and manage clubs in the U.S. We employ you, sponsor your work authorization and train you in our method.</p>
    <div class="cta"><a class="btn light" href="{FORM}">Send your profile</a><a class="more" href="roles.html">See the roles</a></div>
  </div>
  <dl class="facts">
    <div><dt>$50,000+</dt><dd>a year as a coach</dd></div>
    <div><dt>$70,000+</dt><dd>a year as a sport director or club manager</dd></div>
  </dl>
</div>
</div>
</header>"""

    why = sec(f"""<div class="split">
  <div>
    <h2 id="why">Padel is just starting in the United States.</h2>
    <p class="lead">The people who will lead its clubs are being hired now. Spain has decades of padel and thousands of trained coaches. The U.S. has new clubs and few people who have taught or managed the sport.</p>
    <p>La Junta manages racquet sports operations for club owners, and builds its teams with professionals from Spain. Our team works in sports programming and club management at The Reserve Padel in New York.</p>
  </div>
  <figure class="fig">{img("prep", "Illustration: two La Junta coaches prepare a session beside a basket of balls while two players wait on the padel court.")}</figure>
</div>
<dl class="proof">
  <div><dt>2</dt><dd>clubs in Manhattan: Hudson Yards and the Upper East Side</dd></div>
  <div><dt>12</dt><dd>pro-am tournaments in The Reserve's series since 2024</dd></div>
  <div><dt>6</dt><dd>locations where the series has been played</dd></div>
</dl>""", first=True)

    offer = sec(f"""<h2 id="offer">What we offer</h2>
<ul class="offer">
  <li><h3>A contract with La Junta</h3><p>You are employed and directed by La Junta, with a salary. You join a team with a method, not a list of freelancers.</p></li>
  <li><h3>Your work authorization, handled</h3><p>We sponsor it and manage the process. You do not need a permit to apply.</p></li>
  <li><h3>Training and certification</h3><p>You train in the La Junta method before you start, and you certify with the Registro Profesional de Pádel.</p></li>
  <li><h3>Help with housing</h3><p>We help you find a place to live. In some offers, housing is part of the contract.</p></li>
</ul>
<a class="more" href="offer.html">Read the full offer</a>""")

    where = sec(f"""<h2 id="where">Where you could work</h2>
<figure class="mapfig mapwide only-wide">{ATLANTIC}</figure>
<figure class="mapfig mapwide only-narrow">{COAST}</figure>
{places().replace('class="places"', 'class="places two"')}
<a class="more" href="locations.html">See where we work</a>""")

    rungs = [
        ("Coach", "You teach lessons and clinics, and learn how a U.S. club works.", "50,000"),
        ("Head coach", "You lead the coaches at your club and its academy.", None),
        ("Sport director", "You own the programming: clinics, leagues, events and the team.", "70,000"),
        ("Club manager", "You run the club: its people, its members and its results.", "70,000"),
    ]
    lad = "".join(
        f'<li><div class="rung-pay{"" if p else " none"}">{pay(p) + "<span>a year</span>" if p else "<span>Stated in your offer</span>"}</div>'
        f'<div class="rung"><h3>{n}</h3><p>{d}</p></div></li>' for n, d, p in rungs)
    path = sec(f"""<h2 id="path">What you can earn, and where it can take you</h2>
<p class="lead">Every club La Junta takes on needs these four roles. When one opens, we look at our own team first.</p>
<ol class="ladder">{lad}</ol>
<p class="fine">Annual pay in U.S. dollars. Your offer states the full package, including housing where it applies.</p>
<a class="more" href="roles.html">See what each role does</a>""")

    body = hero + "\n<main>\n" + why + offer + where + path + "\n" + close(
        art="team", alt="Illustration: three La Junta coaches walk beside a padel court with their team bags.") + "\n</main>"
    return page(HOME, "Careers at La Junta: your padel career, in the United States",
                "La Junta hires padel professionals from Spain to coach and manage clubs in the United States. Contract, work authorization, training and certification.", body)


# --------------------------------------------------------------------------------------- roles
ROLES = [
    ("coach", "Coach", "50,000", "Head coach", "head-coach",
     "You teach. Private lessons, clinics, academy groups and guided matches fill your week, and members come back because of you.",
     ["Teach private lessons and group clinics", "Run academy groups, guided matches and social play", "Set each new player's level in their first class", "Work the club's tournaments and events"],
     ["Experience teaching padel", "English good enough to teach a full lesson", "Ease with people: members come for the sport and for the club", "An RPP certification helps. It is not required to apply"]),
    ("head-coach", "Head coach", None, "Sport director", "sport-director",
     "You lead the coaches at your club and run its academy. You still teach, and you make the other coaches better.",
     ["Lead the club's coaches day to day", "Run the academy: levels, groups and progress", "Watch classes and give each coach feedback", "Teach lessons and clinics yourself"],
     ["Several years teaching padel", "Experience leading coaches or running an academy", "English good enough to lead a team"]),
    ("sport-director", "Sport director", "70,000", "Club manager", "club-manager",
     "You own the programming: what happens on every court, every hour of the week, and who runs it.",
     ["Build the weekly schedule: clinics, leagues, academy and events", "Lead the coaches and the front desk", "Direct the club's tournaments", "Follow the numbers: which programs fill, and which need to change"],
     ["Experience directing a club's sports area, an academy or tournaments", "Experience leading a team", "Professional English"]),
    ("club-manager", "Club manager", "70,000", None, None,
     "You run the club: its people, its members and its results. The owner keeps the club; you and La Junta manage how it works.",
     ["Manage the club day to day: the team, the members and the service", "Answer for the club's results", "Apply the La Junta method and report on it every month", "Work with the club's owner"],
     ["Experience managing a club or a business with a team", "Comfort with numbers and reporting", "Professional English"]),
]


def roles():
    out = []
    for k, (rid, name, amount, nxt, nid, lead, does, looks) in enumerate(ROLES):
        payblock = f'<p class="role-pay">{pay(amount)}<span>a year</span></p>' if amount else '<p class="role-pay"><span>Pay stated in your offer</span></p>'
        nextline = f'<p class="role-next">Next step: <a href="#{nid}">{nxt}</a></p>' if nxt else ""
        li = lambda xs: "".join(f"<li><span>{x}</span></li>" for x in xs)
        out.append(sec(f"""<article class="role">
  <div class="role-h"><h2>{name}</h2>{payblock}{nextline}</div>
  <div>
    <p class="lead">{lead}</p>
    <div class="cols2">
      <div><h3>What you do</h3><ul class="sq">{li(does)}</ul></div>
      <div><h3>What we look for</h3><ul class="sq">{li(looks)}</ul></div>
    </div>
  </div>
</article>""", first=(k == 0), ident=rid))
    body = head("roles.html", "Roles", "Four roles in every club.",
                "Every club La Junta manages needs the same team. You can join in any of these roles and move from one to the next.",
                art="class", alt="Illustration: a La Junta coach, seen from behind, feeds a ball to two players on a padel court at night.") \
        + "\n<main>\n" + "".join(out) + "\n" + close() + "\n</main>"
    return page("roles.html", "Roles: coach, head coach, sport director and club manager | La Junta careers",
                "The four roles La Junta hires for at padel clubs in the United States, what each one does and what we look for.", body)


# --------------------------------------------------------------------------------------- locations
def locations():
    blocks = f"""<div class="where loc">
  <figure class="mapfig">{COAST}</figure>
  <ul class="locs">
    <li>
      <h2>New York</h2>
      <p class="lead">The Reserve Padel has two clubs in Manhattan, at Hudson Yards and on the Upper East Side, with five courts between them.</p>
      <p>It is where La Junta's team works today, in sports programming and club management.</p>
    </li>
    <li>
      <h2>Virginia Beach</h2>
      <p class="lead">A new indoor padel club on the Atlantic coast.</p>
      <p>A club that opens needs its whole team at once: coaches, a head coach, a sport director and a club manager.</p>
    </li>
    <li>
      <h2>The Hamptons and tournament venues</h2>
      <p class="lead">The Reserve's pro-am series has played 12 tournaments since 2024, in six locations.</p>
      <p>Our team has directed tournaments in the series on court. From 2027 it runs as the Reserve Invitationals Circuit, and the team travels with it.</p>
    </li>
    <li>
      <h2>More U.S. locations</h2>
      <p class="lead">New clubs join La Junta in 2027.</p>
      <p>Each one needs a team. Your profile tells us where you would fit.</p>
    </li>
  </ul>
</div>"""
    body = head("locations.html", "Where we work", "New York today. More of the United States in 2027.",
                "You could work at a club in Manhattan, at a club that is about to open, or at the tournaments in between.",
                art="court", alt="Illustration: an empty padel court lit at night, with the city skyline beyond the glass.") \
        + "\n<main>\n" + sec(blocks, first=True) + "\n" + close() + "\n</main>"
    return page("locations.html", "Where we work: New York, Virginia Beach and the Hamptons | La Junta careers",
                "Where La Junta's coaches, sport directors and club managers work in the United States.", body)


# --------------------------------------------------------------------------------------- offer
def offer():
    rows = f"""<ul class="rows">
  <li><h2>A contract with La Junta</h2><div><p class="lead">You are employed and directed by La Junta, with a salary.</p><p>You join a team with a method, not a list of freelancers. Your offer states your role, your club and your full package before you decide.</p></div></li>
  <li><h2>Your work authorization</h2><div><p class="lead">We sponsor your U.S. work authorization and manage the process.</p><p>You do not need a permit to apply. We start once you accept your offer.</p></div></li>
  <li><h2>Training and certification</h2><div><p class="lead">You train in the La Junta method before you start at your club.</p><p>You also certify with the Registro Profesional de Pádel. If you already hold it, that part is done.</p></div></li>
  <li><h2>Housing</h2><div><p class="lead">We help you find a place to live.</p><p>In some offers, housing is part of the contract. Your offer says which applies to you.</p></div></li>
  <li><h2>Pay</h2><div><div class="paypair">
      <div>{pay("50,000")}<span>Coach</span><em>a year</em></div>
      <div>{pay("70,000")}<span>Sport director or club manager</span><em>a year</em></div>
    </div><p class="fine">Annual pay in U.S. dollars. Your offer states the full package, including housing where it applies.</p></div></li>
  <li><h2>A path</h2><div><p class="lead">Coach, head coach, sport director, club manager.</p><p>Every club La Junta takes on needs these four roles. When one opens, we look at our own team first.</p><a class="more" href="roles.html" style="margin-top:22px">See the roles</a></div></li>
</ul>"""
    body = head("offer.html", "What we offer", "A contract, a work authorization and a team.",
                "What La Junta provides when you join, from your offer to your first day at the club.",
                art="team", alt="Illustration: three La Junta coaches walk beside a padel court with their team bags.") \
        + "\n<main>\n" + sec(rows, first=True) + "\n" + close() + "\n</main>"
    return page("offer.html", "What we offer: contract, work authorization, training and pay | La Junta careers",
                "What La Junta offers padel professionals who join its team in the United States.", body)


# --------------------------------------------------------------------------------------- hiring
FAQ = [
    ("Do I need a U.S. work permit to apply?", "No. La Junta sponsors your work authorization and manages the process."),
    ("Do I need an RPP certification?", "No. If you do not have one, you certify with the RPP as part of your training."),
    ("How much English do I need?", "Enough to teach a full lesson. The form asks you about it directly."),
    ("Is housing included?", "It depends on the offer. We either help you find housing or include it in your contract."),
    ("I already have a degree and a career in Spain. Is this for me?", "Yes. We hire coaches, and we hire people who can lead a team and manage a club."),
    ("What happens after I send my profile?", "We contact you when your profile fits a role. Your profile stays on file for the roles that open later."),
]


def hiring():
    steps = "".join(f"<li><h3>{t}</h3><p>{p}</p></li>" for t, p in STEPS)
    prep = """<div class="split rev" style="align-items:start">
  <div><h2>What to have ready</h2><p class="lead">The profile takes about 15 minutes. It builds your CV in La Junta's format as you fill it in.</p></div>
  <ul class="sq" style="margin-top:8px">
    <li><span>Your own CV, as a PDF or Word file</span></li>
    <li><span>A link to a video of you teaching, if you have one</span></li>
    <li><span>Your certifications and the clubs where you have worked</span></li>
    <li><span>One person who can speak for your work, and how to reach them</span></li>
  </ul>
</div>"""
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    body = head("hiring.html", "How we hire", "From your profile to your first day.",
                "Five steps. You know your role, your club and your pay before you commit to anything.", art="plan") \
        + "\n<main>\n" + sec(f'<h2>Five steps</h2>\n<ol class="steps">{steps}</ol>', first=True) + sec(prep) \
        + sec(f'<h2>Questions</h2>\n<div class="faq">{faq}</div>') + "\n" + close(link=("roles.html", "See the roles")) + "\n</main>"
    return page("hiring.html", "How we hire: five steps | La Junta careers",
                "How La Junta hires padel professionals for clubs in the United States, what to have ready and common questions.", body)


# --------------------------------------------------------------------------------------- review copy
REVIEW = [("careers.html", "home", "Portada"), ("roles.html", "roles", "Roles"), ("locations.html", "where-we-work", "Where we work"),
          ("offer.html", "what-we-offer", "What we offer"), ("hiring.html", "how-we-hire", "How we hire")]


def review():
    """One page with the five pages one after another, for comments in Claude. Written to ../review/index.html."""
    import re, shutil
    out = HERE.parent / "review"
    (out / "img").mkdir(parents=True, exist_ok=True)
    for f in ("careers.css", "lj-cream.png", "rpp.png"):
        shutil.copy(SITE / f, out / f)
    for f in (SITE / "img").glob("*.jpg"):
        if f.name != "og.jpg":
            shutil.copy(f, out / "img" / f.name)
    anchors = {f: a for f, a, _ in REVIEW}
    jump = " · ".join(f'<a href="#{a}">{t}</a>' for _, a, t in REVIEW)
    parts = []
    for n, (fname, anchor, label) in enumerate(REVIEW, 1):
        b = BODIES[fname]
        for f, a in anchors.items():
            b = b.replace(f'href="{f}"', f'href="#{a}"')
        b = b.replace(f'href="{FORM}"', f'href="{BASE}"')
        b = b.replace('id="go"', f'id="go-{n}"').replace('aria-labelledby="go"', f'aria-labelledby="go-{n}"')
        b = b.replace("<main>", "<div>").replace("</main>", "</div>")
        if n > 1:
            b = re.sub(r'id="(why|offer|where|path)"', "", b)
        parts.append(f'<div class="rv-page" id="{anchor}"><p class="rv-label"><b>{n} / {len(REVIEW)}</b> {label} <span>{fname}</span></p>\n{b}\n</div>')
    f = foot()
    for fn, a in anchors.items():
        f = f.replace(f'href="{fn}"', f'href="#{a}"')
    f = f.replace(f'href="{FORM}"', f'href="{BASE}"')
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>La Junta careers: copia de revisión</title>
<meta name="claude:search" content="Review copy of the La Junta careers website. Its five pages (home, roles, where we work, what we offer, how we hire) are shown one after another on a single page so they can be read and commented on. White page with navy bands, illustrations of padel coaches and two maps.">
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="careers.css">
<style>
.rv-top{{background:#F1EEE7;color:#14223A;font-size:15px;line-height:1.5;padding:14px 24px;border-bottom:1px solid #D7DCE3}}
.rv-top b{{font-weight:600}}
.rv-top a{{font-weight:600;text-underline-offset:4px}}
.rv-label{{background:#F1EEE7;color:#14223A;font-size:14px;padding:9px 24px;border-top:1px solid #D7DCE3;border-bottom:1px solid #D7DCE3}}
.rv-label b{{font-weight:600;margin-right:8px}}
.rv-label span{{color:#55627A;margin-left:8px}}
.rv-page{{scroll-margin-top:0}}
</style>
</head>
<body>
<div class="rv-top" lang="es"><b>Copia de revisión.</b> Las cinco páginas de la web van una detrás de otra para poder comentar sobre cualquier punto. Ir a: {jump}</div>
{chr(10).join(parts)}
{f}
</body>
</html>
"""
    (out / "index.html").write_text(doc, encoding="utf-8")
    return len(doc)


if __name__ == "__main__":
    for f in (home, roles, locations, offer, hiring, review):
        print(f.__name__, f())
