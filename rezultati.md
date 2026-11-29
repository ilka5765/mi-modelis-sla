# Rezultāti

Jautājums, ko mēģināju atrisināt: vai jau pieteikuma atvēršanas brīdī var pateikt, ka IT incidentam tiks pārkāpts SLA?

## 1. Kas ir šie dati un no kurienes tie nāk?

Tas ir kāda IT uzņēmuma incidentu pārvaldības procesa notikumu žurnāls, kas iegūts no ServiceNow platformas audita sistēmas. Datu kopa ņemta no UCI Machine Learning Repository (autori C. Amaral, M. Fantinato, S. Peres, licence CC BY 4.0, saite failā dati/AVOTS.txt). Dati ir anonimizēti - lietotāji, grupas, kategorijas un lokācijas ir aizstātas ar numuriem, piemēram, "Caller 2403" vai "Group 56".

Failā ir 141 712 rindas un 36 kolonnas, bet pieteikumu ir daudz mazāk: viena rinda ir viena izmaiņa pieteikumā (statusa maiņa, pārpiešķiršana citai grupai u. tml.). Pašu incidentu ir 24 918, un tie atvērti no 2016. gada februāra līdz 2017. gada februārim.

Šo datu kopu izvēlējos, jo man ir pieredze IT atbalstā, un pieteikumi, prioritātes un SLA man ir pazīstamas lietas.

## 2. Kas ar datiem bija nepareizi un ko es ar tiem izdarīju?

- Tukšās vērtības failā ir ierakstītas kā "?". Nolasot failu, norādīju `na_values="?"`, lai pandas tās uztvertu kā trūkstošas.
- Kolonnas caused_by, vendor, cmdb_ci, rfc un problem_id ir aizpildītas mazāk nekā 2% rindu (caused_by tikai 0,02%). Tās izmetu.
- opened_at un sys_updated_at ir teksts formātā diena/mēnesis/gads ("29/2/2016 01:16"). Pārvērtu tos par datumiem.
- Viens incidents ir daudzās rindās - vidēji 5,7, maksimāli 58. Ja tās atstātu, viens un tas pats pieteikums nonāktu gan treniņa, gan testa datos, un modelis testā "atpazītu" jau redzētu pieteikumu. Tāpēc katram incidentam atstāju vienu rindu.
- made_sla mainās laika gaitā. Pirmajā ierakstā tas ir True 24 917 no 24 918 incidentiem un kļūst False tikai tad, kad SLA jau ir pārkāpts (atpakaļ uz True tas nemainās nevienam incidentam). Tāpēc pazīmes ņēmu no pirmā ieraksta (to, ko zina atvēršanas brīdī), bet rezultātu - no pēdējā, kad pieteikums jau slēgts. Starp citu, UCI aprakstā rakstīts, ka made_sla rāda, vai incidents "pārsniedza SLA", bet pēc datiem redzams, ka True nozīmē "SLA izpildīts".
- priority ir teksts "3 - Moderate", kategorijas, grupas un lokācijas - "Category 55", "Group 56" utt. Atstāju tikai skaitli.
- Ap 900 incidentiem pirmajā ierakstā vēl nav atbalsta grupas, dažiem trūkst kategorijas vai lokācijas. Tos izmetu.
- Personu ID (caller_id, opened_by, assigned_to u. c.) modelim nedevu, lai tas nemācītos konkrētus cilvēkus. impact un urgency arī neņēmu, jo priority sistēma aprēķina tieši no tiem.

Rindu skaits: 141 712 sākumā -> 24 918 pēc apvienošanas -> 23 994 beigās.

Viens ierobežojums, ko pamanīju: ap 7% incidentu žurnālā pirmo reizi parādās jau stāvoklī "Resolved", tāpēc tiem "atvēršanas brīža" dati patiesībā ir no vēlāka brīža. Tos atstāju, bet tas nozīmē, ka daļā gadījumu modelim ir mazliet vairāk informācijas, nekā būtu reālā situācijā.

## 3. Ko modelis prognozē un cik labi?

Modelis ir lēmumu koks (DecisionTreeClassifier, max_depth=8). Brīdī, kad pieteikums ir atvērts, tas prognozē, vai šim pieteikumam tiks pārkāpts SLA (1) vai nē (0). Pazīmes ir 7: prioritāte, kategorija, apakškategorija, atbalsta grupa, lokācija, atvēršanas stunda un nedēļas diena. 80% datu izmantoju treniņam un 20% (4799 incidenti) testam.

modelis.py izvade:

```
Testa datos: 4799 incidenti
Precizitāte:  modelis 71.8%  |  bāzes līnija 64.0%
Bāzes līnija vienmēr saka 0 (SLA netiks pārkāpts)
Modelis pārspēj bāzes līniju par 7.8 procentpunktiem.
Precizitāte treniņa datos: 72.6%

Pareizi noķerti SLA pārkāpumi: 722 no 1726
Nepamatotas trauksmes (teica 'būs pārkāpums', bet nebija): 350
Nepamanīti pārkāpumi (teica 'viss būs labi', bet SLA tika pārkāpts): 1004
```

