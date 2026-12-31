#!/usr/bin/env python3
"""Builds the La Junta careers pages: careers.html (home), roles.html, locations.html, offer.html and hiring.html,
with one header, one footer and one stylesheet (careers.css). The pages are written in English; es.json holds the
Spanish of every text, and careers-lang.js (written here too) switches between the two. Also writes ../review/, a
single page with the five pages one after another, used to collect comments."""
import pathlib, html, hashlib, json, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent / "site" if (HERE.parent / "site").is_dir() else HERE.parent   # the repository keeps the pages at its root
FORM = "./"          # the profile form
HOME = "careers.html"
BASE = "https://lajuntasoftware.github.io/profile/"

NAV = [("roles.html", "Roles"), ("locations.html", "Where we work"), ("offer.html", "What we offer"), ("hiring.html", "How we hire")]

WORLD = (HERE / "maps" / "world.svg").read_text(encoding="utf-8")   # Americas, Europe and Africa, nine places
TWO = (HERE / "maps" / "two.svg").read_text(encoding="utf-8")       # the same places on two stacked maps, for narrow columns
ES = json.loads((HERE / "es.json").read_text(encoding="utf-8"))
# Text that reads the same in both languages
SAME = {"LA JUNTA", "EN", "ES", "/", "+", "Roles", "2027", "Miami", "Colorado", "Texas", "Madrid", "Nigeria", "Virginia Beach"}

BODIES, TITLES = {}, {}


def version(*names):
    """A short tag that changes whenever one of these files changes, so no visitor keeps an old copy."""
    h = hashlib.sha256()
    for n in names:
        h.update((SITE / n).read_bytes())
    return h.hexdigest()[:8]


def pay(amount):
    return f"<b>${amount}<small>+</small></b>"


def img(name, alt, sizes="(max-width:860px) 100vw, 50vw", lazy=True, height=1071, extra=""):
    return (f'<img src="img/{name}.jpg" srcset="img/{name}-960.jpg 960w, img/{name}.jpg 1920w" sizes="{sizes}" '
            f'alt="{html.escape(alt, quote=True)}"{" loading=lazy" if lazy else ""} width="1920" height="{height}"{extra}>')


LANG = ('<div class="lang" role="group" aria-label="Language / Idioma"><button type="button" data-lang="en" lang="en" aria-label="English" aria-pressed="true">EN</button>'
        '<button type="button" data-lang="es" lang="es" aria-label="Español" aria-pressed="false">ES</button></div>')


def bar(current):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    return f"""<div class="wrap bar">
  <a class="brand" href="{HOME}" aria-label="La Junta careers, home"><img src="lj-cream.png" alt=""><b>LA JUNTA</b><i>Careers</i></a>
  <nav class="nav" aria-label="Careers">{links}</nav>
  <a class="apply" href="{FORM}">Send your profile</a>
  {LANG}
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


def close(art=None, alt="", link=("hiring.html", "How we hire")):
    picture = f'<div class="band-art">{img(art, alt, "(max-width:860px) 100vw, 1500px")}</div>' if art else ""
    return f"""<section class="dark close" aria-labelledby="go">
{picture}
<div class="wrap"><div class="close-in">
  <h2 id="go">Send your profile.</h2>
  <p>It takes about 15 minutes and commits you to nothing. We contact you when your profile fits a role.</p>
  <div class="cta"><a class="btn light" href="{FORM}">Send your profile</a><a class="more" href="{link[0]}">{link[1]}</a></div>
</div></div>
</section>"""


def foot():
    links = "".join(f'<a href="{h}">{t}</a>' for h, t in NAV) + f'<a href="{FORM}">Send your profile</a>'
    return f"""<footer class="foot"><div class="wrap foot-in">
  <div><a class="brand" href="{HOME}"><img src="lj-cream.png" alt=""><b>LA JUNTA</b></a><p class="tagline">Racquet sports operations</p></div>
  <nav aria-label="Careers pages">{links}</nav>
