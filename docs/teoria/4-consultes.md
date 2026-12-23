# 4. Realització de consultes

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA4.** Consulta la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

    Criteris d'avaluació: 4.1 eines i sentències · 4.2 consultes simples · 4.3 valors de resum · 4.4 composicions internes · 4.5 composicions externes ·
    4.6 subconsultes · 4.7 avantatges i inconvenients de les diferents opcions.

    A la pràctica: [Guia del laboratori · A5](../a5-consultes.md) i [A6](../a6-composicions.md).

## 4.1 Eines gràfiques proporcionades pel sistema gestor per la realització de consultes

| Eina | Com funciona |
| --- | --- |
| **Editor d'SQL** | S'escriu la consulta i el resultat surt en una graella |
| **Constructor visual** | S'arrosseguen taules i es marquen columnes; l'eina escriu l'SQL |
| **Filtres de la graella** | S'ordena i es filtra una taula amb el ratolí |
| **Pla d'execució gràfic** | Dibuixa els passos que farà el motor |
| **Exportació** | Desa el resultat en CSV, JSON o full de càlcul |

Precaucions:

- Moltes eines **limiten les files** mostrades (200, 500, 1.000). El recompte de la graella no és el total de la taula.
- En alguns programes, si hi ha text seleccionat, només s'executa la selecció. Amb un `DELETE`, això pot deixar fora el `WHERE`.
- El constructor visual genera consultes correctes per a casos senzills, però no substitueix entendre-les.

## 4.2 La sentència SELECT

### Estructura completa

```text
SELECT   [DISTINCT] expressions
FROM     taula [composicions]
WHERE    condició sobre files
GROUP BY expressions
HAVING   condició sobre grups
ORDER BY expressions [ASC | DESC]
OFFSET n ROWS FETCH FIRST m ROWS ONLY
```

Només `SELECT` és obligatori. L'ordre d'escriptura és fix, però l'ordre **lògic d'avaluació** és un altre:

`FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `FETCH`

D'aquí surten la majoria de regles que semblen arbitràries: un àlies del `SELECT` es pot fer servir a l'`ORDER BY` i no al `WHERE`; una funció de resum pot anar al
`HAVING` i no al `WHERE`.

### Expressions i àlies

<!-- prova: pg ma -->
```sql
SELECT titol,
       preu,
       ROUND(preu * 1.04, 2) AS amb_iva,
       2026 - any_pub        AS antiguitat
FROM llibres
WHERE preu IS NOT NULL
ORDER BY antiguitat DESC, titol
FETCH FIRST 3 ROWS ONLY;
```

<!-- sortida -->
```text title="Resultat"
          titol           | preu  | amb_iva | antiguitat
--------------------------+-------+---------+------------
 El model relacional      | 24.00 |   24.96 |         14
 Introducció a les xarxes | 32.50 |   33.80 |          8
 Tallafocs i VPN          | 39.00 |   40.56 |          6
(3 rows)
```

`SELECT *` és còmode per explorar. En un guió o una aplicació, escriu les columnes: el resultat no canviarà si algú modifica la taula, viatjaran menys dades i no se'n mostraran
de sensibles sense voler.

### Funcions més habituals

| Tipus | Funcions |
| --- | --- |
| Text | `UPPER`, `LOWER`, `TRIM`, `SUBSTRING(t FROM i FOR n)`, `REPLACE`, `CHAR_LENGTH`, `CONCAT` |
| Numèriques | `ROUND`, `CEILING`, `FLOOR`, `ABS`, `MOD` |
| Dates | `CURRENT_DATE`, `CURRENT_TIMESTAMP`, `EXTRACT(YEAR FROM d)` |
| Conversió | `CAST(x AS tipus)` |
| Condicionals | `CASE`, `COALESCE`, `NULLIF` |

Les operacions amb dates varien:

| Operació | PostgreSQL | MariaDB |
| --- | --- | --- |
| Dies entre dues dates | `retorn - sortida` | `DATEDIFF(retorn, sortida)` |
| Sumar 15 dies | `sortida + 15` | `sortida + INTERVAL 15 DAY` |
| Primer dia del mes | `DATE_TRUNC('month', d)` | `DATE_FORMAT(d, '%Y-%m-01')` |

!!! warning "La divisió entre enters"
    `7 / 2` dona `3` a PostgreSQL i SQL Server, i `3.5` a MariaDB. Si vols decimals, converteix-ne un: `CAST(7 AS NUMERIC) / 2`.

### `CASE`

```text
CASE WHEN condició1 THEN valor1
     WHEN condició2 THEN valor2
     ELSE valor3
