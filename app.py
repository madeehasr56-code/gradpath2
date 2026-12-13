import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import streamlit as st
from owlready2 import World

FOLDER = Path(__file__).parent
SWIPL = shutil.which("swipl") or r"C:\Program Files\swipl\bin\swipl.exe"


def nice(name):
    return name.replace("_", " ")


def atom(name):
    return "'" + name + "'"


# 1. Read the ontology
onto = World().get_ontology(str(FOLDER / "gradpath.owl")).load()
degrees = {d.name: d for d in onto.Degree.instances()}
universities = onto.University.instances()
scholarships = onto.Scholarship.instances()


def run_prolog(student):
    # 2. Turn ontology + student answers into Prolog facts
    facts = [f"degree({atom(student['degree'])}).", f"cgpa({student['cgpa']}).",
             f"percent({student['percent']}).", f"age({student['age']}).", f"need({student['need']})."]
    facts += [f"interest({atom(i)})." for i in student["interests"]]
    for u in universities:
        n = atom(u.name)
        facts += [f"uni({n}).", f"min_cgpa({n}, {u.minCGPA})."]
        facts += [f"teaches({n}, {atom(f.name)})." for f in u.teaches]
        facts += [f"accepts({n}, {atom(d.name)})." for d in u.acceptsDegree]
    for s in scholarships:
        n = atom(s.name)
        kind = "full" if isinstance(s, onto.FullyFunded) else "partial"
        facts += [f"sch({n}, {kind}).", f"min_cgpa({n}, {s.minCGPA}).",
                  f"min_percent({n}, {s.minPercent}).", f"max_age({n}, {s.maxAge})."]

    # 3. Ask SWI-Prolog to apply the rules
    program = ":- style_check(-discontiguous).\n" + "\n".join(facts) + "\n" + (FOLDER / "rules.pl").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "run.pl"
        file.write_text(program, encoding="utf-8")
        result = subprocess.run([SWIPL, "-q", "-g", "report", "-t", "halt", str(file)],
                                capture_output=True, text=True, timeout=30)
    if result.returncode != 0 or "rror" in result.stderr:
        raise RuntimeError(result.stderr)
    return [line.split("|") for line in result.stdout.splitlines() if "|" in line]


def next_deadline(item):
    today = date.today().isoformat()
    upcoming = sorted(d for d in item.deadline if d >= today)
    if upcoming:
        return upcoming[0]
    return "passed, check website" if item.deadline else "not announced or not found"


def show(items, rows):
    # matches first, then by nearest date
    def order(x):
        return (not any(r[:2] == ["ok", x.name] for r in rows), next_deadline(x))
    for x in sorted(items, key=order):
        problems = [r[2] for r in rows if r[:2] == ["no", x.name]]
        with st.container(border=True):
            st.markdown(f"**{nice(x.name)}** ({x.locatedIn.name})")
            if problems:
                st.warning("Not a match: " + "; ".join(problems))
            else:
                st.success("Passes the rules used here")
            st.write(f"Next deadline: {next_deadline(x)}")
            if isinstance(x, onto.University):
                st.write(f"Tuition: {x.tuition}")
            st.caption(x.note)
            st.link_button("Open website", x.link)


# 4. Student screen
st.title("GradPath")
st.write("Find your Master's pathway")
st.caption("Data researched 13 December 2026. Confirm everything on official websites.")

degree = st.selectbox("Current degree", sorted(degrees), format_func=nice)
cgpa = st.number_input("CGPA (out of 4.0)", 0.0, 4.0, 3.0, 0.1)
percent = st.number_input("Overall percentage", 0, 100, 75)
age = st.number_input("Age", 18, 60, 22)
interests = st.multiselect("Study fields you like", sorted(f.name for f in onto.StudyField.instances()), format_func=nice)
funding = st.radio("Scholarship funding", ["Fully funded only", "Partial is also fine"])
wants = st.multiselect("Lifestyle you prefer", sorted(x.name for x in onto.LifestyleFeature.instances()), format_func=nice)

if st.button("Generate my study pathway"):
    if not interests:
        st.warning("Choose at least one study field.")
        st.stop()
    need = "full" if funding == "Fully funded only" else "any"
    try:
        rows = run_prolog(dict(degree=degree, cgpa=cgpa, percent=percent, age=age, interests=interests, need=need))
    except FileNotFoundError:
        st.error("SWI-Prolog was not found. Install it, then restart VS Code.")
        st.stop()

    tab1, tab2, tab3 = st.tabs(["Universities", "Scholarships", "Countries"])
    with tab1:
        show(universities, rows)
    with tab2:
        show(scholarships, rows)
    with tab3:
        def liked(c):
            return [nice(x.name) for x in c.offersLifestyle if x.name in wants]
        for c in sorted(onto.Country.instances(), key=lambda c: len(liked(c)), reverse=True):
            st.markdown(f"**{c.name}**: {len(liked(c))} of {len(wants)} preferences match")
            st.write(c.livingInfo)
