# SLA pārkāpuma prognoze IT incidentiem

Patstāvīgais darbs "Modelis no sistēmas datiem", Mākslīgā intelekta tehnoloģijas, RVT.

Projekts ņem ServiceNow incidentu žurnālu (UCI datu kopa), sakārto to tā, lai katram incidentam būtu viena rinda, un apmāca lēmumu koku. Modelis pieteikuma atvēršanas brīdī mēģina pateikt, vai tam tiks pārkāpts SLA, un tā precizitāte tiek salīdzināta ar bāzes līniju (vienmēr teikt biežāko atbildi). Rezultātu skaidrojums ir failā rezultati.md.

## Faili

- `dati/incident_event_log.csv` - oriģinālā datu kopa, tāda, kā lejupielādēta
- `dati/AVOTS.txt` - saite, lejupielādes datums, licence
- `tirisana.py` - datu tīrīšana, izveido tirs.csv
- `tirs.csv` - sakārtotie dati (1 rinda = 1 incidents)
- `modelis.py` - modelis, precizitāte un bāzes līnija
- `rezultati.md` - rezultātu skaidrojums un pašvērtējums

## Kā palaist

Vajag Python 3.10 vai jaunāku un divas bibliotēkas: pandas un scikit-learn.

```
pip install pandas scikit-learn
```

Komandas jāpalaiž projekta galvenajā mapē (tur, kur ir tirisana.py), jo faili skriptos norādīti ar relatīvu ceļu:

```
python tirisana.py
python modelis.py
```

tirisana.py nolasa dati/incident_event_log.csv un izveido tirs.csv (aizņem dažas sekundes). modelis.py nolasa tirs.csv un izvada modeļa precizitāti blakus bāzes līnijai, kļūdu skaitu un pazīmju svarīgumu.