END
```

S'avaluen en ordre i s'agafa la primera que es compleix. Sense `ELSE`, el resultat és nul.

## 4.3 Selecció i ordenació de registres. Tractament de valors nuls

### Operadors de comparació

| Operador | Significat | Exemple |
| --- | --- | --- |
| `=`, `<>`, `<`, `<=`, `>`, `>=` | Comparació | `any_pub >= 2020` |
| `BETWEEN a AND b` | Interval amb els extrems inclosos | `preu BETWEEN 30 AND 40` |
| `IN (…)` | És a la llista | `categoria IN ('dades', 'xarxes')` |
| `LIKE` | Patró amb `%` i `_` | `titol LIKE '%xarxes'` |
| `IS NULL`, `IS NOT NULL` | Presència de valor | `retorn IS NULL` |

Per buscar un `%` literal cal un caràcter d'escapament: `LIKE '100!%' ESCAPE '!'`.

### Operadors lògics i precedència

`NOT` s'avalua abans que `AND`, i `AND` abans que `OR`. Aquestes dues consultes són diferents:

<!-- prova: pg ma -->
```sql title="Sense parèntesis: tots els de dades, i els de xarxes posteriors a 2019"
SELECT titol FROM llibres
WHERE categoria = 'dades' OR categoria = 'xarxes' AND any_pub > 2019
ORDER BY titol;
```

<!-- sortida -->
```text title="Resultat"
        titol
---------------------
 El model relacional
 SQL pas a pas
 Tallafocs i VPN
(3 rows)
```

<!-- prova: pg ma -->
```sql title="Amb parèntesis: de dades o de xarxes, i posteriors a 2019"
SELECT titol FROM llibres
WHERE (categoria = 'dades' OR categoria = 'xarxes') AND any_pub > 2019
ORDER BY titol;
```

<!-- sortida -->
```text title="Resultat"
      titol
-----------------
 SQL pas a pas
 Tallafocs i VPN
(2 rows)
```

### Lògica de tres valors

Una comparació amb un nul no és certa ni falsa: és **desconeguda** (U).

| A | B | A AND B | A OR B |
| --- | --- | --- | --- |
| Cert | U | U | **Cert** |
| Fals | U | **Fals** | U |
| U | U | U | U |

`NOT U` és U. El `WHERE` només deixa passar les files on la condició és **certa**; un `CHECK`, en canvi, només rebutja les **falses**.

Conseqüències:

- `preu = NULL` no torna mai cap fila. Cal `preu IS NULL`.
- `pais <> 'ES'` no torna els autors de país desconegut.
- `x NOT IN (1, 2, NULL)` no és mai cert.
- Qualsevol operació aritmètica amb un nul dona nul.

### Funcions per tractar nuls

| Funció | Resultat |
| --- | --- |
| `COALESCE(a, b, c)` | El primer que no és nul |
| `NULLIF(a, b)` | Nul si són iguals; si no, `a`. Evita divisions per zero: `x / NULLIF(y, 0)` |

<!-- prova: pg ma -->
```sql
SELECT nom, COALESCE(pais, '??') AS pais
FROM autors
ORDER BY nom;
```

<!-- sortida -->
```text title="Resultat"
     nom      | pais
--------------+------
 Elena Riu    | ES
 Marc Dalmau  | ES
 Omar Haddad  | ??
 Sofia Keller | DE
(4 rows)
```

### Ordenació

- `ORDER BY` pot tenir diversos criteris, cada un amb el seu sentit: `ORDER BY categoria, preu DESC`.
- **On van els nuls?** PostgreSQL i Oracle els consideren els més grans (al final en ordre ascendent). MariaDB, SQL Server i SQLite, els més petits (al principi). A PostgreSQL es pot
  indicar amb `NULLS FIRST` o `NULLS LAST`.
- L'ordre de les lletres accentuades depèn de l'ordenació (*collation*) de la base.
- Sense `ORDER BY`, l'ordre **no està definit**.

### Eliminar repetits i paginar

`SELECT DISTINCT` elimina files repetides del resultat i considera tota la fila, no només la primera columna.

Per paginar: `ORDER BY titol, id OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY`. Cal un ordre **sense empats** (per això hi ha `id`), o un registre podria sortir en dues pàgines i un altre
en cap.

## 4.4 Consultes de resum. Agrupament de registres

### Funcions de resum

| Funció | Calcula | Nuls |
| --- | --- | --- |
| `COUNT(*)` | Files | Compta totes les files |
| `COUNT(x)` | Valors de *x* | Els ignora |
| `COUNT(DISTINCT x)` | Valors diferents | Els ignora |
| `SUM(x)`, `AVG(x)` | Suma, mitjana | Els ignora |
| `MIN(x)`, `MAX(x)` | Extrems, també de text i dates | Els ignora |

<!-- prova: pg ma -->
```sql
SELECT COUNT(*)    AS llibres,
       COUNT(preu) AS amb_preu,
       SUM(preu)   AS total,
       ROUND(AVG(preu), 2) AS mitjana
