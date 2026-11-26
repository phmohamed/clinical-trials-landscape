# Who is running the trials? Open clinical trials in six disease areas

Before a drug reaches the market it runs through clinical trials, and the trial registry shows what the industry is working on years ahead. This project maps the open trials for six disease areas: type 2 diabetes, obesity, lung cancer, breast cancer, rheumatoid arthritis and psoriasis. It looks at phases, who sponsors them, and how much of it reaches Saudi Arabia and the Gulf.

## Data
- ClinicalTrials.gov API v2: https://clinicaltrials.gov/data-api/api
- Pulled on 26 Nov 2026. Interventional studies only, status recruiting, not yet recruiting, enrolling by invitation, or active not recruiting.
- 11,292 rows, 10,643 unique trials. A trial that lists two conditions (for example obesity and type 2 diabetes) appears once in each area, so area counts overlap.
- Searches use the condition text, so the area is whatever the registry matches to that term.

## Method
`src/fetch.py` downloads the data. `src/analyze.py` loads it into SQLite, answers the questions with SQL (`data/sql_*.csv`) and draws the charts. I merged a few sponsor spellings (for example "Novo Nordisk A/S" and "Novo Nordisk") with a small list in the script.

## Findings
- Biggest areas by open trials: breast cancer 3,619, lung cancer 3,374, obesity 2,297, type 2 diabetes 1,361, rheumatoid arthritis 367, psoriasis 274.
- Industry runs a minority of trials in most areas: 19% in breast cancer, 21% in obesity, 23% in type 2 diabetes, 36% in lung cancer, 41% in rheumatoid arthritis, 53% in psoriasis. Universities and hospitals run the rest.
- Obesity is a two-company field. Novo Nordisk (62 open trials) and Eli Lilly (58) are far ahead of the next sponsors, Pfizer (20) and Amgen (18). In type 2 diabetes it is Lilly (31) and Novo (25).
- AstraZeneca is the biggest sponsor in both lung (76) and breast cancer (46) and has the most phase 2-3 trials across these areas (104).
- Chinese companies are prominent in cancer. Sichuan Baili is a top-five sponsor in both lung and breast cancer, and Jiangsu Hengrui and Sichuan Kelun are on the phase 2-3 list.
- The start-year count is rising: for example breast cancer went from 164 trials starting in 2020 to 713 in 2025. Part of this is survivorship, since older trials have finished and dropped out of an "open trials" file.
- Saudi Arabia: only 39 of the open trials have a site in Saudi Arabia (13 in breast cancer, 11 in type 2 diabetes, 8 in lung cancer, 7 in obesity, none in RA or psoriasis). Most are phase 3 (23), and AstraZeneca sponsors the most (8), then Novo Nordisk and Princess Nourah Bint Abdulrahman University (3 each). Egypt has more sites than Saudi Arabia in obesity (52 trials) and breast cancer (41).

![Phases](figures/trials_by_phase.png)
![Industry share](figures/industry_share.png)
![Sponsors](figures/top_sponsors_by_area.png)
![Saudi](figures/saudi_sites.png)

## Limits
- A snapshot of open trials, not a history. Trials that finished or were withdrawn are not in the data, so year-by-year trends are biased.
- Lead sponsor only. Collaborators and CROs are not counted.
- Registry data is entered by the sponsors and can be out of date or incomplete. Site lists in particular.
- "No phase" covers devices, behavioural, diet and surgery trials, which is a big share in obesity and diabetes.
- Some sponsors in the lists are not drug companies. For example Zimmer Biomet in rheumatoid arthritis is running device trials.
- The Saudi counts are small, so one trial more or less changes the picture.

## Reproduce
```
pip install pandas numpy matplotlib
python src/fetch.py      # about 15 seconds
python src/analyze.py
```

## Next steps
Add the intervention names to see which drug classes are in phase 3, pull completed trials to see time from start to finish, and map the sites by city.

## Running it

The raw trials table (`trials.csv`, 1.3 MB) and the SQLite database are not stored in this repo. Run `src/fetch.py` to pull them from the ClinicalTrials.gov API, then `src/analyze.py`. The result tables in `data/` are included.
