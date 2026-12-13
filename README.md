# GradPath
Ontology and rule-based guidance system for Master's study abroad.

- `build_ontology.py`: data and OWL classes, writes `gradpath.owl`
- `gradpath.owl`: ontology (open in Protege)
- `rules.pl`: Prolog eligibility rules
- `app.py`: Streamlit interface

Run: `python -m pip install -r requirements.txt`, then `python -m streamlit run app.py` (needs SWI-Prolog).

Limits: data is a snapshot of 13 December 2026, partly from third-party sites; no visa or admission guarantee.