FROM llibres;
```

<!-- sortida -->
```text title="Resultat: 200,40 entre 6, no entre 7"
 llibres | amb_preu | total  | mitjana
---------+----------+--------+---------
       7 |        6 | 200.40 |   33.40
(1 row)
```

Sobre un conjunt **buit**, `COUNT` torna 0 i les altres, nul.

### `GROUP BY`

Reparteix les files en grups amb el mateix valor i calcula una fila de resultat per grup.

**Regla:** tota columna del `SELECT` ha de ser al `GROUP BY` o dins d'una funció de resum. Si no, no se sabria quin valor mostrar. Els nuls formen **un sol grup**.

<!-- prova: pg ma -->
```sql
SELECT categoria, COUNT(*) AS quants, MAX(any_pub) AS mes_nou
FROM llibres
GROUP BY categoria
HAVING COUNT(*) >= 2
ORDER BY categoria;
```

<!-- sortida -->
```text title="Resultat"
 categoria | quants | mes_nou
-----------+--------+---------
 dades     |      2 |    2021
 xarxes    |      2 |    2020
(2 rows)
```

### `WHERE` o `HAVING`

| | `WHERE` | `HAVING` |
| --- | --- | --- |
| Filtra | Files | Grups |
| Moment | Abans d'agrupar | Després |
| Funcions de resum | No | Sí |

Si una condició pot anar a qualsevol dels dos, posa-la al `WHERE`: hi haurà menys files per agrupar.

### Recomptes condicionals

Per obtenir diversos recomptes en una sola passada:

<!-- prova: pg ma -->
```sql
SELECT COUNT(*) AS prestecs,
       SUM(CASE WHEN retorn IS NULL THEN 1 ELSE 0 END) AS oberts
FROM prestecs;
```

<!-- sortida -->
```text title="Resultat"
 prestecs | oberts
----------+--------
        6 |      2
(1 row)
```

L'estàndard té `COUNT(*) FILTER (WHERE …)`, que admeten PostgreSQL i SQLite.

### Subtotals

`GROUP BY ROLLUP (a, b)` afegeix subtotals i el total general, amb nuls a les columnes resumides. És estàndard a PostgreSQL, SQL Server i Oracle; a MariaDB s'escriu
`GROUP BY a, b WITH ROLLUP`.

## 4.5 Unió de consultes

Els operadors de conjunts combinen els resultats de dues consultes **en vertical**, una sota l'altra.

| Operador | Resultat | Repetits |
| --- | --- | --- |
| `UNION` | Files de totes dues | Els elimina |
| `UNION ALL` | Files de totes dues | Els conserva |
| `INTERSECT` | Files comunes | Els elimina |
| `EXCEPT` (`MINUS` a Oracle) | Files de la primera que no són a la segona | Els elimina |

Condicions: mateix nombre de columnes, en el mateix ordre i amb tipus compatibles. Els noms són els de la primera consulta i hi ha **un sol** `ORDER BY`, al final.

<!-- prova: pg ma -->
```sql title="Llibres que no s'han prestat mai"
SELECT id FROM llibres
EXCEPT
SELECT llibre_id FROM prestecs
ORDER BY id;
```

<!-- sortida -->
```text title="Resultat"
 id
----
  4
  5
  7