</div></footer>"""


# Before the page is drawn: if the visitor chose Spanish (or the link says ?lang=es), hold the page until the texts are swapped.
LANG_HEAD = ("<script>try{var l=new URLSearchParams(location.search).get('lang')||localStorage.getItem('lj-careers-lang');"
             "if(l==='es'){document.documentElement.className='lang-wait';setTimeout(function(){document.documentElement.className=''},2000)}}catch(e){}</script>")


def page(fname, title, body):
    TITLES[fname] = title
    BODIES[fname] = body
    return fname


def write_pages():
    cssv, jsv = version("careers.css"), version("careers-lang.js")
    for fname, body in BODIES.items():
        title = TITLES[fname]
        desc = DESCS[fname]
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
{LANG_HEAD}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="careers.css?v={cssv}">
</head>
<body>
{body}
{foot()}
<script src="careers-lang.js?v={jsv}"></script>
</body>
</html>
"""
        (SITE / fname).write_text(doc, encoding="utf-8")
        print(fname, len(doc))


COURT_ART = """<svg class="court-art" viewBox="0 0 760 520" aria-hidden="true"><g transform="rotate(-16 380 260)" fill="none" stroke="rgba(255,255,255,.42)" stroke-width="2">
<rect x="60" y="90" width="640" height="320"/><line x1="157.6" y1="90" x2="157.6" y2="410"/><line x1="602.4" y1="90" x2="602.4" y2="410"/><line x1="157.6" y1="250" x2="602.4" y2="250"/>
<line x1="380" y1="78" x2="380" y2="422" stroke="#C9A96B" stroke-width="3"/></g></svg>"""

DESCS = {
    "careers.html": "La Junta hires padel professionals from Spain to coach and manage clubs in the United States. Contract, work authorization, training and certification.",
    "roles.html": "The roles La Junta hires for at padel clubs in the United States, what each one does and what we look for.",
    "locations.html": "Where La Junta's coaches, sport directors and club managers work, in the United States and beyond.",
    "offer.html": "What La Junta offers padel professionals who join its team in the United States.",
    "hiring.html": "How La Junta hires padel professionals for clubs in the United States, what to have ready and common questions.",
}

PAY_COACH, PAY_LEAD = "65,000", "85,000"
PAY_NOTE = ("These are minimum annual salaries in U.S. dollars. Pay can be higher depending on where in the U.S. the club is, and roles outside the U.S. "
            "have their own pay. Your offer states the full package, including housing where it applies.")

STEPS = [
    ("Send your profile", "About 15 minutes. Add your own CV and, if you have one, a link to a video of you teaching."),
    ("Interview", "A video call with La Junta's team, in English."),
    ("Offer and work authorization", "You receive a written offer. Once you accept, we start your work authorization application."),
    ("Training and certification", "You train in the La Junta method and complete your coaching certification."),
    ("Start at your club", "Once your work authorization is approved, you join La Junta's team on site."),
]


