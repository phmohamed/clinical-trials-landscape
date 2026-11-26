"""Download interventional trials that are still open (recruiting, not yet recruiting, enrolling by invitation,
active not recruiting) for six disease areas from the ClinicalTrials.gov v2 API. Saves data/trials.csv."""
import json, time, urllib.parse, urllib.request, csv, os
API = "https://clinicaltrials.gov/api/v2/studies"
AREAS = {"Type 2 diabetes": "type 2 diabetes", "Obesity": "obesity", "Lung cancer": "lung cancer",
         "Breast cancer": "breast cancer", "Rheumatoid arthritis": "rheumatoid arthritis", "Psoriasis": "psoriasis"}
STATUS = "RECRUITING|NOT_YET_RECRUITING|ENROLLING_BY_INVITATION|ACTIVE_NOT_RECRUITING"
FIELDS = "NCTId,Phase,LeadSponsorName,LeadSponsorClass,StartDate,LocationCountry,EnrollmentCount,OverallStatus"
rows = []
for area, cond in AREAS.items():
    token, n = None, 0
    while True:
        p = {"query.cond": cond, "filter.overallStatus": STATUS, "query.term": "AREA[StudyType]INTERVENTIONAL",
             "pageSize": 1000, "fields": FIELDS, "countTotal": "true"}
        if token: p["pageToken"] = token
        for attempt in range(4):
            try:
                d = json.load(urllib.request.urlopen(API + "?" + urllib.parse.urlencode(p), timeout=60)); break
            except Exception: time.sleep(3)
        total = d.get("totalCount")
        for s in d["studies"]:
            ps = s["protocolSection"]
            countries = sorted({l.get("country") for l in ps.get("contactsLocationsModule", {}).get("locations", []) if l.get("country")})
            rows.append({"area": area, "nct_id": ps["identificationModule"]["nctId"],
                         "phase": "|".join(ps.get("designModule", {}).get("phases", [])) or "NA",
                         "sponsor": ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", ""),
                         "sponsor_class": ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class", ""),
                         "start_date": ps.get("statusModule", {}).get("startDateStruct", {}).get("date", ""),
                         "status": ps.get("statusModule", {}).get("overallStatus", "") if "overallStatus" in ps.get("statusModule", {}) else "",
                         "enrollment": ps.get("designModule", {}).get("enrollmentInfo", {}).get("count", ""),
                         "countries": ";".join(countries)})
        n += len(d["studies"]); token = d.get("nextPageToken")
        if not token: break
    print(area, n, "of", total, flush=True)
os.makedirs("data", exist_ok=True)
with open("data/trials.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("saved", len(rows), "rows")