(3 rows)
```

- `UNION ALL` és més ràpid, perquè no ha de buscar repetits. Fes servir `UNION` només si els vols eliminar.
- En aquests operadors, dos nuls **sí** que es consideren iguals.
- `INTERSECT` s'avalua abans que `UNION` i `EXCEPT`. En cas de dubte, parèntesis.

## 4.6 Composicions internes i externes

Una **composició** (*join*) combina taules **en horitzontal**: posa al costat les files que estan relacionades.

### Del producte cartesià a la composició

`CROSS JOIN` combina cada fila d'una taula amb totes les de l'altra: 7 llibres × 4 socis = 28 files. La composició interna és el producte cartesià **filtrat** per una condició. És la
manera d'entendre-la, no com la fa el motor.

### Interna

<!-- prova: pg ma -->
```sql title="Qui té cada llibre ara"
SELECT l.titol, s.nom, p.sortida
FROM prestecs p
INNER JOIN llibres l ON l.id = p.llibre_id
INNER JOIN socis   s ON s.id = p.soci_id
WHERE p.retorn IS NULL
ORDER BY p.sortida;
```

<!-- sortida -->
```text title="Resultat"
         titol         |    nom     |  sortida
-----------------------+------------+------------
 Criptografia pràctica | Berta Coll | 2026-02-15
 SQL pas a pas         | Ivet Mora  | 2026-03-12
(2 rows)
```

Formes d'escriure-la:

| Forma | Comentari |
| --- | --- |
| `JOIN … ON a.x = b.y` | La recomanada |
| `JOIN … USING (x)` | Si la columna es diu igual a totes dues |
| `NATURAL JOIN` | Uneix per totes les columnes amb el mateix nom. **Evita-la**: si s'hi afegeix una columna `nom`, el resultat canvia sense avisar |
| `FROM a, b WHERE a.x = b.y` | Antiga. Oblidar la condició dona un producte cartesià |

Segons la condició: **equicomposició** si és una igualtat, **composició theta** si és una altra comparació (per exemple, `ON p.sortida BETWEEN t.inici AND t.fi`).

### Relacions N:M

Es passa per la taula intermèdia, amb dues composicions:

<!-- prova: pg ma -->
```sql
SELECT l.titol, a.nom AS autor
FROM llibres l
JOIN autories x ON x.llibre_id = l.id
JOIN autors a   ON a.id = x.autor_id
WHERE l.categoria = 'xarxes'
ORDER BY l.titol, a.nom;
```

<!-- sortida -->
```text title="Resultat: el llibre amb dues autores surt dues vegades"
          titol           |    autor
--------------------------+--------------
 Introducció a les xarxes | Elena Riu
 Tallafocs i VPN          | Elena Riu
 Tallafocs i VPN          | Sofia Keller
(3 rows)
```

### Externes

Conserven files sense parella i omplen amb nuls les columnes de l'altra taula.

| Composició | Conserva |
| --- | --- |
| `LEFT [OUTER] JOIN` | Totes les files de l'esquerra |
| `RIGHT [OUTER] JOIN` | Totes les de la dreta |
| `FULL [OUTER] JOIN` | Totes les de les dues |

<!-- prova: pg ma -->
```sql title="Préstecs de cada soci, també els que no n'han fet cap"
SELECT s.nom, COUNT(p.id) AS prestecs
FROM socis s
LEFT JOIN prestecs p ON p.soci_id = s.id
GROUP BY s.id, s.nom
ORDER BY prestecs DESC, s.nom;
```

<!-- sortida -->
```text title="Resultat"
    nom     | prestecs
------------+----------
 Berta Coll |        2
 Hugo Pons  |        2
 Ivet Mora  |        2
 Quim Lara  |        0
(4 rows)
```

Si un motor no té `FULL JOIN`, s'obté amb la unió d'una esquerra i una dreta.

**Condició a l'`ON` o al `WHERE`.** En una interna és indiferent. En una externa, no: l'`ON` decideix quines files **s'aparellen**; el `WHERE`, quines **queden** al final.

### Reflexiva

Una taula es compon amb ella mateixa, amb un àlies per a cada paper:

<!-- prova: pg ma -->
```sql
SELECT s.nom AS soci, padri.nom AS convidat_per
FROM socis s
LEFT JOIN socis padri ON padri.id = s.porta_id
ORDER BY s.id;
```

<!-- sortida -->
```text title="Resultat"
    soci    | convidat_per
------------+--------------
 Berta Coll |
 Hugo Pons  | Berta Coll
 Ivet Mora  | Berta Coll
 Quim Lara  | Hugo Pons