# --------------------------------------------------------------------------------------- home
def home():
    hero = f"""<header class="dark hero">
<div class="band-art">{img("hero", "Illustration: three La Junta coaches in navy polos arrive at a padel club at night, with the city skyline behind the court.", "(max-width:860px) 100vw, 1500px", lazy=False, height=885, extra=' fetchpriority="high"')}</div>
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
    <div><dt>${PAY_COACH}+</dt><dd>a year minimum as a coach</dd></div>
    <div><dt>${PAY_LEAD}+</dt><dd>a year minimum as a sport director or club manager</dd></div>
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
<ul class="stats">
  <li><b>10+ clubs</b><span>in the United States</span></li>
  <li><b>Tournaments and events</b><span>We organize and take part in padel events across the U.S., where we are a major name.</span></li>
  <li><b>Around the world</b><span>Cities in Spain, Nigeria and beyond.</span></li>
</ul>""", first=True)

    offer = sec("""<h2 id="offer">What we offer</h2>
<ul class="offer">
  <li><h3>A contract with La Junta</h3><p>You are employed and directed by La Junta, with a salary. You join a team with a method, not a list of freelancers.</p></li>
  <li><h3>Your work authorization, supported</h3><p>We sponsor your application and manage the process with you. You do not need a permit to apply.</p></li>
  <li><h3>Training and certification</h3><p>You train in the La Junta method before you start, and you complete a recognized coaching certification.</p></li>
  <li><h3>Help with housing</h3><p>We help you find a place to live. In some offers, housing is part of the contract.</p></li>
</ul>
<a class="more" href="offer.html">Read the full offer</a>""")

    places = [
        ("New York", "Two clubs", "", "The Reserve Padel, in Manhattan: Hudson Yards and the Upper East Side."),
        ("Virginia Beach", "Opening", "soon", "A new indoor padel club on the Atlantic coast."),
        ("Across the United States", "2027", "soon", "Miami, Los Angeles, Colorado and Texas, and tournament venues such as the Hamptons."),
        ("Around the world", "Worldwide", "", "Madrid and Nigeria. Roles outside the U.S. have their own pay."),
    ]
    plist = "".join(f'<li><h3>{n}</h3><span class="tag {c}">{t}</span><p>{p}</p></li>' for n, t, c, p in places)
    where = sec(f"""<h2 id="where">Where you could work</h2>
<figure class="mapfig mapwide only-wide">{WORLD}</figure>
<figure class="mapfig mapwide only-narrow">{TWO}</figure>
<ul class="places two">{plist}</ul>
<a class="more" href="locations.html">See where we work</a>""")

    rungs = [
        ("Coach", "You teach lessons and clinics, and learn how a U.S. club works.", PAY_COACH),
        ("Sport director / Club manager", "You own the programming and run the club: its team, its members, its events and its results.", PAY_LEAD),
    ]
    lad = "".join(f'<li><div class="rung-pay">{pay(p)}<span>a year, minimum</span></div><div class="rung"><h3>{n}</h3><p>{d}</p></div></li>' for n, d, p in rungs)
    path = sec(f"""<h2 id="path">What you can earn, and where it can take you</h2>
<p class="lead">Every club La Junta takes on needs coaches and someone to lead them. When a role opens, we look at our own team first.</p>
<ol class="ladder two">{lad}</ol>
<p class="lead ladder-note">You and La Junta review your contract together at regular intervals. We value the people who work with us, and we want you to grow as padel and La Junta grow around the world. As you meet your goals and what is expected of you, there is always room to take on more.</p>
<p class="fine">{PAY_NOTE}</p>
<a class="more" href="roles.html">See what each role does</a>""")

    body = hero + "\n<main>\n" + why + offer + where + path + "\n" + close(
        art="team", alt="Illustration: three La Junta coaches walk beside a padel court with their team bags.") + "\n</main>"
    return page(HOME, "Careers at La Junta: your padel career, in the United States", body)


# --------------------------------------------------------------------------------------- roles
ROLES = [
    ("coach", "Coach", PAY_COACH, ("sport-director", "Sport director or club manager"),
     "You teach. Private lessons, clinics, academy groups and guided matches fill your week, and members come back because of you.",
     ["Teach private lessons and group clinics", "Run academy groups, guided matches and social play", "Set each new player's level in their first class",
      "Work the club's tournaments and events"],
     ["Proven experience teaching padel to players of every level", "Recognized padel coaching certifications",
      "Working English, enough to lead a full lesson with confidence", "A professional manner: punctual, reliable and focused on the member",
      "Patience, energy and the judgment to adapt each class to the player"]),
    ("sport-director", "Sport director", PAY_LEAD, None,
     "You own the programming: what happens on every court, every hour of the week, and who runs it.",
     ["Build the weekly schedule: clinics, leagues, academy and events", "Keep the club as full as possible, on every court and at every hour",
      "Teach lessons and clinics yourself", "Lead the club's coaches", "Watch classes and give each coach feedback",
      "Run the academy: levels, groups and progress",
      "Create leagues, social events and programs that bring in new players and keep members coming back", "Direct the club's tournaments",
      "Work hand in hand with the club manager on memberships, pricing, promotions and the club's goals",
      "Follow the numbers: which programs fill, and which need to change"],
     ["Experience directing a club's sports area, an academy or tournaments", "Several years teaching padel", "Recognized padel coaching certifications",
      "Experience leading and developing a team of coaches", "Commercial sense: filling courts, selling programs and keeping members",
      "Strong organization, enough to plan a full week across every court", "Leadership, energy and a constant focus on the member",
      "The ability to work hand in hand with the club manager", "Professional English"]),
    ("club-manager", "Club manager", PAY_LEAD, None,
     "You run the club: its people, its members and its results. The owner keeps the club; you and La Junta manage how it works.",
     ["Manage the club day to day: the team, the members and the service", "Run operations: opening hours, bookings, maintenance and suppliers",
      "Hire, train and lead the club's staff, and plan their shifts", "Sell and manage memberships: plans, renewals and keeping members",
      "Set pricing and promotions that fill courts and grow revenue", "Work hand in hand with the sport director on the schedule, programs and events",
      "Look after the member experience: welcome, service and complaints", "Manage the budget, revenue and costs", "Answer for the club's results",
      "Apply the La Junta method and report on it every month", "Work with the club's owner"],
     ["Experience managing a club or a business with a team", "Experience running a sports or hospitality operation day to day",
      "Experience selling and keeping memberships", "Leadership: hiring, training and developing people", "Comfort with numbers and reporting",
      "Commercial sense: pricing, promotions and revenue", "The ability to work hand in hand with the sport director and the owner",
      "Organization, calm under pressure and a constant focus on the member", "Professional English"]),
]


