# A4 · Disseny físic amb DDL

> **RA3.** Realitza el disseny físic de bases de dades utilitzant assistents, eines gràfiques i el llenguatge de definició de dades.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [3. Disseny físic de bases de dades](teoria/3-disseny-fisic.md).

!!! abstract "A4 · Disseny físic amb DDL (16 h, setmanes 11–14)"
    - **Pt4** Guió que crea la teva base de zero, joc de proves amb dades que s'han de rebutjar i diccionari de dades.
    - **Q4** Qüestionari de tipus i restriccions. La prova **Pe2** (setmana 22) també avalua el RA3.

Continua l'exemple de la formació interna de l'[A3](a3-relacional.md). Les ordres funcionen als dos motors si no s'indica el contrari.

## 1. On viuen les dades

| | PostgreSQL | MariaDB |
| --- | --- | --- |
| Servidor | Un *cluster* amb diverses bases | Una instància amb diverses bases |
| Dins de la base | **Esquemes** (per defecte, `public`) | *Schema* i *database* són el mateix |
| Al disc | Un o més fitxers per taula, en pàgines de 8 KiB | InnoDB: un fitxer `.ibd` per taula, en pàgines de 16 KiB |
| Triar on es desa | Espai de taules (`TABLESPACE`) | Motor (`ENGINE=InnoDB`) i directori |

=== "PostgreSQL"

    ```sql
    CREATE DATABASE formacio ENCODING 'UTF8' TEMPLATE template0;
    ```

=== "MariaDB"

    ```sql
    CREATE DATABASE formacio CHARACTER SET utf8mb4 COLLATE utf8mb4_uca1400_as_ci;
    ```

El **joc de caràcters** decideix quines lletres es poden desar (sempre UTF-8). L'**ordenació** (*collation*) decideix com s'ordenen i si
`Núria` i `nuria` són iguals.

## 2. Triar el tipus

| Dada | Tipus | Evita |
| --- | --- | --- |
| Identificador | `INTEGER` o `BIGINT`, amb identitat | Text |
| Diners | `NUMERIC(10,2)` | `FLOAT`: no és exacte |
| Text curt o llarg | `VARCHAR(n)`, `TEXT` | `CHAR(n)`, excepte en codis de mida fixa |
| Data | `DATE` | `VARCHAR` amb `'12/01/2027'` |
| Moment | `TIMESTAMPTZ` (PostgreSQL), `TIMESTAMP` (MariaDB) | Hora sense saber la zona |
| Sí o no | `BOOLEAN` (a MariaDB és `TINYINT(1)`) | `'S'` / `'N'` |
| Telèfon, codi postal | `VARCHAR` | Enter: perd el zero de `08001` |
| Estructura variable | `JSONB` (PostgreSQL), `JSON` (MariaDB) | JSON per a dades que sí que tenen columnes clares |

Per què els diners no van en coma flotant:

<!-- prova: pg -->
```sql title="PostgreSQL"
SELECT 0.1::float8 + 0.2::float8 AS flotant, 0.1::numeric + 0.2::numeric AS exacte;
```

<!-- sortida -->
```text title="Sortida"
       flotant       | exacte
---------------------+--------
 0.30000000000000004 |    0.3
(1 row)
```

Per numerar files automàticament:

=== "PostgreSQL"

    ```sql
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY
    ```

=== "MariaDB"

    ```sql
    id INTEGER AUTO_INCREMENT PRIMARY KEY
    ```

## 3. Crear les taules

L'ordre importa: primer les taules a les quals apunten les altres.

<!-- prova: pg ma -->
```sql title="01-crea.sql"
CREATE TABLE persones (
    id        INTEGER      PRIMARY KEY,
    nom       VARCHAR(60)  NOT NULL,
    correu    VARCHAR(100) NOT NULL UNIQUE,
    tutor_id  INTEGER,                                   -- NULL: no en té
    CONSTRAINT persones_tutor_fk FOREIGN KEY (tutor_id)
        REFERENCES persones (id) ON DELETE SET NULL
);

CREATE TABLE cursos (
    codi   CHAR(5)     PRIMARY KEY,
    titol  VARCHAR(80) NOT NULL,
    hores  INTEGER     NOT NULL,
    CONSTRAINT cursos_hores_ck CHECK (hores BETWEEN 1 AND 300)
);

CREATE TABLE edicions (
    curs_codi  CHAR(5) NOT NULL,
    num        INTEGER NOT NULL,
    inici      DATE    NOT NULL,
    fi         DATE    NOT NULL,
    places     INTEGER NOT NULL DEFAULT 15,
    CONSTRAINT edicions_pk PRIMARY KEY (curs_codi, num),
    CONSTRAINT edicions_curs_fk FOREIGN KEY (curs_codi) REFERENCES cursos (codi),
    CONSTRAINT edicions_dates_ck CHECK (fi >= inici),
    CONSTRAINT edicions_places_ck CHECK (places > 0)
);

CREATE TABLE inscripcions (
    persona_id  INTEGER NOT NULL,
    curs_codi   CHAR(5) NOT NULL,
    edicio_num  INTEGER NOT NULL,
    data_alta   DATE    NOT NULL DEFAULT (CURRENT_DATE),
    nota        NUMERIC(4,2),                            -- NULL: encara no avaluada
    CONSTRAINT inscripcions_pk PRIMARY KEY (persona_id, curs_codi, edicio_num),
    CONSTRAINT inscripcions_persona_fk FOREIGN KEY (persona_id)
        REFERENCES persones (id) ON DELETE CASCADE,
    CONSTRAINT inscripcions_edicio_fk FOREIGN KEY (curs_codi, edicio_num)
        REFERENCES edicions (curs_codi, num),
    CONSTRAINT inscripcions_nota_ck CHECK (nota BETWEEN 0 AND 10)
);
```

