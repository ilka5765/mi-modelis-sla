# Datu tīrīšana: ServiceNow incidentu žurnāls -> tirs.csv
# Oriģinālo failu dati/incident_event_log.csv skripts tikai nolasa, to nemaina.

import pandas as pd

ORIGINALS = "dati/incident_event_log.csv"
TIRS = "tirs.csv"

# Šajā failā tukšās vērtības ir ierakstītas kā "?", tāpēc pasaku pandas,
# ka "?" nozīmē trūkstošu vērtību (citādi tas būtu parasts teksts).
dati = pd.read_csv(ORIGINALS, na_values="?", low_memory=False)
print("Rindu skaits sākumā:", len(dati))

# Kolonnas caused_by, vendor, cmdb_ci, rfc un problem_id ir aizpildītas
# mazāk nekā 2% rindu, tāpēc tās izmetu - no tām modelim nav ko mācīties.
dati = dati.drop(columns=["caused_by", "vendor", "cmdb_ci", "rfc", "problem_id"])

# Datumi failā ir teksts formātā diena/mēnesis/gads (piem. "29/2/2016 01:16"),
# tāpēc pārvēršu tos par īstiem datumiem, lai varētu kārtot pēc laika.
dati["opened_at"] = pd.to_datetime(dati["opened_at"], format="%d/%m/%Y %H:%M")
dati["sys_updated_at"] = pd.to_datetime(dati["sys_updated_at"], format="%d/%m/%Y %H:%M")

# Tas ir notikumu žurnāls, kur katra pieteikuma izmaiņa ir atsevišķa rinda,
# tāpēc katra incidenta ierakstus sakārtoju pēc laika.
dati = dati.sort_values(["number", "sys_updated_at", "sys_mod_count"])

# Modelim jāprognozē brīdī, kad pieteikums tikko atvērts, tāpēc no katra
# incidenta paturu tikai pirmo (agrāko) ierakstu.
sakums = dati.drop_duplicates(subset="number", keep="first")

# made_sla pirmajā ierakstā ir True gandrīz visiem incidentiem un kļūst False
# tikai tad, kad SLA jau ir pārkāpts, tāpēc galīgo rezultātu ņemu no pēdējā ieraksta.
beigas = dati.drop_duplicates(subset="number", keep="last")[["number", "made_sla"]]

# Savienoju sākuma datus ar galīgo rezultātu, lai katram incidentam būtu tieši viena rinda.
tirs = sakums.drop(columns="made_sla").merge(beigas, on="number")
print("Rindu skaits pēc apvienošanas (1 rinda = 1 incidents):", len(tirs))

# Ap 900 incidentiem atvēršanas brīdī vēl nav piešķirta atbalsta grupa un dažiem
# trūkst kategorijas vai lokācijas, tāpēc tos izmetu, jo modelim tās ir galvenās kolonnas.
tirs = tirs.dropna(subset=["category", "subcategory", "assignment_group", "location"])

# Prioritāte ir teksts ar ciparu sākumā (piem. "3 - Moderate"),
# tāpēc paturu tikai pirmo simbolu un pārvēršu to par skaitli.
tirs["priority"] = tirs["priority"].str[0].astype(int)

# Kategorijas, grupas un lokācijas ir anonimizētas kā teksts ar numuru
# (piem. "Group 56"), tāpēc no teksta izvelku tikai numuru.
for kolonna in ["category", "subcategory", "assignment_group", "location"]:
    tirs[kolonna] = tirs[kolonna].str.extract(r"(\d+)", expand=False).astype(int)

# Pats datums modelim neko nedod, bet stunda un nedēļas diena var ietekmēt,
# cik ātri pieteikumu paņem darbā, tāpēc izvelku tās atsevišķās kolonnās.
tirs["stunda"] = tirs["opened_at"].dt.hour
tirs["nedelas_diena"] = tirs["opened_at"].dt.day_of_week  # 0 = pirmdiena

# Mērķi apgriežu otrādi (1 = SLA pārkāpts), lai "1" nozīmētu problēmu,
# par kuru modelim būtu jābrīdina.
tirs["sla_parkapts"] = (tirs["made_sla"] == False).astype(int)

# impact un urgency neņemu, jo priority sistēma aprēķina tieši no tiem, un personu
# ID (caller_id, opened_by u.c.) neņemu, jo modelim nav jāmācās konkrēti cilvēki.
kolonnas = ["number", "priority", "category", "subcategory", "assignment_group",
            "location", "stunda", "nedelas_diena", "sla_parkapts"]
tirs = tirs[kolonnas]

tirs.to_csv(TIRS, index=False)
print("Rindu skaits beigās:", len(tirs))
print("Saglabāts fails:", TIRS)