def roles():
    out = []
    li = lambda xs: "".join(f"<li><span>{x}</span></li>" for x in xs)
    for k, (rid, name, amount, nxt, lead, does, looks) in enumerate(ROLES):
        nextline = f'<p class="role-next">Next step: <a href="#{nxt[0]}">{nxt[1]}</a></p>' if nxt else ""
        out.append(sec(f"""<article class="role">
  <div class="role-h"><h2>{name}</h2><p class="role-pay">{pay(amount)}<span>a year, minimum</span></p>{nextline}</div>
  <div>
    <p class="lead">{lead}</p>
    <div class="cols2">
      <div><h3>What you do</h3><ul class="sq">{li(does)}</ul></div>
      <div><h3>What we look for</h3><ul class="sq">{li(looks)}</ul></div>
    </div>
  </div>
</article>""", first=(k == 0), ident=rid))
    body = head("roles.html", "Roles", "A team in every club.",
                "Every club La Junta manages needs a full team. These are the roles we hire for most, and more open as we grow. You can join in any of them and move from one to the next.",
                art="class", alt="Illustration: a La Junta coach, seen from behind, feeds a ball to two players on a padel court at night.") \
        + "\n<main>\n" + "".join(out) + "\n" + close() + "\n</main>"
    return page("roles.html", "Roles: coach, sport director and club manager | La Junta careers", body)


# --------------------------------------------------------------------------------------- locations
def locations():
    blocks = f"""<div class="where loc">
  <figure class="mapfig">{TWO}</figure>
  <ul class="locs">
    <li>
      <h2>New York</h2>
      <p class="lead">The Reserve Padel has two clubs in Manhattan, at Hudson Yards and on the Upper East Side, with five courts between them.</p>
      <p>It is where La Junta's team works today, in sports programming and club management.</p>
    </li>
    <li>
      <h2>Virginia Beach</h2>
      <p class="lead">A new indoor padel club on the Atlantic coast.</p>
      <p>A club that opens needs its whole team at once: coaches, a sport director and a club manager.</p>
    </li>
    <li>
      <h2>Tournaments and events</h2>
      <p class="lead">La Junta's team organizes and takes part in padel tournaments and events across the United States.</p>
      <p>From the Hamptons to venues around the country, the team travels with them. It is a part of U.S. padel where we are a major name.</p>
    </li>
    <li>
      <h2>More of the United States</h2>
      <p class="lead">Miami, Los Angeles, Colorado and Texas.</p>
      <p>New clubs join La Junta in 2027. Each one needs a team, and your profile tells us where you would fit.</p>
    </li>
    <li>
      <h2>Outside the United States</h2>
      <p class="lead">Madrid and Nigeria.</p>
      <p>La Junta also works outside the United States. Roles there have their own pay and conditions.</p>
    </li>
  </ul>
</div>"""
    body = head("locations.html", "Where we work", "New York today. More of the United States in 2027.",
                "You could work at a club in Manhattan, at a club that is about to open, or at tournaments and events across the country.",
                art="court", alt="Illustration: an empty padel court lit at night, with the city skyline beyond the glass.") \
        + "\n<main>\n" + sec(blocks, first=True) + "\n" + close() + "\n</main>"
    return page("locations.html", "Where we work | La Junta careers", body)