Bāzes līnija ir 64,0%: ja vienmēr teiktu "SLA netiks pārkāpts", būtu taisnība 64% gadījumu, jo tik liela daļa pieteikumu SLA izpilda. Mans modelis ir pareizs 71,8% gadījumu, tātad bāzes līniju tas pārspēj par 7,8 procentpunktiem. Tas ir labāk nekā vienkārši minēt, bet ne daudz.

Precizitāte vien te daudz nepasaka. No 1726 pārkāpumiem testa datos modelis noķer tikai 722 (ap 42%), bet 1004 palaiž garām. Kad modelis saka "būs pārkāpums", tam ir taisnība 722 reizes no 1072 (ap 67%).

Svarīgākā pazīme ir atbalsta grupa (0,42), tad kategorija (0,23) un apakškategorija (0,14). Prioritāte pati par sevi palīdz maz, jo 95% pieteikumu ir "3 - Moderate", un stunda ar nedēļas dienu gandrīz neko neietekmē. Tātad modelis būtībā saka: tas, vai SLA tiks izpildīts, visvairāk atkarīgs no tā, kura grupa pieteikumu saņem un par ko ir problēma.

Pamēģināju arī koku bez dziļuma ierobežojuma: tad treniņa datos precizitāte ir 94,6%, bet testa datos tikai 69,1%, jo koks iemācās treniņa datus no galvas. Ar max_depth=8 abi skaitļi ir tuvu viens otram (72,6% un 71,8%).

## 4. Ko es darītu ar prognozi reālā sistēmā?

Modelis strādātu ServiceNow brīdī, kad pieteikums tiek reģistrēts. Ja tas prognozē "1" (SLA tiks pārkāpts), sistēma automātiski nosūta paziņojumu atbildīgās grupas vadītājam (piemēram, Teams kanālā) ar pieteikuma numuru un atzīmi "SLA risks", un vadītājs 30 minūšu laikā piešķir pieteikumu konkrētam tehniķim, nevis atstāj to kopējā rindā. Ja modelis saka "0", nekas nemainās un pieteikums iet parastajā kārtībā.

## 5. Kas notiek, ja modelis kļūdās?

Nepamatota trauksme - modelis saka "būs pārkāpums", bet SLA tiktu izpildīts arī tāpat (testa datos 350 gadījumi). Tas maksā grupas vadītāja laiku: jāatver pieteikums un jāizlemj, kam to dot, aptuveni 5 minūtes. Turklāt šo pieteikumu apstrādā ātrāk par citiem, tāpēc kāds cits pieteikums var nokavēties. Ja šādu trauksmju ir daudz, cilvēki pārstāj paziņojumiem ticēt un sāk tos ignorēt.

Nepamanīta problēma - modelis saka "viss būs labi", bet SLA tiek pārkāpts (testa datos 1004 gadījumi). Pieteikums paliek parastajā rindā un tiek atrisināts par vēlu: lietotājs ilgāk nevar normāli strādāt (piemēram, nav piekļuves sistēmai vai nestrādā dators), uzņēmumam var nākties maksāt līgumsodu par SLA neizpildi, un klients ir neapmierināts.

Sliktāka ir nepamanīta problēma, jo nepamatota trauksme izmaksā dažas minūtes darba, bet SLA pārkāpums - naudu un lietotāja dīkstāvi. Tieši šeit mans modelis ir vājš: tas palaiž garām vairāk nekā pusi pārkāpumu, tāpēc parastos SLA taimerus un eskalācijas izslēgt nedrīkst, modelis var būt tikai papildu signāls. Ja gribētu noķert vairāk pārkāpumu, varētu pazemināt robežu, no kuras modelis saka "1", bet tad pieaugtu arī nepamatoto trauksmju skaits.

## 6. Ko ar šo modeli NEDRĪKST darīt?

Ar šo modeli nedrīkst vērtēt vai sodīt atbalsta grupas vai konkrētus darbiniekus, piemēram, piešķirot prēmijas pēc tā, cik pārkāpumu modelis "paredz" viņu grupai. Svarīgākā pazīme ir assignment_group, bet modelis rāda tikai sakarību, nevis cēloni: grupa 70 apstrādā pusi no visiem pieteikumiem un pārkāpj SLA 25% gadījumu, grupas 20 un 25 - ap 50%, bet tas var būt tāpēc, ka tām nonāk sarežģītāki pieteikumi, nevis tāpēc, ka tās strādā sliktāk.

## Pašvērtējums

Izdevās saprast, ka šajā žurnālā viens incidents ir daudzās rindās un made_sla rezultāts jāņem no pēdējā ieraksta, un pēc tam modelis pārspēja bāzes līniju par 7,8 procentpunktiem. Neizdevās uztaisīt modeli, kas noķertu vismaz pusi SLA pārkāpumu - tas palaiž garām 1004 no 1726. Nākamreiz max_depth izvēlētos ar atsevišķu validācijas kopu, nevis skatoties uz testa rezultātu, un pamēģinātu class_weight="balanced", lai modelis vairāk pievērstu uzmanību pārkāpumiem.
