"""Build the two demo pages and their CodePen prefill pages from data/."""
import html as _html
import json
import os

here = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(here, "../data/owid.json")))
JOBS = json.load(open(os.path.join(here, "../data/jobs.json")))

OWID = "Our World in Data"
SERIES = [
    {"short": "Life expectancy", "q": "How long does the average human live?", "what": "World life expectancy at birth, in years",
     "unit": " yrs", "fmt": "dec", "min": 40, "max": 100, "tol": 15, "data": D["life"], "un": D["life_un"],
     "twist": "It rose in all but three of those years: 1994, 2020 and 2021.", "future": "",
     "src": OWID + " · UN World Population Prospects 2024"},
    {"short": "Extreme poverty", "q": "How much of the world lives in extreme poverty?", "what": "Share of people living on less than $3 a day (2021 prices)",
     "unit": "%", "gapUnit": " points", "fmt": "dec", "min": 0, "max": 60, "tol": 33, "data": D["poverty"],
     "twist": "It fell by three quarters while the world added about 2.8 billion people.",
     "future": "The last stretch is the hardest one.", "src": OWID + " · World Bank Poverty and Inequality Platform"},
    {"short": "US work year", "q": "How many hours a year does an American worker put in?", "what": "Average annual hours per worker, United States",
     "unit": " h", "fmt": "int", "min": 1000, "max": 2400, "tol": 400, "data": D["hours_us"],
     "twist": "Nearly fifty years of computers and it barely moved. Germany cut about 480 hours over the same years.",
     "future": "This is the line AI is supposed to bend. Nearly fifty years of software didn't.", "src": OWID + " · Penn World Table"},
    {"short": "Life satisfaction", "q": "How happy do people say they are, out of 10?", "what": "World average self-rated life, 0 (worst) to 10 (best)",
     "unit": "", "fmt": "dec2", "min": 0, "max": 10, "tol": 1.5, "data": D["happy"],
     "twist": "Longer lives, less poverty, and the self-rating hardly budges.",
     "future": "Of the four, this is the one I'd most like to see go up.", "src": OWID + " · World Happiness Report 2026"},
]


def build(name, data_js, title, desc):
    page = open(os.path.join(here, name + ".html")).read().replace("/*DATA*/", data_js)
    out = os.path.join(here, "dist")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, name + ".html"), "w").write(page)
    body = page.split("<body>", 1)[1].rsplit("</body>", 1)[0].strip()
    style = page.split("<style>", 1)[1].split("</style>", 1)[0]
    pen = {"title": title, "description": desc, "html": "<style>" + style + "</style>\n" + body,
           "css": "", "js": "", "editors": "100", "layout": "top"}
    open(os.path.join(out, name + "-codepen.html"), "w").write(
        '<!doctype html><meta charset="utf-8"><title>Create pen: ' + title + '</title>'
        '<body style="font:16px system-ui;background:#0A0C12;color:#F1EDE4;padding:40px">'
        '<h2>' + title + '</h2><p>Sign in to CodePen in this browser first. The button opens a new pen with the demo filled in; '
        'then click <b>Save</b> on CodePen and copy the pen URL.</p>'
        '<form action="https://codepen.io/pen/define" method="POST" target="_blank">'
        '<input type="hidden" name="data" value="' + _html.escape(json.dumps(pen), quote=True) + '">'
        '<button style="padding:12px 22px;font:700 16px system-ui;background:#FFB020;border:0;border-radius:10px;cursor:pointer">'
        'Create pen on CodePen</button></form>')


build("jobs", "const JOBS = " + json.dumps(JOBS) + ";", "Drag the AI line (career-coaster)",
      "Drag how much of a job AI handles and watch a toy demand model react. Start points: Microsoft AI applicability scores. Diamonds: BLS projections 2025-35.")
build("draw", "const SERIES = " + json.dumps(SERIES) + ";", "Draw the past, then draw 2075 (career-coaster)",
      "Draw your guess for four world trends, see the real data, then draw 2075. Data: Our World in Data.")
print("built", len(JOBS), "jobs,", len(SERIES), "series")
