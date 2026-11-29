# Modelis: vai incidentam tiks pārkāpts SLA?
# Nolasa tirs.csv, sadala treniņa un testa daļā, apmāca lēmumu koku
# un salīdzina tā precizitāti ar bāzes līniju.

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

dati = pd.read_csv("tirs.csv")

pazimes = ["priority", "category", "subcategory", "assignment_group",
           "location", "stunda", "nedelas_diena"]
X = dati[pazimes]
y = dati["sla_parkapts"]

# 80% treniņam, 20% testam; stratify=y, lai abās daļās būtu vienāds pārkāpumu īpatsvars
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=2026, stratify=y
)

# lēmumu koks ar ne vairāk kā 8 līmeņiem, lai tas neiemācītos katru pieteikumu no galvas
modelis = DecisionTreeClassifier(max_depth=8, random_state=2026)
modelis.fit(X_train, y_train)

prognozes = modelis.predict(X_test)
precizitate = accuracy_score(y_test, prognozes)
# precizitāte uz tiem pašiem datiem, uz kuriem mācījās - lai redzētu, vai nav iemācījies no galvas
precizitate_train = accuracy_score(y_train, modelis.predict(X_train))

# bāzes līnija: vienmēr saka biežāko atbildi, kas bija treniņa datos
biezaka_atbilde = int(y_train.mode()[0])
bazes_linija = (y_test == biezaka_atbilde).mean()

nozime = {0: "SLA netiks pārkāpts", 1: "SLA tiks pārkāpts"}
print("Testa datos:", len(y_test), "incidenti")
print(f"Precizitāte:  modelis {precizitate:.1%}  |  bāzes līnija {bazes_linija:.1%}")
print(f"Bāzes līnija vienmēr saka {biezaka_atbilde} ({nozime[biezaka_atbilde]})")

starpiba = (precizitate - bazes_linija) * 100
if precizitate > bazes_linija:
    print(f"Modelis pārspēj bāzes līniju par {starpiba:.1f} procentpunktiem.")
else:
    print("Modelis NEPĀRSPĒJ bāzes līniju - tas nav labāks par biežākās atbildes minēšanu.")
print(f"Precizitāte treniņa datos: {precizitate_train:.1%}")

# kļūdu matrica: kādas kļūdas modelis pieļauj (vajadzīgs rezultati.md)
tn, fp, fn, tp = confusion_matrix(y_test, prognozes).ravel()
print()
print("Pareizi noķerti SLA pārkāpumi:", tp, "no", tp + fn)
print("Nepamatotas trauksmes (teica 'būs pārkāpums', bet nebija):", fp)
print("Nepamanīti pārkāpumi (teica 'viss būs labi', bet SLA tika pārkāpts):", fn)

# kuras pazīmes kokam bija svarīgākās
print()
print("Pazīmju svarīgums:")
svarigums = pd.Series(modelis.feature_importances_, index=pazimes)
print(svarigums.sort_values(ascending=False).round(3).to_string())
