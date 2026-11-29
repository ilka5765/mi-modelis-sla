import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix

dati = pd.read_csv("tirs.csv")

pazimes = ["priority", "category", "subcategory", "assignment_group",
           "location", "stunda", "nedelas_diena"]
X = dati[pazimes]
y = dati["sla_parkapts"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=2026, stratify=y
)

modelis = DecisionTreeClassifier(max_depth=8, random_state=2026)
modelis.fit(X_train, y_train)

prognozes = modelis.predict(X_test)
precizitate = accuracy_score(y_test, prognozes)
precizitate_train = accuracy_score(y_train, modelis.predict(X_train))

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

tn, fp, fn, tp = confusion_matrix(y_test, prognozes).ravel()
print()
print("Pareizi noķerti SLA pārkāpumi:", tp, "no", tp + fn)
print("Nepamatotas trauksmes (teica 'būs pārkāpums', bet nebija):", fp)
print("Nepamanīti pārkāpumi (teica 'viss būs labi', bet SLA tika pārkāpts):", fn)

print()
print("Pazīmju svarīgums:")
svarigums = pd.Series(modelis.feature_importances_, index=pazimes)
print(svarigums.sort_values(ascending=False).round(3).to_string())
