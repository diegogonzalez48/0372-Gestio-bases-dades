# A9 · Còpies, importació i migració

<!-- base: empresa -->

> **RA6.** Executa tasques d'assegurament de la informació, analitzant-les i aplicant mecanismes de salvaguarda i transferència.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [7. Gestió de la seguretat de les dades](teoria/7-seguretat-dades.md).

!!! abstract "A9 · Còpies, importació i migració (13 h, setmanes 28–31)"
    - **Pt9** Còpia i restauració comprovada i cronometrada, importació d'un CSV amb errors, exportació sense dades de més i migració a MariaDB.
    - **Q9** Qüestionari de còpies i formats.
    - **Pe3** Prova del RA5 i del RA6 (setmana 31).

Més pràctica: ampliació [A3](https://diegogonzalez48.github.io/SQL-Segur/ampliacio/a3-copies/) i, per a qui vulgui més, el
[laboratori 3](https://diegogonzalez48.github.io/SQL-Segur/labs/lab3-rescat/) (tornar al segon anterior a un `DELETE`) de SQL segur. Les ordres
s'executen a la carpeta `SQL-Segur/exemples`.

## 1. De què ens protegim

| Fallada | Ens salva |
| --- | --- |
| Tall de llum | El **registre de transaccions**: el motor es recupera sol en engegar |
| Error humà (`DELETE` sense `WHERE`) | La còpia; el RAID i la rèplica **no**, perquè repeteixen l'error |
| Disc avariat | RAID, rèplica o còpia |
| Programari de segrest, incendi | Una còpia **fora** i que no es pugui modificar |

| Terme | Pregunta | Exemple |
| --- | --- | --- |
| **RPO** | Quanta feina puc perdre? | 24 h: n'hi ha prou amb una còpia cada nit |
| **RTO** | Quant puc estar aturat? | 2 h: la restauració ha de trigar menys |

## 2. Tipus de còpia

| | Lògica | Física |
| --- | --- | --- |
| Què desa | Les ordres o dades per refer la base | Els fitxers del servidor |
| Eines | `pg_dump`, `mariadb-dump` | `pg_basebackup`, `mariadb-backup` |
| Canviar de versió | Sí | No |
| Recuperar una sola taula | Fàcil | Cal restaurar-la a part |
| Bases molt grans | Lenta | Ràpida |

Una còpia pot ser **completa** o **incremental** (només els canvis des de l'anterior). Regla **3-2-1**: tres còpies, en dos suports, una fora (0378).

!!! danger "🔒 Seguretat: la còpia té les mateixes dades que la base"
    Xifra-la, limita qui la pot llegir i decideix quan s'esborra. Una còpia oblidada en un llapis USB és una filtració de dades.

## 3. Fer la còpia

=== "PostgreSQL"

    ```bash
    $ umask 077                                             # només tu podràs llegir els fitxers
    $ docker compose exec -T postgres pg_dump -U postgres -Fc empresa > empresa-$(date +%F).dump
    $ docker compose exec -T postgres pg_dumpall -U postgres --globals-only > rols-$(date +%F).sql
    ```

    `-Fc` és un format comprimit que permet triar què es restaura. `pg_dump` **no inclou els usuaris**: per això hi ha la segona ordre.

=== "MariaDB"

    ```bash
    $ umask 077
    $ docker compose exec -T mariadb sh -c \
        'mariadb-dump --single-transaction --routines --events -uroot -p"$(cat /run/secrets/clau_admin)" empresa' \
        > empresa-$(date +%F).sql
    ```

    `--single-transaction` fa una còpia coherent sense aturar ningú.

**Amb eina gràfica:** a pgAdmin, clic dret a la base → *Backup…*; a DBeaver, *Eines* → *Bolcar base de dades*. Fan servir els mateixos programes:
mira l'ordre que han executat.

## 4. Restaurar en un servidor net

Una còpia que no s'ha restaurat mai no se sap si serveix. Fes-ho en un **altre** servidor, no sobre l'original:

```bash
$ docker run -d --name net -e POSTGRES_PASSWORD="$(openssl rand -hex 16)" postgres:18
$ sleep 10; docker exec net createdb -U postgres empresa
$ time docker exec -i net pg_restore -U postgres -d empresa --no-owner --exit-on-error < empresa-2027-05-10.dump
```

Després, **compara**. Executa el mateix a l'original i al nou:

<!-- prova: pg ma -->
```sql title="comprova.sql"
SELECT 'departaments' AS taula, COUNT(*) AS files FROM departaments
UNION ALL SELECT 'empleats', COUNT(*) FROM empleats
UNION ALL SELECT 'equips',   COUNT(*) FROM equips
UNION ALL SELECT 'tiquets',  COUNT(*) FROM tiquets
UNION ALL SELECT 'accessos', COUNT(*) FROM accessos;
```

<!-- sortida -->
```text title="Resultat"
    taula     | files
--------------+-------
 departaments |     5
 empleats     |    10
 equips       |     8
 tiquets      |     9
 accessos     |    12
(5 rows)
```

- Compara també una suma (`SUM(sou)`) i la data del registre més nou.
- Prova que una regla continua activa: un correu o un usuari repetit s'ha de rebutjar.
- Apunta el temps: és el teu **RTO real**, no el que voldries.
- En acabar, `docker rm -f net`.

## 5. Exportar

| Format | Bo per a | Compte amb |
| --- | --- | --- |
| **CSV** | Fulls de càlcul, qualsevol eina | Separador, codificació, nuls i dates |
| **JSON** | Aplicacions i API | Ocupa més |
| **XML** | Intercanvis amb esquema definit (0373) | Encara més llarg |
| **SQL** | Un altre SGBD del mateix tipus | Les diferències entre motors |

```bash title="CSV des de psql"
$ docker compose exec -T postgres psql -U postgres empresa \
    -c "\copy (SELECT nom, tipus FROM equips ORDER BY id) TO STDOUT WITH (FORMAT csv, HEADER)" > equips.csv
```

<!-- prova: pg -->
```sql title="JSON (PostgreSQL)"
SELECT json_agg(e) FROM (SELECT nom, tipus FROM equips WHERE tipus = 'servidor' ORDER BY id) e;
```

<!-- sortida -->
```text title="Resultat"
                 json_agg
------------------------------------------
 [{"nom":"SRV-DC01","tipus":"servidor"}, +
  {"nom":"SRV-BD01","tipus":"servidor"}]
(1 row)
```

A MariaDB: `SELECT JSON_ARRAYAGG(JSON_OBJECT('nom', nom, 'tipus', tipus)) FROM equips;`

XML: `query_to_xml('SELECT …', true, false, '')` a PostgreSQL i `mariadb --xml -e 'SELECT …'` a MariaDB.

!!! danger "🔒 Seguretat: exporta el mínim"
    El proveïdor que repara portàtils necessita el número d'equip i l'avaria, no el nom, l'usuari ni el sou. Escriu les columnes una a una: un
    `SELECT *` d'avui enviarà també les columnes que algú hi afegeixi demà. I un codi en lloc d'un nom (**pseudonimització**) continua sent
    una dada personal si algú té la taula de correspondència.

## 6. Importar sense empassar-se els errors

Un fitxer de fora sempre porta sorpreses:

```text title="nous.csv"
nom;usuari;departament;sou;data_alta
Laia Bosch;laia.bosch;Vendes;2.050,00;01/02/2027
Pol Riera;pol.riera;Màrqueting;1900,00;15/02/2027
Anna Puig;anna.puig;Sistemes;2100,00;31/02/2027
```

Punt i coma, coma decimal, dates en format català, un departament que no existeix, un usuari repetit i un 31 de febrer. El mètode:

**1. Taula de pas, tot en text i sense regles.** Així hi entra tot i pots veure què falla.

<!-- prova: pg ma -->
```sql
CREATE TABLE pas_empleats (
    nom VARCHAR(200), usuari VARCHAR(200), departament VARCHAR(200), sou VARCHAR(200), data_alta VARCHAR(200)
);
```

**2. Carregar.**

=== "PostgreSQL"

    ```bash
    $ docker compose exec -T postgres psql -U postgres empresa \
        -c "\copy pas_empleats FROM STDIN WITH (FORMAT csv, DELIMITER ';', HEADER, ENCODING 'UTF8')" < nous.csv
    ```

=== "MariaDB"

    ```bash
    $ docker compose exec -T mariadb sh -c 'mariadb --local-infile=1 -uroot -p"$(cat /run/secrets/clau_admin)" empresa -e "
        LOAD DATA LOCAL INFILE \"/dev/stdin\" INTO TABLE pas_empleats
        CHARACTER SET utf8mb4 FIELDS TERMINATED BY \";\" IGNORE 1 LINES"' < nous.csv
    ```

<!-- prova: pg ma -->
```sql title="O a mà, per provar-ho"
INSERT INTO pas_empleats VALUES
    ('Laia Bosch', 'laia.bosch', 'Vendes',     '2.050,00', '01/02/2027'),
    ('Pol Riera',  'pol.riera',  'Màrqueting', '1900,00',  '15/02/2027'),
    ('Anna Puig',  'anna.puig',  'Sistemes',   '2100,00',  '31/02/2027');
```

**3. Buscar els errors** abans de tocar cap taula de debò:

<!-- prova: pg ma -->
```sql title="Informe d'errors"
SELECT p.usuari, 'departament desconegut' AS problema
FROM pas_empleats p LEFT JOIN departaments d ON d.nom = p.departament
WHERE d.id IS NULL
UNION ALL
SELECT p.usuari, 'usuari repetit'
FROM pas_empleats p JOIN empleats e ON e.usuari = p.usuari;
```

<!-- sortida -->
```text title="Resultat"
  usuari   |        problema
-----------+------------------------
 pol.riera | departament desconegut
 anna.puig | usuari repetit
(2 rows)
```

El 31 de febrer no surt en aquest informe. El descobriria la conversió: `TO_DATE` falla a PostgreSQL, i MariaDB rebutja la data en desar-la. Si
la fila no estigués ja descartada, aturaria tota la càrrega.

**4. Convertir i inserir** només el que és correcte, en una transacció:

<!-- prova: pg -->
```sql title="PostgreSQL"
BEGIN;
INSERT INTO empleats (id, nom, usuari, departament_id, sou, data_alta)
SELECT (SELECT MAX(id) FROM empleats) + ROW_NUMBER() OVER (ORDER BY p.usuari),
       p.nom, p.usuari, d.id,
       REPLACE(REPLACE(p.sou, '.', ''), ',', '.')::NUMERIC,
       TO_DATE(p.data_alta, 'DD/MM/YYYY')
FROM pas_empleats p
JOIN departaments d ON d.nom = p.departament
WHERE NOT EXISTS (SELECT 1 FROM empleats e WHERE e.usuari = p.usuari)
RETURNING id, nom, sou, data_alta;
COMMIT;
DROP TABLE pas_empleats;
```

<!-- sortida -->
```text title="Resultat"
 id |    nom     |   sou   | data_alta
----+------------+---------+------------
 11 | Laia Bosch | 2050.00 | 2027-02-01
(1 row)
```

A MariaDB canvien les conversions: `CAST(… AS DECIMAL(8,2))` i `STR_TO_DATE(p.data_alta, '%d/%m/%Y')`.

Les files rebutjades es retornen a qui va enviar el fitxer. No les «arreglis» endevinant.

## 7. Missatges d'error i registres

| Missatge | Què mirar |
| --- | --- |
| `invalid byte sequence for encoding "UTF8"` | El fitxer és en una altra codificació: `iconv -f WINDOWS-1252 -t UTF-8` |
| `extra data after last expected column` | Separador equivocat o massa columnes |
| `date/time field value out of range` | Format de data o data impossible |
| `violates foreign key constraint` | Ordre de càrrega o dada que falta |
| `role "xxx" does not exist` en restaurar | Falten els usuaris: `rols.sql` o `--no-owner` |
| `aborting because of server version mismatch` | `pg_dump` més antic que el servidor |

Llegeix-lo per parts: **gravetat**, **codi** (SQLSTATE), missatge, `DETAIL` (la dada) i `CONTEXT` (la línia del fitxer). El **primer** error sol ser
la causa dels altres.

```bash
$ docker compose logs --since 10m postgres
$ docker compose logs --since 10m mariadb
```

Els registres poden contenir dades personals: no els enganxis sencers en un fòrum ni en una IA.

## 8. Migrar de PostgreSQL a MariaDB

| PostgreSQL | MariaDB |
| --- | --- |
| `GENERATED … AS IDENTITY` | `AUTO_INCREMENT` |
| `TEXT` amb `UNIQUE` | `VARCHAR(n)` |
| `BOOLEAN` | `TINYINT(1)` |
| `TIMESTAMPTZ` | `TIMESTAMP` (es desa en UTC) |
| `JSONB` | `JSON` |
| `x::INTEGER`, `a || b` | `CAST(x AS INTEGER)`, `CONCAT(a, b)` |
| `REAL` (4 octets) | `FLOAT`; compte, a MariaDB `REAL` en són 8 |

Una còpia de `pg_dump` **no** es carrega directament a MariaDB. El camí segur:

1. **Estructura**: adapta el guió de creació ([A4](a4-ddl.md)) i executa'l a la base nova. `esquema.sql` ja serveix per als dos.
2. **Dades**: una taula cada vegada, en l'ordre de les claus foranes. El nul viatja com a `\N`:

    ```bash title="migra.sh"
    #!/bin/bash
    set -Eeuo pipefail
    for taula in departaments empleats equips tiquets accessos; do
      docker compose exec -T postgres psql -U postgres empresa -qc \
        "\copy (SELECT * FROM $taula ORDER BY id) TO STDOUT WITH (FORMAT csv, NULL '\N')" |
      docker compose exec -T -e taula="$taula" mariadb sh -c \
        'mariadb --local-infile=1 -uroot -p"$(cat /run/secrets/clau_admin)" nova -e "
           LOAD DATA LOCAL INFILE \"/dev/stdin\" INTO TABLE $taula CHARACTER SET utf8mb4
           FIELDS TERMINATED BY \",\" OPTIONALLY ENCLOSED BY \"\\\"\"; SHOW WARNINGS"'
    done
    ```

3. **Seqüències**: si hi ha identitats, el comptador ha de quedar per sobre del màxim: `ALTER TABLE t AUTO_INCREMENT = 101;`
4. **Recompte**: `comprova.sql` a les dues bases, més una suma i un text amb accents.
5. **Aplicació**: prova les consultes; les diferències de l'[A5](a5-consultes.md) (majúscules, `||`) hi surten ara.

!!! warning "`LOAD DATA LOCAL` avisa, no s'atura"
    Un valor que no hi cap es retalla i només surt un avís. Per això el guió acaba amb `SHOW WARNINGS` i cal comparar els totals.

## 9. Llegir la documentació en anglès

| Terme | Vol dir |
| --- | --- |
| *dump* | Bolcat, còpia lògica |
| *point-in-time recovery* | Tornar a un moment concret |
| *consistent snapshot* | Imatge coherent de les dades |
| *trailing data*, *delimiter*, *quoted* | Dades de més al final, separador, entre cometes |

## 10. Comprovació

**Pt9:** pla de còpia d'una pàgina (què, quan, on, qui, RPO i RTO); còpia i restauració en un servidor net amb el temps i els recomptes; informe d'errors
d'un CSV i les files acceptades; exportació per a un proveïdor amb la justificació de cada columna; guió de migració amb la comparació final; tres
missatges d'error que has tingut, amb la causa; i un resum en anglès de 5–8 línies de la documentació de `pg_dump` o `mariadb-dump`.

## Autoavaluació

??? question "Tens rèplica i RAID. Encara cal la còpia?"
    Sí. Un `DELETE` equivocat es replica a l'instant i el RAID el desa fidelment als dos discos.

??? question "La còpia es fa cada nit i la base cau a les 17 h. Què es perd?"
    Tot el que s'ha fet des de la nit. Si això no és acceptable, el RPO demana còpies més freqüents o arxivar el registre.

??? question "Per què s'importa primer a una taula de text?"
    Perquè hi entrin totes les files i es puguin revisar amb consultes, en lloc d'aturar-se a la primera que falla.

??? question "Has restaurat i els recomptes coincideixen. És suficient?"
    No del tot: comprova també sumes, la data més nova, els accents, les regles i que l'aplicació hi entra amb el seu usuari.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 6a Identifica eines gràfiques i en línia d'ordres per a l'administració de còpies de seguretat. | 2, 3 |
| 6b Realitza còpies de seguretat. | 3 |
| 6c* Restaura còpies de seguretat en un servidor net i comprova que les dades són completes. | 4 |
| 6d Identifica eines per importar i exportar dades. | 5, 6 |
| 6e* Exporta dades a diferents formats, limitant les dades personals a les imprescindibles. | 5 |
| 6f Importa dades amb diferents formats. | 6 |
| 6g Interpreta correctament la informació donada pels missatges d'error i els fitxers de registre. | 7 |
| 6h Transfereix informació entre sistemes gestors. | 8 |
| 6i* Interpreta documentació professional en llengua anglesa. | 9 |
