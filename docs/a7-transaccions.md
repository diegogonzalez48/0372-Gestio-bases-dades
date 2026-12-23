# A7 · Edició, transaccions i bloquejos

<!-- base: empresa -->

> **RA5.** Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [5. Edició de les dades](teoria/5-edicio.md).

!!! abstract "A7 · Edició, transaccions i bloquejos (12 h, setmanes 23–25)"
    - **Pt7** Un canvi massiu fet amb seguretat i un cas de dues sessions que es bloquegen.
    - **Q7** Qüestionari d'edició i transaccions. La prova **Pe3** (setmana 31) també avalua el RA5.

Més pràctica: lliçó [L7](https://diegogonzalez48.github.io/SQL-Segur/l07-transaccions/) de SQL segur.

## 1. Editar amb eina gràfica o amb SQL

A la graella de DBeaver o de pgAdmin pots canviar una casella com en un full de càlcul. És còmode per a una dada i perillós per a moltes:

| Risc | Com l'evites |
| --- | --- |
| **Confirmació automàtica** (*auto-commit*): el canvi és definitiu a l'instant | DBeaver: canvia el mode a *Manual* a la barra de transaccions |
| No queda constància del que has fet | Fes-ho amb un guió |
| T'equivoques de servidor | Dona un color a la connexió de producció |

## 2. `INSERT`, `UPDATE` i `DELETE`

<!-- prova: pg ma -->
```sql title="Afegir, canviar i esborrar"
INSERT INTO equips (id, nom, tipus, empleat_id) VALUES
    (9,  'PT-009', 'portatil', 10),
    (10, 'PT-010', 'portatil', NULL);

UPDATE equips SET empleat_id = 7 WHERE id = 10;

DELETE FROM equips WHERE id = 9;
```

- Escriu **sempre els noms de les columnes** a l'`INSERT`: si algú afegeix una columna a la taula, el guió continua funcionant.
- `UPDATE` i `DELETE` **sense `WHERE` afecten tota la taula**.

A PostgreSQL, `RETURNING` ensenya què s'ha tocat:

<!-- prova: pg -->
```sql title="PostgreSQL"
UPDATE equips SET empleat_id = NULL WHERE nom = 'PT-010' RETURNING id, nom, empleat_id;
```

<!-- sortida -->
```text title="Resultat"
 id |  nom   | empleat_id
----+--------+------------
 10 | PT-010 |
(1 row)
```

MariaDB té `RETURNING` a `INSERT` i `DELETE`, però no a `UPDATE`.

| | `DELETE` | `TRUNCATE` | `DROP TABLE` |
| --- | --- | --- | --- |
| Esborra | Les files del `WHERE` | Totes les files | Les files i l'estructura |
| Es pot desfer amb `ROLLBACK` | Sí | PostgreSQL sí, MariaDB no | PostgreSQL sí, MariaDB no |

## 3. Editar a partir d'una consulta

<!-- prova: pg ma -->
```sql title="Arxivar els tiquets tancats"
CREATE TABLE tiquets_arxiu (
    id         INTEGER PRIMARY KEY,
    empleat_id INTEGER NOT NULL,
    assumpte   VARCHAR(80) NOT NULL,
    tancat_el  TIMESTAMP NULL
);

INSERT INTO tiquets_arxiu (id, empleat_id, assumpte, tancat_el)
SELECT id, empleat_id, assumpte, tancat_el
FROM tiquets
WHERE estat = 'tancat';
```

<!-- prova: pg ma -->
```sql title="Pujar la prioritat dels tiquets pendents de Vendes"
UPDATE tiquets
SET prioritat = prioritat + 1
WHERE estat <> 'tancat'
  AND prioritat < 5
  AND empleat_id IN (SELECT id FROM empleats WHERE departament_id = 3);
```

**Inserir o actualitzar** si ja existeix:

=== "PostgreSQL"

    <!-- prova: pg -->
    ```sql
    INSERT INTO departaments (id, nom, pressupost) VALUES (5, 'Recerca', 25000)
    ON CONFLICT (id) DO UPDATE SET pressupost = EXCLUDED.pressupost;
    ```

=== "MariaDB"

    <!-- prova: ma -->
    ```sql
    INSERT INTO departaments (id, nom, pressupost) VALUES (5, 'Recerca', 25000)
    ON DUPLICATE KEY UPDATE pressupost = VALUES(pressupost);
    ```

## 4. Transaccions

Una **transacció** és un grup d'ordres que s'aplica **sencer o gens**.

| Propietat | Vol dir |
| --- | --- |
| **A** · atomicitat | Tot o res |
| **C** · consistència | En acabar es compleixen totes les regles |
| **I** · aïllament | Les altres sessions no veuen canvis a mitges |
| **D** · durabilitat | Després del `COMMIT`, ni un tall de llum ho perd |

### El ritual abans d'un canvi massiu

<!-- prova: pg ma -->
```sql title="Apujar un 3 % els sous de Suport"
BEGIN;
SELECT COUNT(*) FROM empleats WHERE departament_id = 4;                 -- 1. quantes files en tocaré?
UPDATE empleats SET sou = ROUND(sou * 1.03, 2) WHERE departament_id = 4; -- 2. el mateix WHERE
SELECT nom, sou FROM empleats WHERE departament_id = 4 ORDER BY id;     -- 3. ha quedat bé?
COMMIT;                                                                 -- 4. o ROLLBACK
```

Si l'`UPDATE` diu un nombre de files diferent del pas 1, `ROLLBACK` i a pensar.

### Desfer només una part

<!-- prova: pg ma -->
```sql title="SAVEPOINT"
BEGIN;
UPDATE departaments SET pressupost = pressupost - 5000 WHERE nom = 'Direcció';
SAVEPOINT repartiment;
UPDATE departaments SET pressupost = pressupost + 5000 WHERE nom = 'Vendes';
ROLLBACK TO SAVEPOINT repartiment;                                       -- no era Vendes
UPDATE departaments SET pressupost = pressupost + 5000 WHERE nom = 'Suport';
COMMIT;
SELECT nom, pressupost FROM departaments ORDER BY id;
```

<!-- sortida -->
```text title="Resultat"
   nom    | pressupost
----------+------------
 Direcció |   85000.00
 Sistemes |   60000.00
 Vendes   |   45000.00
 Suport   |   35000.00
 Recerca  |   25000.00
(5 rows)
```

| | PostgreSQL | MariaDB |
| --- | --- | --- |
| Si una ordre falla dins de la transacció | Tota queda avortada: només accepta `ROLLBACK` | Es desfà l'ordre i pots continuar |
| `CREATE`, `ALTER`, `DROP` dins d'una transacció | Es poden desfer | **Confirmen** la transacció automàticament |

!!! danger "🔒 Seguretat: un `DELETE` sense `WHERE`"
    - **Encara no hi ha `COMMIT`**: `ROLLBACK`, i no ha passat res.
    - **Ja està confirmat**: només el pots recuperar d'una còpia ([A9](a9-copies.md)). Atura l'aplicació i apunta l'hora exacta.
    - Frens: `mariadb --safe-updates`, i a `psql`, `\set AUTOCOMMIT off`.

## 5. Dues sessions alhora

### Què pot anar malament

| Problema | Què passa |
| --- | --- |
| Lectura bruta | Llegeixes un canvi que l'altra sessió després desfà |
| Lectura no repetible | Llegeixes dues vegades la mateixa fila i ha canviat |
| Lectura fantasma | Repeteixes una consulta i hi ha files noves |
| **Actualització perduda** | Tots dos llegiu 100, hi sumeu 10 i deseu 110 |

### Nivells d'aïllament

| Nivell | PostgreSQL | MariaDB (InnoDB) |
| --- | --- | --- |
| `READ UNCOMMITTED` | Es comporta com el següent | Permet lectures brutes |
| `READ COMMITTED` | **Per defecte** | Disponible |
| `REPEATABLE READ` | Disponible | **Per defecte** |
| `SERIALIZABLE` | El més estricte; pot demanar que repeteixis la transacció | El més estricte; bloqueja més |

Els dos motors fan servir **control multiversió** (MVCC): qui llegeix veu una versió anterior de la fila i **no espera** qui escriu. Dues
sessions que **escriuen la mateixa fila** sí que s'esperen.

### Polítiques de bloqueig

| Política | Com | Quan |
| --- | --- | --- |
| **Pessimista** | `SELECT … FOR UPDATE`: em reservo la fila | Hi ha molts xocs (places, estoc) |
| **Optimista** | No bloquejo; en desar comprovo que ningú no l'ha canviat | Pocs xocs, formularis web |

```sql title="Optimista: només desa si encara val el que he llegit"
UPDATE departaments SET pressupost = 47000 WHERE id = 3 AND pressupost = 45000;
-- 0 files: algú s'hi ha avançat; torna a llegir
```

### Provoca un bloqueig

Obre dues sessions i segueix l'ordre:

| Pas | Sessió A | Sessió B |
| --- | --- | --- |
| 1 | `BEGIN;` | `BEGIN;` |
| 2 | `UPDATE departaments SET pressupost = 1 WHERE id = 1;` | |
| 3 | | `UPDATE departaments SET pressupost = 2 WHERE id = 2;` |
| 4 | `UPDATE departaments SET pressupost = 1 WHERE id = 2;` → **espera** B | |
| 5 | | `UPDATE departaments SET pressupost = 2 WHERE id = 1;` → **interbloqueig** |

Cadascuna té el que l'altra vol. El motor ho detecta i en cancel·la una:

=== "PostgreSQL"

    ```text
    ERROR:  deadlock detected
    ```

=== "MariaDB"

    ```text
    ERROR 1213 (40001): Deadlock found when trying to get lock; try restarting transaction
    ```

**Com s'evita:** toca les files sempre en el mateix ordre, fes transaccions curtes i prepara't per repetir la que el motor cancel·li.

Per veure qui espera qui:

=== "PostgreSQL"

    <!-- prova: pg -->
    ```sql
    SELECT pid, pg_blocking_pids(pid) AS l_atura, state, query
    FROM pg_stat_activity
    WHERE cardinality(pg_blocking_pids(pid)) > 0;
    ```

=== "MariaDB"

    <!-- prova: ma -->
    ```sql
    SELECT * FROM information_schema.INNODB_LOCK_WAITS;
    ```

## 6. Mantenir la integritat

- Les regles, a la base de dades (claus, `CHECK`): així valen per a qualsevol aplicació ([A4](a4-ddl.md)).
- Els canvis que van junts, en **una** transacció.
- Els càlculs, dins de l'ordre: `SET pressupost = pressupost - 5000`, no llegir, calcular fora i desar.
- Una còpia abans d'un canvi gros, i comprovar els totals abans i després.

## 7. Comprovació

**Pt7:** guió del canvi massiu amb el ritual i els recomptes; prova d'una anul·lació total i d'una de parcial; taula de passos amb les captures de les dues
sessions, on es vegi l'espera, la consulta que mostra qui bloqueja qui i l'interbloqueig; explicació de quina sessió ha cancel·lat el motor i com
ho evitaries; el mateix experiment a l'altre motor i les diferències.

## Autoavaluació

??? question "La sessió A ha fet un `UPDATE` sense `COMMIT`. Què veu B si consulta la fila?"
    El valor antic, sense esperar. Si B la vol modificar, llavors sí que espera.

??? question "Fas `BEGIN`, un `DELETE` i tanques el portàtil sense `COMMIT`. Què passa amb les files?"
    Quan el servidor detecta que la connexió s'ha perdut, desfà la transacció. Mentrestant, les files poden quedar bloquejades.

??? question "Per què `SELECT` i després `UPDATE` amb el valor calculat a l'aplicació és perillós?"
    Entremig, una altra sessió pot haver canviat el valor, i el teu desat l'esborraria: actualització perduda.

??? question "A MariaDB fas `BEGIN`, un `DELETE`, un `CREATE TABLE` i `ROLLBACK`. Es recuperen les files?"
    No. El `CREATE TABLE` ha confirmat la transacció, amb el `DELETE` inclòs.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 5a Identifica les eines i les sentències per modificar el contingut de la base de dades. | 1, 2 |
| 5b Insereix, esborra i actualitza dades a les taules. | 2 |
| 5c Insereix a una taula dades com a resultat de l'execució d'una consulta. | 3 |
| 5d Adopta mesures per mantenir la integritat i consistència de la informació. | 4, 6 |
| 5f Reconeix el funcionament de les transaccions. | 4 |
| 5g Anul·la parcialment o totalment els canvis produïts per una transacció. | 4 |
| 5h Identifica els efectes de les diferents polítiques de bloqueig de registres. | 5 |