| Restricció | Garanteix |
| --- | --- |
| `PRIMARY KEY` | Únic i no nul |
| `FOREIGN KEY` | La fila apuntada existeix |
| `UNIQUE` | No es repeteix (els nuls sí que es poden repetir) |
| `NOT NULL` | És obligatori |
| `CHECK` | Compleix una condició **dins de la fila** |
| `DEFAULT` | Valor si no se'n dona cap (no és una restricció) |

!!! tip "Posa nom a les restriccions"
    `edicions_dates_ck` al missatge d'error diu què ha passat. `edicions_check1`, no.

## 4. Provar que les regles funcionen

Primer, dades correctes:

<!-- prova: pg ma -->
```sql title="02-dades.sql"
INSERT INTO persones (id, nom, correu, tutor_id) VALUES
    (1, 'Anna Puig',  'anna.puig@empresa.lab',  NULL),
    (2, 'Clara Font', 'clara.font@empresa.lab', 1),
    (3, 'Iker Soto',  'iker.soto@empresa.lab',  1);
INSERT INTO cursos VALUES ('LNX01', 'Linux bàsic', 20), ('SQL01', 'SQL inicial', 30);
INSERT INTO edicions VALUES ('LNX01', 1, '2027-01-12', '2027-01-29', 12), ('SQL01', 1, '2027-02-03', '2027-03-05', 10);
INSERT INTO inscripcions (persona_id, curs_codi, edicio_num, nota) VALUES (2, 'LNX01', 1, 8.5), (3, 'LNX01', 1, NULL);
```

Després, dades que **han de fallar**. Una regla que no has provat no saps si hi és.

<!-- prova: pg falla=23505 ma falla=1062 -->
```sql title="Correu repetit"
INSERT INTO persones VALUES (4, 'Una altra Clara', 'clara.font@empresa.lab', NULL);
```

<!-- prova: pg falla=23503 ma falla=1452 -->
```sql title="Edició d'un curs que no existeix"
INSERT INTO edicions VALUES ('XXX99', 1, '2027-01-12', '2027-01-29', 12);
```

<!-- prova: pg falla=23514 ma falla=4025 -->
```sql title="Acaba abans de començar"
INSERT INTO edicions VALUES ('LNX01', 2, '2027-05-20', '2027-05-01', 12);
```

<!-- prova: pg falla=23502 ma falla=1048 -->
```sql title="Curs sense títol"
INSERT INTO cursos VALUES ('NET01', NULL, 10);
```

<!-- prova: pg falla=22001 ma falla=1406 -->
```sql title="Codi massa llarg"
INSERT INTO cursos VALUES ('LINUX-01', 'Linux avançat', 40);
```

<!-- prova: pg falla=23503 ma falla=1451 -->
```sql title="Esborrar un curs que té edicions"
DELETE FROM cursos WHERE codi = 'LNX01';
```

| Què s'ha intentat | PostgreSQL (SQLSTATE) | MariaDB (codi) |
| --- | --- | --- |
| Valor repetit | 23505 | 1062 |
| Clau forana sense mare | 23503 | 1452 |
| `CHECK` incomplert | 23514 | 4025 |
| Nul on no toca | 23502 | 1048 |
| Text massa llarg | 22001 | 1406 |
| Esborrar una mare amb filles | 23503 | 1451 |

## 5. Canviar una taula que ja té dades

Una columna obligatòria nova no té valor per a les files que ja hi són:

<!-- prova: pg falla=23502 -->
```sql title="PostgreSQL ho rebutja"
ALTER TABLE cursos ADD COLUMN modalitat VARCHAR(12) NOT NULL;
```

MariaDB, en canvi, ho accepta i hi posa una cadena buida: una dada falsa que ningú ha escrit. Fes-ho en tres passos:

=== "PostgreSQL"

    <!-- prova: pg -->
    ```sql title="03-modalitat.sql"
    ALTER TABLE cursos ADD COLUMN modalitat VARCHAR(12);
    UPDATE cursos SET modalitat = 'presencial';
    ALTER TABLE cursos ALTER COLUMN modalitat SET NOT NULL;
    ```

=== "MariaDB"

    <!-- prova: ma -->
    ```sql title="03-modalitat.sql"
    ALTER TABLE cursos ADD COLUMN modalitat VARCHAR(12);
    UPDATE cursos SET modalitat = 'presencial';
    ALTER TABLE cursos MODIFY modalitat VARCHAR(12) NOT NULL;
    ```

