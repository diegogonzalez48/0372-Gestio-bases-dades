# A5 · Consultes sobre una taula i resums

<!-- base: empresa -->

> **RA4.** Consulta la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [4. Realització de consultes](teoria/4-consultes.md).

!!! abstract "A5 · Consultes sobre una taula i resums (16 h, setmanes 15–18)"
    - **Pt5** Informe per a la direcció: cada pregunta, la consulta que la respon, el resultat i què hi fan els nuls.
    - **Q5** Qüestionari amb consultes corregides per CodeRunner. La prova **Pe2** (setmana 22) també avalua el RA4.

Els exemples fan servir la base `empresa` ([Laboratori](laboratori.md)). Els resultats són de PostgreSQL; si no es diu res, MariaDB dona les mateixes
files. Per veure-ho gravat i fer més reptes: lliçons [L1](https://diegogonzalez48.github.io/SQL-Segur/l01-select/),
[L2](https://diegogonzalez48.github.io/SQL-Segur/l02-null/) i [L4](https://diegogonzalez48.github.io/SQL-Segur/l04-group/) de SQL segur.

## 1. Amb què es consulta

| Eina | Bona per a |
| --- | --- |
| `psql`, `mariadb` | Provar ràpid, guions, servidors sense escriptori |
| DBeaver, pgAdmin | Veure moltes files, completar noms, exportar |
| Filtre de la graella (DBeaver) | Mirar una taula sense escriure SQL |

L'eina gràfica també acaba enviant SQL. Quan filtris amb el ratolí, mira quina consulta ha generat.

## 2. L'ordre `SELECT`

<!-- prova: pg ma -->
```sql title="Portàtils i sobretaules, per nom"
SELECT nom, tipus AS classe
FROM equips
WHERE tipus <> 'servidor'
ORDER BY nom DESC
LIMIT 3;
```

<!-- sortida -->
```text title="Resultat"
  nom   |   classe
--------+------------
 SB-005 | sobretaula
 SB-004 | sobretaula
 PT-006 | portatil
(3 rows)
```

S'escriu en un ordre i **s'executa en un altre**:

| S'escriu | S'executa | Què fa |
| --- | --- | --- |
| `SELECT` | 5 | Tria i calcula columnes |
| `FROM` | 1 | Agafa la taula |
| `WHERE` | 2 | Filtra **files** |
| `GROUP BY` | 3 | Fa grups |
| `HAVING` | 4 | Filtra **grups** |
| `ORDER BY` | 6 | Ordena |
| `LIMIT` | 7 | Es queda les primeres |

Per això l'àlies `classe` no es pot fer servir al `WHERE`: encara no existeix. Sense `ORDER BY`, **l'ordre no està garantit**, encara que
sempre et surti igual.

| Condició | Exemple |
| --- | --- |
| Interval, tots dos inclosos | `sou BETWEEN 2000 AND 2600` |
| Llista | `estat IN ('obert', 'en_curs')` |
| Patró: `%` qualsevol text, `_` un caràcter | `nom LIKE 'PT-%'` |
| Combinar | `AND`, `OR`, `NOT`; amb parèntesis si barreges `AND` i `OR` |
| Sense repetits | `SELECT DISTINCT ip FROM accessos` |

!!! note "Estàndard i motors"
    L'estàndard diu `FETCH FIRST 3 ROWS ONLY`, que funciona als dos. `LIMIT` és més curt i també. A MariaDB, `LIKE` i `=` no distingeixen
    majúscules amb l'ordenació habitual; a PostgreSQL, sí (tens `ILIKE`).

## 3. Funcions i `CASE`

| Per a | PostgreSQL | MariaDB |
| --- | --- | --- |
| Majúscules, mida | `UPPER(nom)`, `LENGTH(nom)` | `UPPER(nom)`, `CHAR_LENGTH(nom)` |
| Enganxar text | `nom || ' (' || usuari || ')'` | `CONCAT(nom, ' (', usuari, ')')` |
| Arrodonir | `ROUND(x, 2)` | `ROUND(x, 2)` |
| Any d'una data | `EXTRACT(YEAR FROM data_alta)` | `EXTRACT(YEAR FROM data_alta)` |
| Donar format a una data | `TO_CHAR(d, 'DD/MM/YYYY')` | `DATE_FORMAT(d, '%d/%m/%Y')` |

`CONCAT` també funciona a PostgreSQL. A MariaDB, `||` vol dir «o» si no es canvia la configuració.

<!-- prova: pg ma -->
```sql title="Etiquetes amb CASE"
SELECT assumpte,
       CASE WHEN prioritat >= 4 THEN 'urgent'
            WHEN prioritat = 3  THEN 'normal'
            ELSE 'pot esperar' END AS atencio
FROM tiquets
WHERE creat_el >= '2026-12-01'
ORDER BY prioritat DESC, id;
```

<!-- sortida -->
```text title="Resultat"
            assumpte            |   atencio
--------------------------------+-------------
 La VPN es talla                | urgent
 No puc entrar a l'ERP          | urgent
 Accés a la carpeta de vendes   | normal
 Actualitzar el programa de TPV | pot esperar
 Ratolí nou                     | pot esperar
(5 rows)
```

!!! tip "Filtrar dates sense funcions"
    Escriu `creat_el >= '2026-12-01' AND creat_el < '2027-01-01'` en lloc d'`EXTRACT(MONTH …) = 12`. És correcte fins a l'últim segon, no
    barreja anys i el motor pot fer servir un índex.

## 4. Valors nuls

`NULL` vol dir **desconegut**, no zero ni text buit. Comparar-hi qualsevol cosa dona «desconegut», i `WHERE` només deixa passar el que és cert.

<!-- prova: pg ma -->
```sql title="Tres recomptes que no quadren"
SELECT COUNT(*)                                       AS total,
       COUNT(CASE WHEN departament_id = 2 THEN 1 END)  AS del_2,
       COUNT(CASE WHEN departament_id <> 2 THEN 1 END) AS no_del_2
FROM empleats;
```

<!-- sortida -->
```text title="Resultat: 3 + 6 no fan 10"
 total | del_2 | no_del_2
-------+-------+----------
    10 |     3 |        6
(1 row)
```

Falta l'Iker, que encara no té departament.

| Vull… | S'escriu | No serveix |
| --- | --- | --- |
| Els que no en tenen | `departament_id IS NULL` | `= NULL` |
| Tots menys els del 2 | `departament_id <> 2 OR departament_id IS NULL` | `<> 2` sol |
| Un valor si és nul | `COALESCE(departament_id, 0)` | |
| Comparar tractant el nul com un valor | `IS DISTINCT FROM` (PostgreSQL), `NOT (a <=> b)` (MariaDB) | |

!!! danger "🔒 Seguretat: un filtre que s'oblida dels nuls"
    Un informe d'accessos sospitosos amb `WHERE pais <> 'ES'` no mostra les connexions de país **desconegut**, que són les que més interessen.

## 5. Consultes de resum

| Funció | Els nuls |
| --- | --- |
| `COUNT(*)` | Compta files: hi són tots |
| `COUNT(columna)` | No compta els nuls |
| `COUNT(DISTINCT columna)` | Valors diferents, sense nuls |
| `SUM`, `AVG`, `MIN`, `MAX` | S'ignoren. Si no hi ha cap valor, el resultat és `NULL` |

<!-- prova: pg ma -->
```sql title="Intents d'accés fallits per adreça, només si n'hi ha més d'un"
SELECT ip, COUNT(*) AS intents, COUNT(DISTINCT usuari) AS usuaris
FROM accessos
WHERE resultat = 'error'
GROUP BY ip
HAVING COUNT(*) > 1
ORDER BY intents DESC;
```

<!-- sortida -->
```text title="Resultat: una sola adreça prova cinc usuaris"
      ip      | intents | usuaris
--------------+---------+---------
 203.0.113.50 |       6 |       5
(1 row)
```

- `WHERE` filtra files **abans** d'agrupar; `HAVING`, grups **després**.
- Al `SELECT` només hi pot haver columnes del `GROUP BY` o funcions de resum.

<!-- prova: pg falla=42803 -->
```sql title="Error: quin nom ha de mostrar de cada departament?"
SELECT departament_id, nom, COUNT(*) FROM empleats GROUP BY departament_id;
```

PostgreSQL ho rebutja. MariaDB, amb la configuració per defecte, **ho accepta** i mostra un nom qualsevol del grup: un resultat fals que
sembla bo. Activa-hi el mode estricte:

<!-- prova: ma falla=1055 -->
```sql title="MariaDB"
SET SESSION sql_mode = CONCAT(@@sql_mode, ',ONLY_FULL_GROUP_BY');
SELECT departament_id, nom, COUNT(*) FROM empleats GROUP BY departament_id;
```

## 6. Quan el resultat no és el que esperaves

| Símptoma | Causa probable |
| --- | --- |
| Falten files | Un nul al `WHERE` |
| Una mitjana massa alta | `AVG` ha ignorat els nuls. Volies `AVG(COALESCE(x, 0))`? |
| Surt una fila amb `NULL` | `SUM` d'un conjunt buit: `COALESCE(SUM(x), 0)` |
| `column "xxx" does not exist` | A PostgreSQL, el text va entre cometes simples; les dobles són per a noms |
| El recompte no lliga | Fes la mateixa consulta sense agrupar i compta a mà les files d'un grup |

## 7. Comprovació

**Pt5:** per a cada pregunta de la direcció, la consulta, el resultat i una frase que l'interpreta; per a dues, què canvia si hi ha nuls; una
consulta feta amb els filtres de DBeaver i l'SQL que ha generat; i el fitxer `.sql` amb totes les consultes comentades, que s'ha d'executar sencer.

CodeRunner comprova la consulta amb **altres dades**. Si la teva només funciona amb les del laboratori, ho notarà. No hi escriguis identificadors a
mà («`WHERE id = 7`») si la pregunta no ho diu.

## Autoavaluació

??? question "`SELECT AVG(nota)` amb les notes 10, 5 i NULL. Quant dona?"
    7,5. El nul no entra ni a la suma ni al recompte.

??? question "Quina diferència hi ha entre `COUNT(*)` i `COUNT(tancat_el)` a la taula de tiquets?"
    El primer compta tots els tiquets; el segon, només els que tenen data de tancament.

??? question "Vols els departaments amb més de dos empleats que cobrin més de 2.000 €. Què va al `WHERE` i què al `HAVING`?"
    El sou al `WHERE` (és una condició de cada fila) i el recompte al `HAVING` (és del grup).

??? question "Per què `WHERE classe = 'portatil'` falla si has escrit `tipus AS classe`?"
    Perquè el `WHERE` s'executa abans que el `SELECT`, i l'àlies encara no existeix.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 4a Identifica les eines i les sentències per realitzar consultes. | 1, 2 |
| 4b Realitza consultes simples sobre una taula. | 2–4 |
| 4c Realitza consultes que generen valors de resum. | 5 |