(4 rows)
```

Per recórrer tots els nivells d'una jerarquia (qui va convidar qui va convidar…) cal una consulta recursiva, `WITH RECURSIVE`:

<!-- prova: pg ma -->
```sql
WITH RECURSIVE cadena AS (
    SELECT id, nom, 0 AS nivell FROM socis WHERE porta_id IS NULL
    UNION ALL
    SELECT s.id, s.nom, c.nivell + 1
    FROM socis s JOIN cadena c ON s.porta_id = c.id
)
SELECT nom, nivell FROM cadena ORDER BY nivell, nom;
```

<!-- sortida -->
```text title="Resultat"
    nom     | nivell
------------+--------
 Berta Coll |      0
 Hugo Pons  |      1
 Ivet Mora  |      1
 Quim Lara  |      2
(4 rows)
```

### Com ho executa el motor

| Algorisme | Idea | Va bé quan |
| --- | --- | --- |
| **Bucles imbricats** | Per a cada fila d'una taula, busca a l'altra | Poques files i un índex |
| **Dispersió** (*hash join*) | Fa una taula *hash* de la petita i hi busca les de la gran | Taules grans sense ordenar, igualtats |
| **Fusió** (*merge join*) | Recorre les dues ordenades alhora | Ja estan ordenades |

## 4.7 Subconsultes

Una **subconsulta** és un `SELECT` dins d'una altra ordre, entre parèntesis.

### Segons el que torna

| Tipus | Torna | Operadors |
| --- | --- | --- |
| Escalar | Una fila i una columna | `=`, `<`, `>`… |
| De columna | Una columna | `IN`, `ANY`, `ALL` |
| De fila | Una fila | `(a, b) = (SELECT …)` |
| De taula | Files i columnes | Al `FROM`, amb àlies |

Si una subconsulta escalar no troba res, val nul. Si torna més d'una fila, és un error d'execució, que pot no aparèixer fins que les dades canvien.

### Segons la dependència

**Independent**: s'executa una vegada.

<!-- prova: pg ma -->
```sql title="Llibres més cars que la mitjana"
SELECT titol, preu
FROM llibres
WHERE preu > (SELECT AVG(preu) FROM llibres)
ORDER BY preu DESC;
```

<!-- sortida -->
```text title="Resultat"
         titol         | preu
-----------------------+-------
 Criptografia pràctica | 41.90
 Tallafocs i VPN       | 39.00
 Linux al servidor     | 35.00
(3 rows)
```

**Correlacionada**: fa referència a la consulta de fora i, conceptualment, s'avalua per a cada fila.

<!-- prova: pg ma -->
```sql title="El llibre més nou de cada categoria"
SELECT l.categoria, l.titol, l.any_pub
FROM llibres l
WHERE l.any_pub = (SELECT MAX(x.any_pub) FROM llibres x WHERE x.categoria = l.categoria)
ORDER BY l.categoria;
```

<!-- sortida -->
```text title="Resultat"
 categoria |           titol            | any_pub
-----------+----------------------------+---------
 dades     | SQL pas a pas              |    2021
 general   | Història de la informàtica |    2015
 seguretat | Criptografia pràctica      |    2023
 sistemes  | Linux al servidor          |    2021
 xarxes    | Tallafocs i VPN            |    2020
(5 rows)
```

### `IN`, `ANY`, `ALL` i `EXISTS`

| Expressió | És certa si… |
| --- | --- |
| `x IN (subconsulta)` | *x* és igual a algun valor. Equival a `= ANY` |
| `x > ANY (…)` | És més gran que **algun** |
| `x > ALL (…)` | És més gran que **tots**. Amb una llista buida és certa |
| `EXISTS (…)` | La subconsulta torna alguna fila, sigui quina sigui |

`EXISTS` només mira si hi ha files: el que es posi al seu `SELECT` no importa, i s'acostuma a escriure `SELECT 1`.

<!-- prova: pg ma -->
```sql title="Socis que han agafat algun llibre de dades"
SELECT s.nom
FROM socis s
WHERE EXISTS (SELECT 1
              FROM prestecs p JOIN llibres l ON l.id = p.llibre_id
              WHERE p.soci_id = s.id AND l.categoria = 'dades')
ORDER BY s.nom;
```

<!-- sortida -->
```text title="Resultat"
    nom
------------
 Berta Coll
 Hugo Pons
 Ivet Mora