- **Guions numerats** (`01-crea.sql`, `02-dades.sql`, `03-modalitat.sql`) desats a Git: qualsevol pot refer la base en el mateix ordre.
- No canviïs un guió que ja s'ha executat en un altre servidor: fes-ne un de nou.
- `DROP TABLE` esborra l'estructura i les dades. A PostgreSQL es pot desfer dins d'una transacció; a MariaDB, no.

## 6. Amb eina gràfica

1. A DBeaver, clic dret a *Taules* → *Crear una taula nova*. Afegeix-hi columnes i restriccions.
2. **Abans de desar**, obre la previsualització de l'SQL i llegeix-la. Tens `NOT NULL` on toca? Quins noms ha posat a les restriccions?
3. Copia l'SQL al teu guió: si no, el canvi només existeix al teu servidor.
4. Obre el **diagrama ER** de la base i compara'l amb el de l'A3. Si falta una línia, falta una clau forana.

pgAdmin fa el mateix: la pestanya *SQL* de cada diàleg i l'eina *ERD*.

## 7. Diccionari de dades

El motor ja en té un. `information_schema` és estàndard i funciona als dos:

<!-- prova: pg ma -->
```sql title="Columnes d'una taula"
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'inscripcions'
ORDER BY ordinal_position;
```

<!-- sortida -->
```text title="Sortida a PostgreSQL"
 column_name | data_type | is_nullable
-------------+-----------+-------------
 persona_id  | integer   | NO
 curs_codi   | character | NO
 edicio_num  | integer   | NO
 data_alta   | date      | NO
 nota        | numeric   | YES
(5 rows)
```

El que el motor no sap és **què vol dir** cada columna. Escriu-ho al costat de les dades:

=== "PostgreSQL"

    <!-- prova: pg -->
    ```sql
    COMMENT ON COLUMN inscripcions.nota IS 'De 0 a 10. NULL: encara no avaluada';
    ```

    Es veu amb `\d+ inscripcions`.

=== "MariaDB"

    <!-- prova: ma -->
    ```sql
    ALTER TABLE inscripcions MODIFY nota NUMERIC(4,2) COMMENT 'De 0 a 10. NULL: encara no avaluada';
    ```

    Es veu amb `SHOW FULL COLUMNS FROM inscripcions`.

El document del diccionari afegeix a cada columna: significat, exemple, origen de la dada i **si és una dada personal**.

## 8. Llegir la documentació en anglès

| Terme | Vol dir |
| --- | --- |
| *constraint violation* | S'ha incomplert una restricció |
| *referenced / referencing table* | Taula apuntada / que apunta |
| *defaults to* | Per defecte és |
| *deprecated* | Encara funciona, però desapareixerà |
| *implementation-defined* | Depèn del motor: comprova-ho |

A la documentació de `CREATE TABLE`, els claudàtors `[ ]` són opcionals, les claus `{ a | b }` demanen triar i `...` es pot repetir.

## 9. Comprovació

**Pt4:** guions numerats que creen la base de zero sense errors als dos motors (executa'ls dues vegades en bases buides); una prova de rebuig
per a **cada** restricció, amb el codi d'error; la mateixa taula feta amb assistent i les diferències trobades a l'SQL; un canvi en una taula
amb dades; diccionari de dades; i un resum en anglès de 5–8 línies de la pàgina de documentació d'un tipus de dada.

## Autoavaluació

??? question "Per què un codi postal no ha de ser un enter?"
    Perquè no s'hi fan càlculs i es perdria el zero inicial: `08001` quedaria `8001`.

??? question "`CHECK (nota BETWEEN 0 AND 10)` i s'insereix una nota nul·la. Què passa?"
    S'accepta. Un `CHECK` només rebutja si la condició és **falsa**, i amb un nul és desconeguda. Si ha de ser obligatòria, cal `NOT NULL`.

??? question "Pot un `CHECK` comprovar que no hi hagi més inscrits que places?"
    No: un `CHECK` només mira la fila que entra. Cal una transacció amb bloqueig o un disparador.

??? question "Has creat una taula amb DBeaver i a l'ordinador del company no hi és. Per què?"
    El canvi només s'ha fet al teu servidor. L'SQL havia d'anar al guió compartit.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 3a Defineix les estructures físiques d'emmagatzematge. | 1 |
| 3b Crea taules. | 3 |
| 3c Selecciona el tipus de dades adequat. | 2 |
| 3d Defineix els camps clau a les taules. | 3 |
| 3e Implanta totes les restriccions reflectides en el disseny lògic. | 3 |
| 3f* Verifica mitjançant un conjunt de dades de prova que la implementació s'ajusta al model, incloent-hi dades que han de ser rebutjades. | 4 |
| 3g Utilitza assistents i eines gràfiques. | 6 |
| 3h Utilitza el llenguatge de definició de dades. | 1, 3, 5 |
| 3i Defineix i documenta el diccionari de dades. | 7 |
| 3j* Interpreta documentació professional en llengua anglesa. | 8 |