# --------------------------------------------------------------------------------------- offer
def offer():
    rows = f"""<ul class="rows">
  <li><h2>A contract with La Junta</h2><div><p class="lead">You are employed and directed by La Junta, with a salary.</p><p>You join a team with a method, not a list of freelancers. Your offer states your role, your club and your full package before you decide.</p></div></li>
  <li><h2>Your work authorization</h2><div><p class="lead">We sponsor your U.S. work authorization application and manage the process with you.</p><p>You do not need a permit to apply. We start once you accept your offer. The U.S. authorities decide each application.</p></div></li>
  <li><h2>Training and certification</h2><div><p class="lead">You train in the La Junta method before you start at your club.</p><p>You also complete a recognized coaching certification. If you already hold one, that part is done.</p></div></li>
  <li><h2>Housing</h2><div><p class="lead">We help you find a place to live.</p><p>In some offers, housing is part of the contract. Your offer says which applies to you.</p></div></li>
  <li><h2>Pay</h2><div><div class="paypair">
      <div>{pay(PAY_COACH)}<span>Coach</span><em>a year, minimum</em></div>
      <div>{pay(PAY_LEAD)}<span>Sport director or club manager</span><em>a year, minimum</em></div>
    </div><p class="fine">{PAY_NOTE}</p></div></li>
  <li><h2>A path</h2><div><p class="lead">Coach, sport director, club manager.</p><p>When a role opens, we look at our own team first. You and La Junta review your contract together at regular intervals, and there is room to take on more as you meet your goals.</p><a class="more" href="roles.html" style="margin-top:22px">See the roles</a></div></li>
</ul>"""
    body = head("offer.html", "What we offer", "A contract, a work authorization and a team.",
                "What La Junta provides when you join, from your offer to your first day at the club.",
                art="team", alt="Illustration: three La Junta coaches walk beside a padel court with their team bags.") \
        + "\n<main>\n" + sec(rows, first=True) + "\n" + close() + "\n</main>"
    return page("offer.html", "What we offer: contract, work authorization, training and pay | La Junta careers", body)


