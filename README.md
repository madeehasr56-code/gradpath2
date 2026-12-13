streamlit link: 
https://gradpath2-a8zvmfae8gvevncnkqlyiu.streamlit.app/
# GradPath

An ontology and rule-based guidance system for Master's study abroad.

**Built with:** Python, Streamlit, OWL (owlready2) and SWI-Prolog.

## Information flow

```mermaid
flowchart TD
    B["build_ontology.py"] -->|creates| O["gradpath.owl"]
    U["Student form"] --> A["app.py"]
    O -->|knowledge| A
    R["rules.pl"] -->|rules| P["SWI-Prolog"]
    A -->|facts| P
    P -->|matches and reasons| A
    A --> S["Results screen"]
```

## Files

| File | What it does |
|---|---|
| `app.py` | Shows the form, reads the ontology, calls Prolog, shows results |
| `build_ontology.py` | Holds the data and class design, creates `gradpath.owl` |
| `gradpath.owl` | The ontology (can be opened in Protégé) |
| `rules.pl` | Prolog eligibility rules |
| `requirements.txt` | Python libraries |
| `.gitignore` | Keeps `.venv` and cache files off GitHub |
| `README.md` | This overview |

## Ontology summary

| Item | Count |
|---|---|
| Classes | 9 |
| Object properties (relationships) | 5 |
| Data properties (values) | 8 |
| Individuals | 30 |

### Classes

| Class | Subclass of | Individuals |
|---|---|---|
| `Degree` | Thing | 4 |
| `StudyField` | Thing | 5 |
| `Country` | Thing | 4 |
| `LifestyleFeature` | Thing | 5 |
| `Opportunity` | Thing | 12 (through its subclasses) |
| `University` | Opportunity | 8 |
| `Scholarship` | Opportunity | 4 (through its subclasses) |
| `FullyFunded` | Scholarship | 2 |
| `PartiallyFunded` | Scholarship | 2 |

The `University` individuals are specific Master's programmes.

### Relationships

| Property | From | To |
|---|---|---|
| `leadsTo` | Degree | StudyField |
| `teaches` | University | StudyField |
| `acceptsDegree` | University | Degree |
| `locatedIn` | Opportunity | Country |
| `offersLifestyle` | Country | LifestyleFeature |

### Data properties

`livingInfo`, `minCGPA`, `minPercent`, `maxAge`, `deadline`, `tuition`, `note`, `link`

### Individuals

- **Degrees (4):** BS Artificial Intelligence, BS Computer Science, BS Data Science, BS Software Engineering
- **Study fields (5):** Artificial Intelligence, Data Science, Software Engineering, Cyber Security, Robotics
- **Countries (4):** Germany, Italy, Turkey, Malaysia
- **Lifestyle features (5):** Safety, Public Transport, Peaceful Nature, Warm Climate, Low Living Cost
- **Programmes (8):**
  - Germany: TUM, Passau
  - Italy: Bologna, Pisa
  - Turkey: METU, ITU
  - Malaysia: UM, UTM
- **Scholarships (4):**
  - Fully funded: Türkiye Bursları, Malaysia International Scholarship
  - Partially funded: Italy DSU Regional, Deutschlandstipendium

## How Prolog is used

Yes, eligibility is decided by SWI-Prolog. `app.py` turns the ontology data and student answers into facts, adds `rules.pl`, and runs SWI-Prolog.

| Rule | Count | Checks |
|---|---|---|
| `uni_problem` | 3 | Degree, study field, CGPA |
| `sch_problem` | 4 | CGPA, percentage, age, funding |
| `report` | 1 | Prints matches and reasons |

Example:

```prolog
sch_problem(S, 'You are over the age limit') :-
    max_age(S, M), M > 0, age(A), A > M.
```

Lifestyle matching and deadline sorting are done in Python. No OWL reasoner is run, and `leadsTo` is stored in the ontology but not used by the app.

## How to run

1. Install Python 3.12 and SWI-Prolog.
2. Run these in the project folder (Windows):

```bat
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

## Limitations

- Data was researched on 13 December 2026 and is partly from third-party sites.
- A minimum CGPA of 0 means none was found.
- English test scores are not checked.
- A match does not guarantee admission, funding or a visa.
