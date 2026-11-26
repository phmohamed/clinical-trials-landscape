"""Open clinical trials in six disease areas (ClinicalTrials.gov). SQL for counts, matplotlib for charts."""
import sqlite3, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = pd.read_csv("data/trials.csv").fillna("")
d["start_year"] = pd.to_numeric(d.start_date.str[:4], errors="coerce")
d["phase_group"] = d.phase.map(lambda p: "Phase 1" if p in ("PHASE1", "EARLY_PHASE1") else "Phase 1/2" if p == "PHASE1|PHASE2" else "Phase 2" if p == "PHASE2"
                               else "Phase 2/3" if p == "PHASE2|PHASE3" else "Phase 3" if p == "PHASE3" else "Phase 4" if p == "PHASE4" else "No phase (device, behavioural, etc.)")
# tidy the sponsor names that appear under several spellings
def clean(s):
    t = s.lower()
    for k, v in [("novo nordisk", "Novo Nordisk"), ("eli lilly", "Eli Lilly"), ("astrazeneca", "AstraZeneca"), ("hoffmann", "Roche / Genentech"), ("genentech", "Roche / Genentech"),
                 ("pfizer", "Pfizer"), ("merck sharp", "Merck (MSD)"), ("amgen", "Amgen"), ("novartis", "Novartis"), ("sanofi", "Sanofi"), ("bristol", "Bristol-Myers Squibb"),
                 ("boehringer", "Boehringer Ingelheim"), ("daiichi", "Daiichi Sankyo"), ("gilead", "Gilead"), ("johnson", "Janssen (J&J)"), ("janssen", "Janssen (J&J)"),
                 ("jiangsu hengrui", "Jiangsu Hengrui"), ("abbvie", "AbbVie"), ("glaxosmithkline", "GSK"), ("takeda", "Takeda"), ("bayer", "Bayer"), ("regeneron", "Regeneron")]:
        if k in t: return v
    return s
d["sponsor_clean"] = d.sponsor.map(clean)
d["gulf"] = d.countries.map(lambda c: any(x in c.split(";") for x in ["Saudi Arabia", "United Arab Emirates", "Qatar", "Kuwait", "Bahrain", "Oman"]))
d["saudi"] = d.countries.map(lambda c: "Saudi Arabia" in c.split(";"))
d["egypt"] = d.countries.map(lambda c: "Egypt" in c.split(";"))
con = sqlite3.connect("data/trials.db"); d.to_sql("trials", con, if_exists="replace", index=False)

def q(name, sql):
    r = pd.read_sql(sql, con); r.to_csv(f"data/sql_{name}.csv", index=False); print("\n", name); print(r.head(14).to_string(index=False)); return r
q("trials_per_area", "SELECT area, COUNT(*) open_trials, SUM(sponsor_class='INDUSTRY') industry_sponsored, ROUND(100.0*AVG(sponsor_class='INDUSTRY'),1) industry_pct FROM trials GROUP BY area ORDER BY open_trials DESC")
ph = q("phase_by_area", "SELECT area, phase_group, COUNT(*) n FROM trials GROUP BY area, phase_group")
sp = q("top_industry_sponsors_by_area", """
SELECT area, sponsor_clean sponsor, n FROM (
  SELECT area, sponsor_clean, COUNT(*) n, ROW_NUMBER() OVER (PARTITION BY area ORDER BY COUNT(*) DESC) rk
  FROM trials WHERE sponsor_class='INDUSTRY' GROUP BY area, sponsor_clean) WHERE rk <= 5 ORDER BY area, n DESC""")
q("late_stage_industry_sponsors", """
SELECT sponsor_clean sponsor, COUNT(*) phase2_3_trials, COUNT(DISTINCT area) areas FROM trials
WHERE sponsor_class='INDUSTRY' AND phase_group IN ('Phase 2','Phase 2/3','Phase 3') GROUP BY sponsor_clean ORDER BY phase2_3_trials DESC LIMIT 15""")
reg = q("gulf_and_egypt_by_area", """
SELECT area, COUNT(*) open_trials, SUM(saudi) with_saudi_site, SUM(gulf) with_gulf_site, SUM(egypt) with_egypt_site,
       ROUND(100.0*SUM(saudi)/COUNT(*),1) saudi_pct FROM trials GROUP BY area ORDER BY with_saudi_site DESC""")
q("saudi_sponsors", "SELECT sponsor_clean sponsor, sponsor_class, COUNT(*) trials_with_saudi_site FROM trials WHERE saudi=1 GROUP BY sponsor_clean, sponsor_class ORDER BY trials_with_saudi_site DESC LIMIT 12")
q("saudi_by_phase", "SELECT phase_group, COUNT(*) n FROM trials WHERE saudi=1 GROUP BY phase_group ORDER BY n DESC")
yr = q("starts_by_year", "SELECT area, CAST(start_year AS INT) yr, COUNT(*) n FROM trials WHERE start_year BETWEEN 2020 AND 2026 GROUP BY area, yr ORDER BY area, yr")
q("trials_in_multiple_areas", "SELECT COUNT(*) trial_rows, COUNT(DISTINCT nct_id) unique_trials FROM trials")

# charts
order = ["Phase 1", "Phase 1/2", "Phase 2", "Phase 2/3", "Phase 3", "Phase 4", "No phase (device, behavioural, etc.)"]
pv = ph.pivot(index="area", columns="phase_group", values="n").fillna(0)[order]
pv = pv.loc[pv.sum(axis=1).sort_values().index]
fig, ax = plt.subplots(figsize=(10, 5.5)); left = np.zeros(len(pv))
for c, col in zip(order, plt.cm.viridis(np.linspace(0, 0.95, len(order)))):
    ax.barh(pv.index, pv[c], left=left, label=c, color=col); left += pv[c].values
ax.legend(fontsize=8, loc="lower right"); ax.set_xlabel("open interventional trials"); ax.set_title("Open trials by disease area and phase")
plt.tight_layout(); plt.savefig("figures/trials_by_phase.png", dpi=150); plt.close()

tp = pd.read_csv("data/sql_trials_per_area.csv").sort_values("industry_pct")
fig, ax = plt.subplots(figsize=(8, 4.5)); ax.barh(tp.area, tp.industry_pct, color="#2a7f9e")
for i, v in enumerate(tp.industry_pct): ax.text(v + 0.5, i, f"{v:.0f}%", va="center")
ax.set_xlabel("% of open trials with a company as lead sponsor"); ax.set_title("Who runs the trials: industry share by area")
plt.tight_layout(); plt.savefig("figures/industry_share.png", dpi=150); plt.close()

fig, axs = plt.subplots(2, 3, figsize=(13, 7))
for ax, (area, g) in zip(axs.ravel(), sp.groupby("area")):
    g = g.iloc[::-1]; ax.barh(g.sponsor, g.n, color="#6a4c93"); ax.set_title(area, fontsize=10); ax.tick_params(labelsize=8)
fig.suptitle("Top 5 company sponsors of open trials, by area"); plt.tight_layout(); plt.savefig("figures/top_sponsors_by_area.png", dpi=150); plt.close()

r = reg.sort_values("with_saudi_site")
fig, ax = plt.subplots(figsize=(8, 4.5)); ax.barh(r.area, r.with_saudi_site, color="#2e8b57")
for i, v in enumerate(r.with_saudi_site): ax.text(v + 0.3, i, str(int(v)), va="center")
ax.set_xlabel("open trials with at least one site in Saudi Arabia"); ax.set_title("Saudi Arabia in open trials, by disease area")
plt.tight_layout(); plt.savefig("figures/saudi_sites.png", dpi=150); plt.close()
