"""All project data lives here. Run this file after changing data; it rewrites gradpath.owl."""
from pathlib import Path
from owlready2 import *

AI, DS, SE, CY, RO = ["Artificial_Intelligence", "Data_Science", "Software_Engineering", "Cyber_Security", "Robotics"]
BSAI, BSCS, BSDS, BSSE = ["BS_Artificial_Intelligence", "BS_Computer_Science", "BS_Data_Science", "BS_Software_Engineering"]
DEGREES = {BSAI: [AI, DS, RO], BSCS: [AI, DS, SE, CY, RO], BSDS: [DS, AI], BSSE: [SE, DS, CY]}
ALL = list(DEGREES)

COUNTRIES = {  # lifestyle tags are the project's own opinion, edit them
 "Germany": (["Safety", "Public_Transport", "Peaceful_Nature"], "Visa funds: EUR 992/month (EUR 11,904/year)."),
 "Italy": (["Public_Transport", "Warm_Climate"], "Visa funds: EUR 10,179.85/year (2026/27 and 2027/28)."),
 "Turkey": (["Low_Living_Cost", "Public_Transport", "Warm_Climate"], "Visa funds: about USD 500/month (unofficial source)."),
 "Malaysia": (["Low_Living_Cost", "Warm_Climate", "Peaceful_Nature"], "Student Pass through the university. No living-funds figure found."),
}

# name: country, fields, degrees, min CGPA (0 = none found), deadlines, tuition, note, link
UNIVERSITIES = {
 "TUM MSc Informatics": ("Germany", [AI, DS, SE], [BSCS], 0, ["2027-05-31"], "Non-EU fee: EUR 4,600 or 6,800 per semester from winter 2027/28; check which applies", "Degree must be equivalent to TUM's BSc Informatics. Aptitude assessment.", "https://www.tum.de/en/studies/degree-programs/detail/informatics-master-of-science-msc"),
 "Passau MSc AI Engineering": ("Germany", [AI, DS], [BSAI, BSCS, BSDS], 0, ["2027-05-31"], "No tuition; semester fee applies", "Deadline from a third-party site.", "https://www.uni-passau.de/en/msc-ai-eng"),
 "Bologna MSc Artificial Intelligence": ("Italy", [AI, RO, DS], [BSAI, BSCS, BSDS], 0, ["2027-01-12", "2027-03-09", "2027-04-08"], "Depends on family income", "Three rounds; dates from a third-party site. Check the official call.", "https://corsi.unibo.it/2cycle/artificial-intelligence"),
 "Pisa MSc Computer Science": ("Italy", [AI, DS, SE, CY], [BSCS, BSSE], 0, ["2027-02-01"], "Not found", "Deadline for non-EU applicants, from a third-party site.", "https://www.unipi.it"),
 "METU MSc Computer Engineering": ("Turkey", [AI, DS, SE, CY, RO], [BSCS, BSSE, BSAI], 0, [], "About USD 375 per semester (third-party; another listing says 750)", "2027 dates not found.", "https://iso.metu.edu.tr"),
 "ITU MSc Computer Engineering": ("Turkey", [AI, DS, SE, CY], [BSCS, BSSE, BSAI], 0, [], "TRY 33,300 per year (third-party)", "2027 dates not found. Last fall round: 24 Apr to 26 Jun 2026.", "https://www.itu.edu.tr"),
 "UM Master of AI": ("Malaysia", [AI, DS, RO], [BSAI, BSCS, BSDS, BSSE], 3.0, ["2027-01-30"], "RM 48,100 whole programme", "Deadline is for the March 2027 coursework intake.", "https://study.um.edu.my/master-of-artificial-intelligence-coursework"),
 "UTM AI Master": ("Malaysia", [AI, DS], [BSAI, BSCS, BSDS], 0, [], "RM 26,204 to 37,204 (third-party)", "2027 dates not found. Last round: 1 Apr to 31 Jul 2026.", "https://admission.utm.my"),
}

# name: country, full?, min CGPA, min percent, max age (0 = no rule), deadlines, note, link
SCHOLARSHIPS = {
 "Turkiye Burslari": ("Turkey", True, 0, 75, 29, ["2027-02-20"], "Expected window 10 Jan to 20 Feb 2027; call not announced when checked. Under 30.", "https://www.turkiyeburslari.gov.tr"),
 "Malaysia International Scholarship": ("Malaysia", True, 3.0, 0, 40, [], "2027 dates not announced; last round closed 3 Apr 2026. Sources differ on CGPA (3.0 or 3.5) and age. Check Pakistan is on the country list.", "https://biasiswa.mohe.gov.my"),
 "Italy DSU Regional (ER.GO Bologna)": ("Italy", False, 0, 0, 0, [], "Based on family income and documents. 2027 date not checked.", "https://www.er-go.it"),
 "Deutschlandstipendium": ("Germany", False, 0, 0, 0, [], "EUR 300/month, merit based, each university sets its own date (not re-checked).", "https://www.deutschlandstipendium.de"),
}

onto = get_ontology("http://example.org/gradpath.owl")
with onto:
    class Degree(Thing): pass
    class StudyField(Thing): pass
    class Country(Thing): pass
    class LifestyleFeature(Thing): pass
    class Opportunity(Thing): pass
    class University(Opportunity): pass
    class Scholarship(Opportunity): pass
    class FullyFunded(Scholarship): pass
    class PartiallyFunded(Scholarship): pass
    class leadsTo(Degree >> StudyField): pass
    class teaches(University >> StudyField): pass
    class acceptsDegree(University >> Degree): pass
    class locatedIn(Opportunity >> Country, FunctionalProperty): pass
    class offersLifestyle(Country >> LifestyleFeature): pass
    class livingInfo(Country >> str, FunctionalProperty): pass
    class minCGPA(Opportunity >> float, FunctionalProperty): pass
    class minPercent(Scholarship >> int, FunctionalProperty): pass
    class maxAge(Scholarship >> int, FunctionalProperty): pass
    class deadline(Opportunity >> str): pass
    class tuition(University >> str, FunctionalProperty): pass
    class note(Opportunity >> str, FunctionalProperty): pass
    class link(Opportunity >> str, FunctionalProperty): pass

    fields = {n: StudyField(n) for n in [AI, DS, SE, CY, RO]}
    degrees = {n: Degree(n, leadsTo=[fields[f] for f in fs]) for n, fs in DEGREES.items()}
    places = {n: Country(n, offersLifestyle=[LifestyleFeature(x) for x in life], livingInfo=info)
              for n, (life, info) in COUNTRIES.items()}
    for name, (c, fs, ds, cg, dates, fee, text, url) in UNIVERSITIES.items():
        University(name.replace(" ", "_"), locatedIn=places[c], teaches=[fields[f] for f in fs],
                   acceptsDegree=[degrees[d] for d in ds], minCGPA=float(cg), deadline=dates,
                   tuition=fee, note=text, link=url)
    for name, (c, full, cg, pct, age, dates, text, url) in SCHOLARSHIPS.items():
        kind = FullyFunded if full else PartiallyFunded
        kind(name.replace(" ", "_"), locatedIn=places[c], minCGPA=float(cg), minPercent=pct,
             maxAge=age, deadline=dates, note=text, link=url)

onto.save(file=str(Path(__file__).parent / "gradpath.owl"), format="rdfxml")
print("gradpath.owl created")