(3 rows)
```

### Expressions de taula comunes (`WITH`)

Donen nom a una subconsulta i la posen al principi. Avantatges: es llegeix de dalt a baix, es pot fer servir més d'una vegada i cada pas es pot provar per separat.

### On poden anar

| Lloc | Exemple d'ús |
| --- | --- |
| `WHERE`, `HAVING` | Comparar amb un valor calculat |
| `FROM` | Taula derivada |
| `SELECT` | Una dada extra per fila |
| `INSERT`, `UPDATE`, `DELETE` | [Bloc 5](5-edicio.md) |

## Complements per als criteris d'avaluació

### Avantatges i inconvenients de les diferents opcions (criteri 4.7)

Una mateixa pregunta té diverses solucions correctes. «Llibres que no s'han prestat mai»:

| Solució | A favor | En contra |
| --- | --- | --- |
| `NOT EXISTS` | Correcta amb nuls, eficient | Cal entendre la correlació |
| `LEFT JOIN … WHERE p.id IS NULL` | Es poden mostrar columnes de les dues | Menys evident |
| `NOT IN` | La més fàcil de llegir | **Falla** si la subconsulta conté un nul |
| `EXCEPT` | Molt clara | Només torna les columnes comparades |

Criteris, per ordre d'importància:

1. **Correcció**, també amb nuls, empats, grups buits i duplicats.
2. **Claredat** per a qui l'hagi de mantenir.
3. **Rendiment**, mesurat amb dades de mida real.
4. **Portabilitat**, si ha de funcionar en més d'un SGBD.

Els optimitzadors actuals sovint generen el mateix pla per a consultes equivalents: val la pena mirar el pla (`EXPLAIN`) abans de sacrificar la claredat.

**Què fa que una consulta sigui lenta:** aplicar una funció a la columna filtrada (`WHERE UPPER(nom) = …`), patrons que comencen per `%`, demanar columnes que no calen i
composicions que multipliquen files.

### Funcions de finestra (ampliació)

Calculen sobre un grup de files **sense fondre-les** en una de sola:

<!-- prova: pg ma -->
```sql
SELECT titol, categoria, preu,
       RANK() OVER (PARTITION BY categoria ORDER BY preu DESC) AS posicio
FROM llibres
WHERE categoria IN ('dades', 'xarxes')
ORDER BY categoria, posicio;
```

<!-- sortida -->
```text title="Resultat"
          titol           | categoria | preu  | posicio
--------------------------+-----------+-------+---------
 SQL pas a pas            | dades     | 28.00 |       1
 El model relacional      | dades     | 24.00 |       2
 Tallafocs i VPN          | xarxes    | 39.00 |       1
 Introducció a les xarxes | xarxes    | 32.50 |       2
(4 rows)
```

`ROW_NUMBER` numera sense repetir; `RANK` deixa forats després d'un empat; `DENSE_RANK`, no.

## Per repassar

??? question "1. Per què `SELECT preu * 1.04 AS total … WHERE total > 30` dona error?"
    Perquè el `WHERE` s'avalua abans que el `SELECT` i l'àlies encara no existeix. Cal repetir l'expressió o fer servir una subconsulta.

??? question "2. Una taula té 10 files i 3 nuls a la columna x. Quant valen `COUNT(*)` i `COUNT(x)`?"
    10 i 7.

??? question "3. Què torna `SELECT SUM(preu) FROM llibres WHERE any_pub = 1900` si no n'hi ha cap?"
    Nul, no zero. Per obtenir zero: `COALESCE(SUM(preu), 0)`.

??? question "4. A té 5 files i B en té 3. Quantes files pot tornar com a mínim un `LEFT JOIN` d'A amb B? I com a màxim?"
    Com a mínim 5, perquè es conserven totes les d'A. Com a màxim 15, si totes s'aparellen amb totes.

??? question "5. Quina diferència hi ha entre una composició i una unió?"
    La composició afegeix columnes d'una altra taula al costat. La unió afegeix files d'una altra consulta a sota.

??? question "6. Escriu «socis sense cap préstec» sense `NOT IN`."
    `SELECT s.nom FROM socis s WHERE NOT EXISTS (SELECT 1 FROM prestecs p WHERE p.soci_id = s.id);`

??? question "7. Per què cal un criteri sense empats per paginar?"
    Perquè amb empats l'ordre entre ells no està definit, i una fila podria sortir en dues pàgines i una altra en cap.

??? question "8. `WHERE x > ALL (SELECT …)` i la subconsulta no torna res. Quantes files passen?"
    Totes: la condició es compleix de manera trivial, perquè no hi ha cap valor que la contradigui.