# --------------------------------------------------------------------------------------- hiring
FAQ = [
    ("Do I need a U.S. work permit to apply?", "No. If you receive an offer, La Junta sponsors your work authorization application and manages the process. The U.S. authorities decide each application."),
    ("Do I need a certification?", "It helps. If you do not have one, you certify as part of your training."),
    ("How much English do I need?", "Enough to teach a full lesson. The form asks you about it directly."),
    ("Is housing included?", "It depends on the offer. We either help you find housing or include it in your contract."),
    ("I already have a degree and a career in Spain. Is this for me?", "Yes. We hire coaches, and we hire people who can lead a team and manage a club. In some roles, you can earn up to $100,000 in your first year."),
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
    return page("hiring.html", "How we hire: five steps | La Junta careers", body)


# --------------------------------------------------------------------------------------- Spanish
def texts(markup):
    """Every text a visitor reads in a piece of page: text between tags, alt and aria-label."""
    markup = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", markup)
    found = [html.unescape(re.sub(r"\s+", " ", t).strip()) for t in re.findall(r">([^<>]+)<", markup)]
    found += [html.unescape(v) for v in re.findall(r'(?:alt|aria-label)="([^"]+)"', markup)]
    return [t for t in found if t]


def check_spanish():
    used = set()
    for body in list(BODIES.values()) + [foot()]:
        used.update(texts(body))
    used.update(TITLES.values())
    ignore = SAME | {"Language / Idioma", "English", "Español"}
    missing = sorted(t for t in used if t not in ES and t not in ignore and re.search(r"[A-Za-z]{2}", t))
    if missing:
        print("\nNO SPANISH FOR:")
        for t in missing:
            print("  " + json.dumps(t, ensure_ascii=False))
        sys.exit(1)
    return {k: v for k, v in ES.items() if k in used}


LANG_JS = r"""/* Language switch for the La Junta careers pages. The pages are written in English; ES maps each English text to its Spanish.
   Written by gen/build.py from gen/es.json: change the texts there, not here. */
(function(){
var ES=__DICT__;
var KEY='lj-careers-lang',items=[],skip='.rv-top,.rv-label,.lang,script,style',n;
var norm=function(t){return t.replace(/\s+/g,' ').trim()};
var walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
while(n=walk.nextNode()){
  var k=norm(n.data);
  if(ES[k]&&!n.parentElement.closest(skip))items.push({node:n,en:n.data,es:n.data.replace(n.data.trim(),function(){return ES[k]})});
}
document.querySelectorAll('[alt],[aria-label]').forEach(function(e){
  if(e.closest(skip))return;
  ['alt','aria-label'].forEach(function(a){var v=e.getAttribute(a);if(v&&ES[v])items.push({el:e,attr:a,en:v,es:ES[v]})});
});
var title={en:document.title,es:ES[document.title]||document.title};
var buttons=document.querySelectorAll('.lang button');
function set(lang){
  items.forEach(function(i){if(i.node)i.node.data=i[lang];else i.el.setAttribute(i.attr,i[lang])});
  document.title=title[lang];
  document.documentElement.lang=lang;
  buttons.forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.lang===lang))});
}
buttons.forEach(function(b){b.addEventListener('click',function(){
  var y=b.getBoundingClientRect().top;
  set(b.dataset.lang);
  window.scrollBy(0,b.getBoundingClientRect().top-y);
  try{localStorage.setItem(KEY,b.dataset.lang)}catch(e){}
})});
var want;
try{want=new URLSearchParams(location.search).get('lang')}catch(e){}
if(want==='es'||want==='en'){try{localStorage.setItem(KEY,want)}catch(e){}}
else{try{want=localStorage.getItem(KEY)}catch(e){}}
if(want==='es')set('es');
document.documentElement.classList.remove('lang-wait');
})();
"""


def write_lang(used):
    js = LANG_JS.replace("__DICT__", json.dumps(used, ensure_ascii=False, indent=0, sort_keys=True))
    (SITE / "careers-lang.js").write_text(js, encoding="utf-8")
    print("careers-lang.js", len(js), "texts", len(used))


# --------------------------------------------------------------------------------------- review copy
REVIEW = [("careers.html", "home", "Portada"), ("roles.html", "roles", "Roles"), ("locations.html", "where-we-work", "Where we work"),
          ("offer.html", "what-we-offer", "What we offer"), ("hiring.html", "how-we-hire", "How we hire")]


def review():
    """One page with the five pages one after another, for comments in Claude. Written to ../review/index.html."""
    out = HERE.parent / "review"
    (out / "img").mkdir(parents=True, exist_ok=True)
    for f in ("careers.css", "careers-lang.js", "lj-cream.png"):
        shutil.copy(SITE / f, out / f)
    for f in (SITE / "img").glob("*.jpg"):
        if f.name != "og.jpg":
            shutil.copy(f, out / "img" / f.name)
    anchors = {f: a for f, a, _ in REVIEW}
    jump = " · ".join(f'<a href="#{a}">{t}</a>' for _, a, t in REVIEW)

    def local(b):
        for f, a in anchors.items():
            b = b.replace(f'href="{f}"', f'href="#{a}"')
        return b.replace(f'href="{FORM}"', f'href="{BASE}"')

    parts = []
    for n, (fname, anchor, label) in enumerate(REVIEW, 1):
        b = local(BODIES[fname])
        b = b.replace('id="go"', f'id="go-{n}"').replace('aria-labelledby="go"', f'aria-labelledby="go-{n}"')
        b = b.replace("<main>", "<div>").replace("</main>", "</div>")
        parts.append(f'<div class="rv-page" id="{anchor}"><p class="rv-label"><b>{n} / {len(REVIEW)}</b> {label} <span>{fname}</span></p>\n{b}\n</div>')
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>La Junta careers: copia de revisión</title>
<meta name="claude:search" content="Review copy of the La Junta careers website. Its five pages (home, roles, where we work, what we offer, how we hire) are shown one after another on a single page so they can be read and commented on, in English or Spanish. White page with navy bands, illustrations of padel coaches and two maps.">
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
</style>
</head>
<body>
<div class="rv-top" lang="es"><b>Copia de revisión.</b> Las cinco páginas de la web van una detrás de otra para poder comentar sobre cualquier punto. Ir a: {jump}</div>
{chr(10).join(parts)}
{local(foot())}
<script src="careers-lang.js"></script>
</body>
</html>
"""
    (out / "index.html").write_text(doc, encoding="utf-8")
    print("review", len(doc))


if __name__ == "__main__":
    for f in (home, roles, locations, offer, hiring):
        f()
    write_lang(check_spanish())
    write_pages()
    review()
