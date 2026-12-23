# A6 · Consultes sobre diverses taules

<!-- base: empresa -->

> **RA4.** Consulta la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [4. Realització de consultes](teoria/4-consultes.md).

!!! abstract "A6 · Consultes sobre diverses taules (16 h, setmanes 19–22)"
    - **Pt6** Petita auditoria d'equips, tiquets i accessos, amb dues preguntes resoltes de dues maneres.
    - **Q6** Qüestionari de composicions i subconsultes amb CodeRunner.
    - **Pe2** Prova del RA3 i del RA4 (setmana 22).

Més pràctica: lliçons [L3](https://diegogonzalez48.github.io/SQL-Segur/l03-join/) i
[L5](https://diegogonzalez48.github.io/SQL-Segur/l05-subconsultes/) de SQL segur.

## 1. Composició interna: les parelles que encaixen

<!-- prova: pg ma -->
```sql title="Tiquets oberts, amb la persona i el departament"
SELECT t.assumpte, e.nom, d.nom AS departament
FROM tiquets t
JOIN empleats e     ON e.id = t.empleat_id
JOIN departaments d ON d.id = e.departament_id
WHERE t.estat = 'obert'
ORDER BY t.id;
```

<!-- sortida -->
```text title="Resultat"
            assumpte            |    nom     | departament
--------------------------------+------------+-------------
 Ratolí nou                     | Oriol Mas  | Suport
 Actualitzar el programa de TPV | Pere Vila  | Suport
 No puc entrar a l'ERP          | Joan Serra | Vendes
(3 rows)
```

- `JOIN` i `INNER JOIN` són el mateix.
- L'àlies (`t`, `e`, `d`) escurça i evita ambigüitats: hi ha un `nom` a dues taules.
- La condició uneix gairebé sempre una **clau forana amb la seva primària**.
- Si oblides la condició, surten totes les combinacions: 9 tiquets × 10 empleats = 90 files. Quan és volgut, s'escriu `CROSS JOIN`.

## 2. Composició externa: el que falta també és informació

La interna amaga les files sense parella. L'externa les conserva i omple amb nuls:

| Composició | Conserva |
| --- | --- |
| `LEFT JOIN` | Totes les de l'esquerra |
| `RIGHT JOIN` | Totes les de la dreta (millor girar-la i fer `LEFT`) |
| `FULL JOIN` | Totes les de les dues bandes. MariaDB 11.8 no en té |

<!-- prova: pg ma -->
```sql title="Persones per departament, també els buits"
SELECT d.nom, COUNT(e.id) AS persones
FROM departaments d
LEFT JOIN empleats e ON e.departament_id = d.id
GROUP BY d.id, d.nom
ORDER BY persones DESC, d.nom;
```

<!-- sortida -->
```text title="Resultat: Recerca hi surt amb un zero"
   nom    | persones
----------+----------
 Sistemes |        3
 Vendes   |        3
 Suport   |        2
 Direcció |        1
 Recerca  |        0
(5 rows)
```

`COUNT(e.id)` dona 0 a Recerca; `COUNT(*)` donaria 1, perquè la fila hi és, plena de nuls.

**Els que no tenen parella** (antijunció): externa i `IS NULL`.

<!-- prova: pg ma -->
```sql title="Departaments sense ningú"
SELECT d.nom
FROM departaments d
LEFT JOIN empleats e ON e.departament_id = d.id
WHERE e.id IS NULL;
```

!!! warning "La condició, a l'`ON` o al `WHERE`?"
    Una condició sobre la taula de la dreta al `WHERE` elimina les files amb nuls i converteix l'externa en interna. Si vols conservar-les, posa-la
    a l'`ON`.

<!-- prova: pg ma -->
```sql title="Tiquets no tancats de cada persona de Vendes, encara que en tingui zero"
SELECT e.nom, COUNT(t.id) AS pendents
FROM empleats e
LEFT JOIN tiquets t ON t.empleat_id = e.id AND t.estat <> 'tancat'
WHERE e.departament_id = 3
GROUP BY e.id, e.nom
ORDER BY e.nom;
```

<!-- sortida -->
```text title="Resultat"
    nom     | pendents
------------+----------
 Clara Font |        0
 Joan Serra |        1
 Lluís Gil  |        1
(3 rows)
```

## 3. Autocomposició

La mateixa taula dues vegades, amb dos àlies que fan dos papers:

<!-- prova: pg ma -->
```sql title="Qui cobra més de tres quartes parts del que cobra el seu cap?"
SELECT e.nom, e.sou, c.nom AS cap, c.sou AS sou_cap
FROM empleats e
JOIN empleats c ON c.id = e.cap_id
WHERE e.sou > 0.75 * c.sou
ORDER BY e.nom;
```

<!-- sortida -->
```text title="Resultat"
     nom      |   sou   |    cap    | sou_cap
--------------+---------+-----------+---------
 Aisha Benali | 2600.00 | Anna Puig | 3100.00
 Núria Sala   | 2600.00 | Anna Puig | 3100.00
 Oriol Mas    | 1750.00 | Pere Vila | 2100.00
(3 rows)
```

## 4. Unió, intersecció i diferència

| Operador | Dona |
| --- | --- |
| `UNION` | Les files de les dues, sense repetits |
| `UNION ALL` | Totes, amb repetits; més ràpid |
| `INTERSECT` | Les que són a totes dues |
| `EXCEPT` | Les de la primera que no són a la segona |

<!-- prova: pg ma -->
```sql title="Usuaris que han entrat bé i també han fallat"
SELECT usuari FROM accessos WHERE resultat = 'ok'
INTERSECT
SELECT usuari FROM accessos WHERE resultat = 'error'
ORDER BY usuari;
```

<!-- sortida -->
```text title="Resultat"
   usuari
------------
 anna.puig
 clara.font
 joan.serra
(3 rows)
```

Les consultes han de tenir el mateix nombre de columnes i tipus compatibles.

## 5. Subconsultes

| Tipus | Torna | On va |
| --- | --- | --- |
| **Escalar** | Un sol valor | Amb `=`, `>` o al `SELECT` |
| **De llista** | Una columna | Amb `IN` |
| **Correlacionada** | Es calcula per a cada fila de fora | Amb `EXISTS` o una comparació |
| **De taula** | Files i columnes | Al `FROM` o en un `WITH` |

<!-- prova: pg ma -->
```sql title="Escalar: departaments amb un pressupost per sobre de la mitjana"
SELECT nom, pressupost
FROM departaments
WHERE pressupost > (SELECT AVG(pressupost) FROM departaments)
ORDER BY pressupost DESC;
```

<!-- sortida -->
```text title="Resultat (la mitjana és 49.000)"
   nom    | pressupost
----------+------------
 Direcció |   90000.00
 Sistemes |   60000.00
(2 rows)
```

<!-- prova: pg ma -->
```sql title="Correlacionada: qui té el sou més alt del seu departament"
SELECT e.nom, e.departament_id, e.sou
FROM empleats e
WHERE e.sou = (SELECT MAX(x.sou) FROM empleats x WHERE x.departament_id = e.departament_id)
ORDER BY e.departament_id;
```

<!-- sortida -->
```text title="Resultat"
    nom     | departament_id |   sou
------------+----------------+---------
 Marta Roca |              1 | 4200.00
 Anna Puig  |              2 | 3100.00
 Joan Serra |              3 | 2900.00
 Pere Vila  |              4 | 2100.00
(4 rows)
```

**`WITH`** posa nom als passos i es llegeix de dalt a baix:

<!-- prova: pg ma -->
```sql title="El mateix amb WITH"
WITH maxims AS (
    SELECT departament_id, MAX(sou) AS sou
    FROM empleats
    GROUP BY departament_id
)
SELECT e.nom, e.departament_id, e.sou
FROM empleats e
JOIN maxims m ON m.departament_id = e.departament_id AND m.sou = e.sou
ORDER BY e.departament_id;
```

### El parany de `NOT IN`

<!-- prova: pg ma -->
```sql title="Qui no és cap de ningú? Zero files"
SELECT nom FROM empleats
WHERE id NOT IN (SELECT cap_id FROM empleats);
```

La llista conté un `NULL` (la Marta no té cap), i «no és igual a un valor desconegut» no és mai cert. `NOT EXISTS` no té aquest problema:

<!-- prova: pg ma -->
```sql title="Correcte"
SELECT e.nom FROM empleats e
WHERE NOT EXISTS (SELECT 1 FROM empleats x WHERE x.cap_id = e.id)
ORDER BY e.nom;
```

<!-- sortida -->
```text title="Resultat"
     nom
--------------
 Aisha Benali
 Clara Font
 Iker Soto
 Lluís Gil
 Núria Sala
 Oriol Mas
(6 rows)
```

!!! note "Ampliació: funcions de finestra"
    `RANK() OVER (PARTITION BY departament_id ORDER BY sou DESC)` numera les files dins de cada grup sense perdre'n el detall. Vegeu la L5 de SQL
    segur.

## 6. Dues solucions, quina triem?

| Pregunta | Opcions | Tria habitual |
| --- | --- | --- |
| Tinc parella? | `IN`, `EXISTS`, `JOIN` | `EXISTS`: no repeteix files |
| No tinc parella? | `NOT EXISTS`, `LEFT JOIN … IS NULL`, `NOT IN` | `NOT EXISTS` |
| Necessito columnes de l'altra taula? | `JOIN` | `JOIN` |
| El màxim de cada grup | Correlacionada, `WITH`, finestra | La que s'entengui millor |

Compara-les en aquest ordre:

1. **És correcta?** Prova-la amb nuls, amb empats i amb grups buits.
2. **S'entén?** Algú altre l'haurà de mantenir.
3. **És ràpida?** Mira el pla, sense obsessionar-t'hi: amb deu files, tot és ràpid.

```sql
EXPLAIN SELECT nom FROM departaments d
WHERE NOT EXISTS (SELECT 1 FROM empleats e WHERE e.departament_id = d.id);
```

| Al pla de PostgreSQL | Vol dir |
| --- | --- |
| `Seq Scan` | Llegeix tota la taula |
| `Index Scan` | Va directe amb un índex |
| `Nested Loop`, `Hash Join`, `Merge Join` | Maneres d'unir dues taules |
| `rows=` | Files que **espera** trobar |

`EXPLAIN ANALYZE` a PostgreSQL **executa** l'ordre: no el facis servir amb un `DELETE`. Crear índexs és de 0377.

## 7. Files repetides que no esperaves

Un `JOIN` amb dues taules «filles» multiplica: una persona amb 2 equips i 3 tiquets surt 6 vegades, i qualsevol `SUM` o `COUNT` s'infla.

- Compta amb `COUNT(DISTINCT …)`, o millor, resumeix cada taula en un `WITH` i uneix els resums.
- No ho tapis amb un `SELECT DISTINCT`: primer entén d'on venen.

## 8. Comprovació

**Pt6:** cada pregunta de l'auditoria amb la consulta, el resultat i la interpretació; dues preguntes resoltes de dues maneres, amb la comparació de
resultats, claredat i pla; una prova amb dades afegides per tu (un nul, un empat) que demostra que la consulta aguanta; i el fitxer `.sql` executable.

## Autoavaluació

??? question "Una consulta amb `JOIN` torna 8 files i amb `LEFT JOIN`, 10. Què són les 2 de diferència?"
    Files de la taula de l'esquerra sense parella a la dreta.

??? question "Per què `LEFT JOIN … WHERE t.estat = 'obert'` fa desaparèixer les persones sense tiquets?"
    Perquè el seu `t.estat` és nul i no compleix la condició. Cal posar-la a l'`ON`.

??? question "Quan pot donar error `WHERE sou = (SELECT …)`?"
    Quan la subconsulta torna més d'una fila. Amb `=` n'ha de tornar una; si en poden ser més, `IN`.

??? question "`UNION` o `UNION ALL` per ajuntar els registres de dos servidors?"
    `UNION ALL`: vols tots els registres, i `UNION` n'eliminaria els idèntics.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 4d Realitza consultes sobre el contingut de diverses taules mitjançant composicions internes. | 1, 3 |
| 4e Realitza consultes sobre el contingut de diverses taules mitjançant composicions externes. | 2 |
| 4f Realitza consultes amb subconsultes. | 5 |
| 4g Valora els avantatges i inconvenients de les diferents opcions vàlides per dur a terme una consulta determinada. | 5–7 |
