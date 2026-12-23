# 3. Disseny físic de bases de dades

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA3.** Realitza el disseny físic de bases de dades utilitzant assistents, eines gràfiques i el llenguatge de definició de dades.

    Criteris d'avaluació: 3.1 estructures físiques d'emmagatzematge · 3.2 taules · 3.3 tipus de dades · 3.4 camps clau · 3.5 restriccions · 3.6 verificació amb
    dades de prova · 3.7 assistents i eines gràfiques · 3.8 llenguatge de definició de dades · 3.9 diccionari de dades.

    A la pràctica: [Guia del laboratori · A4](../a4-ddl.md).

## 3.1 Eines gràfiques proporcionades pel sistema gestor per la implementació de les bases de dades

### Quines hi ha

| SGBD | Eina pròpia | Línia d'ordres |
| --- | --- | --- |
| PostgreSQL | pgAdmin | `psql` |
| MariaDB | HeidiSQL (inclosa a l'instal·lador de Windows) | `mariadb` |
| MySQL | MySQL Workbench | `mysql`, `mysqlsh` |
| SQL Server | SQL Server Management Studio | `sqlcmd` |
| Oracle | SQL Developer | `sqlplus`, `sql` |
| Diversos | DBeaver, DataGrip, Adminer, phpMyAdmin (MySQL i MariaDB) | — |

### Què ofereixen

- **Explorador d'objectes**: arbre de servidors, bases, esquemes, taules i columnes.
- **Assistents** per crear objectes amb formularis.
- **Editor d'SQL** amb compleció i resultats en graella.
- **Diagrames** a partir de les taules (enginyeria inversa).
- **Comparadors** d'esquemes entre dos servidors.
- Còpies, importació i exportació.

### Avantatges i límits

| | Eina gràfica | Guió DDL |
| --- | --- | --- |
| Aprendre i explorar | Molt còmoda | Cal conèixer l'SQL |
| Repetir en un altre servidor | S'ha de tornar a fer a mà | S'executa el mateix fitxer |
| Revisar i saber qui ha canviat què | Difícil | Es desa al control de versions |
| Automatitzar | No | Sí |
| Errors | Un clic de més no deixa rastre | El guió queda escrit |

El bon ús combina les dues coses: l'assistent proposa, la persona **revisa l'SQL generat** i el desa al guió.

## 3.2 El llenguatge de definició de dades

### Les ordres

El **DDL** (*Data Definition Language*) crea, modifica i elimina objectes:

| Ordre | Funció |
| --- | --- |
| `CREATE` | Crea un objecte |
| `ALTER` | En modifica la definició |
| `DROP` | L'elimina, amb tot el que conté |
| `TRUNCATE` | Buida una taula i en conserva l'estructura |
| `COMMENT` | Hi afegeix una descripció (no a tots els SGBD) |

| Objecte | Què és |
| --- | --- |
| Base de dades, esquema | Contenidors |
| Taula | Files i columnes |
| Vista | Consulta desada amb nom |
| Índex | Estructura per accelerar cerques |
| Seqüència | Generador de números |
| Domini, tipus | Tipus propis amb regles |

### Identificadors

- Comencen amb una lletra i continuen amb lletres, xifres i `_`. Evita accents i espais encara que el motor els permeti.
- No es pot fer servir una **paraula reservada** (`order`, `user`, `group`) sense cometes. Tria un altre nom.
- Sense cometes, SQL no distingeix majúscules als noms. PostgreSQL els passa a minúscules i Oracle, a majúscules. Entre **cometes dobles** es respecten, i llavors cal
  escriure-les sempre.
- A MariaDB, que els noms de taula distingeixin majúscules depèn del sistema de fitxers: el mateix guió pot funcionar a Windows i fallar a Linux. Fes servir només
  minúscules.
- Les **cometes simples** són per a textos i dates. MariaDB fa servir, per defecte, l'accent greu (`` ` ``) per als noms.

### Una convenció de noms

| Element | Convenció habitual | Exemple |
| --- | --- | --- |
| Taules | Minúscules, sempre singular o sempre plural | `prestecs` |
| Columnes | Minúscules amb `_` | `any_pub` |
| Clau primària | `id` | `id` |
| Clau forana | Taula apuntada + `_id` | `soci_id` |
| Restricció | Taula, columna i tipus | `prestecs_dates_ck` |

### Transaccions i DDL

PostgreSQL i SQL Server permeten desfer ordres DDL dins d'una transacció. A MariaDB, MySQL i Oracle, cada ordre DDL **confirma automàticament** el que hi havia pendent. Per
això un guió que falla a la meitat deixa la base a mitges en aquests motors.

## 3.3 Creació, modificació i eliminació de bases de dades

### Crear

```sql title="PostgreSQL"
CREATE DATABASE biblioteca
    OWNER = bibliotecari
    ENCODING = 'UTF8'
    TEMPLATE = template0;
```

```sql title="MariaDB"
CREATE DATABASE biblioteca CHARACTER SET utf8mb4 COLLATE utf8mb4_uca1400_as_ci;
```

`CREATE DATABASE` no forma part de l'estàndard SQL: cada motor té les seves opcions. L'estàndard defineix `CREATE SCHEMA`.

### Joc de caràcters i ordenació

- El **joc de caràcters** assigna un codi a cada lletra. **UTF-8** cobreix totes les llengües. Els antics (Latin-1, Windows-1252) no poden barrejar alfabets.
- A MariaDB, `utf8mb4` és l'UTF-8 complet; `utf8mb3`, una versió antiga que no pot desar, per exemple, els emojis.
- L'**ordenació** (*collation*) defineix com es compara i s'ordena el text:

| Sufix a MariaDB | Significat |
| --- | --- |
| `_ci` / `_cs` | No distingeix / distingeix majúscules |
| `_ai` / `_as` | No distingeix / distingeix accents |
| `_bin` | Compara els codis |

Si l'ordenació no distingeix accents, `UNIQUE` considera iguals «Coll» i «Còll».

### Esquemes

Un **esquema** (*schema*) és un espai de noms dins d'una base: permet dues taules `llibres`, una a `prestec` i una altra a `arxiu`. S'hi accedeix amb
`esquema.taula`.

| Motor | Relació |
| --- | --- |
| PostgreSQL, SQL Server | Base → esquemes → taules |
| MariaDB, MySQL | Esquema i base són sinònims |
| Oracle | Cada usuari té el seu esquema |

### Modificar i eliminar

```sql
ALTER DATABASE biblioteca CHARACTER SET utf8mb4;   -- MariaDB
ALTER DATABASE biblioteca RENAME TO biblio;        -- PostgreSQL
DROP DATABASE IF EXISTS biblioteca;                -- tots dos
```

`DROP DATABASE` és immediat i no es pot desfer en cap motor. Abans: còpia comprovada i verificar a quin servidor estàs connectat.

## 3.4 Creació, modificació i eliminació de taules. Tipus de dades

### `CREATE TABLE`

```text
CREATE TABLE [IF NOT EXISTS] nom_taula (
    columna  tipus  [DEFAULT valor]  [restricció de columna …],
    …
    [CONSTRAINT nom] restricció de taula,
    …
);
```

<!-- prova: pg ma -->
```sql title="Exemple"
CREATE TABLE editorials (
    id      INTEGER     PRIMARY KEY,
    nom     VARCHAR(80) NOT NULL UNIQUE,
    ciutat  VARCHAR(60) DEFAULT 'Barcelona'
);
```

També es pot crear a partir d'una consulta. Copia les dades i els tipus, però **no** les claus ni les altres restriccions:

<!-- prova: pg ma -->
```sql
CREATE TABLE editorials_bcn AS
SELECT id, nom FROM editorials WHERE ciutat = 'Barcelona';
```

### Tipus numèrics

| Tipus | Octets | Rang o precisió | Ús |
| --- | --- | --- | --- |
| `SMALLINT` | 2 | −32.768 a 32.767 | Quantitats petites |
| `INTEGER` | 4 | ± 2.147 milions | Identificadors, comptadors |
| `BIGINT` | 8 | ± 9,2 × 10¹⁸ | Taules molt grans |
| `NUMERIC(p, s)`, `DECIMAL` | Variable | **Exacte**: *p* xifres, *s* de decimals | Diners, notes |
| `REAL`, `DOUBLE PRECISION` | 4 / 8 | **Aproximat** | Mesures físiques |

`NUMERIC(6,2)` admet fins a 9999,99: sis xifres en total, dues de decimals.

Els tipus aproximats desen nombres en binari, i valors com 0,1 no hi tenen representació exacta. Sumar-ne molts acumula error i comparar-los amb `=` falla.

### Tipus de text

| Tipus | Comportament |
| --- | --- |
| `CHAR(n)` | Longitud fixa: s'omple amb espais. Per a codis sempre iguals (país, `ES`) |
| `VARCHAR(n)` | Longitud variable fins a *n* caràcters |
| `TEXT` (`CLOB` a l'estàndard) | Text llarg |

*n* són **caràcters**, no octets, tant a PostgreSQL com a MariaDB. A PostgreSQL no hi ha diferència de rendiment entre `VARCHAR` i `TEXT`: la *n* és una regla, no una optimització.

### Dates i hores

| Tipus | Desa |
| --- | --- |
| `DATE` | Any, mes i dia |
| `TIME` | Hora |
| `TIMESTAMP` | Data i hora |
| `TIMESTAMP WITH TIME ZONE` | Un instant absolut |
| `INTERVAL` | Una durada (PostgreSQL, Oracle) |

- El format inequívoc és l'**ISO 8601**: `'2026-03-12'`, `'2026-03-12 08:30:00'`. `'03/12/2026'` és el 3 de desembre o el 12 de març segons el país.
- A PostgreSQL, `TIMESTAMPTZ` desa l'instant en UTC i el mostra en la zona de la sessió. No recorda en quina zona es va escriure.
- A MariaDB, `TIMESTAMP` es converteix a UTC i `DATETIME` es desa tal com arriba.
- El dia que s'endarrereix el rellotge, les 02:30 passen dues vegades. Amb un tipus sense zona no se sap quina és.

### Altres tipus

| Tipus | Notes |
| --- | --- |
| `BOOLEAN` | `TRUE`, `FALSE` i nul. A MariaDB és `TINYINT(1)` |
| `BLOB` / `BYTEA` | Dades binàries. Els fitxers grans solen anar fora, i a la base només la ruta |
| `JSON` / `JSONB` | Document amb estructura variable |
| `UUID` | Identificador de 128 bits, únic sense coordinació entre servidors |
| `ENUM` | Llista tancada de valors. Afegir-ne un és canviar l'esquema: sovint és millor una taula |
| Adreces de xarxa | `INET`, `CIDR` a PostgreSQL; `INET4`, `INET6` a MariaDB |

### Com es tria un tipus

1. Quines **operacions** s'hi faran? Si no se suma, no és un número: un telèfon és text.
2. Quin és el **domini** real? El tipus més restrictiu que hi càpiga detecta més errors.
3. Creixerà? Canviar `INTEGER` per `BIGINT` en una taula enorme és car.
4. Una clau forana ha de ser **del mateix tipus** que la clau apuntada.

### Columnes generades i d'identitat

```sql title="Identitat (estàndard, PostgreSQL)"
id INTEGER GENERATED ALWAYS AS IDENTITY
```

```sql title="Identitat (MariaDB)"
id INTEGER AUTO_INCREMENT
```

Els números generats són únics, però poden quedar **forats**: una transacció desfeta ja ha consumit el seu. No serveixen per numerar factures, que han de ser correlatives.

<!-- prova: pg ma -->
```sql title="Columna calculada, funciona als dos"
CREATE TABLE multes (
    id      INTEGER PRIMARY KEY,
    dies    INTEGER NOT NULL,
    tarifa  NUMERIC(4,2) NOT NULL,
    import  NUMERIC(8,2) GENERATED ALWAYS AS (dies * tarifa) STORED
);
```

### Modificar una taula

<!-- prova: pg ma -->
```sql
ALTER TABLE editorials ADD COLUMN web VARCHAR(200);
ALTER TABLE editorials RENAME COLUMN web TO lloc_web;
ALTER TABLE editorials ALTER COLUMN ciutat DROP DEFAULT;
ALTER TABLE editorials ADD CONSTRAINT editorials_web_ck CHECK (lloc_web LIKE 'https://%');
ALTER TABLE editorials DROP COLUMN ciutat;
```

Per canviar el tipus, la sintaxi és diferent:

| PostgreSQL | MariaDB |
| --- | --- |
| `ALTER TABLE t ALTER COLUMN c TYPE VARCHAR(200);` | `ALTER TABLE t MODIFY c VARCHAR(200);` |
| `ALTER TABLE t ALTER COLUMN c SET NOT NULL;` | `ALTER TABLE t MODIFY c VARCHAR(200) NOT NULL;` |

`MODIFY` substitueix **tota** la definició: si s'oblida el `NOT NULL` o el `DEFAULT` que hi havia, es perden.

Precaucions amb taules amb dades: reduir una longitud pot fallar o truncar; afegir una restricció comprova totes les files, i mentre dura, la taula pot quedar bloquejada.

### Eliminar una taula

<!-- prova: pg ma -->
```sql
DROP TABLE IF EXISTS editorials_bcn;
```

No es pot eliminar una taula apuntada per una clau forana. PostgreSQL ofereix `DROP TABLE … CASCADE`, que elimina la **restricció** de les altres taules, no les seves files.

## 3.5 Implementació de restriccions

### Els tipus de restricció

| Restricció | De columna | De taula | Garanteix |
| --- | --- | --- | --- |
| `PRIMARY KEY` | Sí | Sí (composta) | Unicitat i no nul |
| `UNIQUE` | Sí | Sí | Unicitat |
| `FOREIGN KEY` / `REFERENCES` | Sí | Sí | Integritat referencial |
| `CHECK` | Sí | Sí | Condició sobre la fila |
| `NOT NULL` | Sí | — | Valor obligatori |

Es poden escriure al costat de la columna o al final, com a restricció de taula. Al final és obligatori quan afecten més d'una columna, i permet posar-hi nom amb `CONSTRAINT`.

!!! warning "`REFERENCES` al costat de la columna"
    `soci_id INTEGER REFERENCES socis (id)` crea la clau forana a PostgreSQL i a MariaDB. MySQL ho **ignorava sense avisar** fins a la versió 9: en aquest motor, escriu sempre
    `FOREIGN KEY` com a restricció de taula i comprova que hi és.

### Clau primària

<!-- prova: pg ma -->
```sql title="Composta: només es pot escriure com a restricció de taula"
CREATE TABLE capitols (
    llibre_id INTEGER NOT NULL,
    num       INTEGER NOT NULL,
    titol     VARCHAR(100) NOT NULL,
    CONSTRAINT capitols_pk PRIMARY KEY (llibre_id, num),
    CONSTRAINT capitols_llibre_fk FOREIGN KEY (llibre_id) REFERENCES llibres (id) ON DELETE CASCADE
);
```

Hi ha una sola clau primària per taula. El motor crea un índex únic per comprovar-la. A InnoDB (MariaDB), a més, les files **s'ordenen físicament** per la clau primària.

### Unicitat i nuls

`UNIQUE` admet **diversos nuls** a PostgreSQL i a MariaDB, perquè un nul no és igual a un altre. Per això a `socis` hi pot haver moltes persones sense correu.

<!-- prova: pg ma -->
```sql title="Un segon soci sense correu: s'accepta"
INSERT INTO socis (id, nom, correu, alta) VALUES (5, 'Nil Prat', NULL, '2026-04-01');
```

### Clau forana

```text
FOREIGN KEY (columnes) REFERENCES taula (columnes)
    [ON DELETE acció] [ON UPDATE acció]
```

| Acció | En esborrar o modificar la fila apuntada |
| --- | --- |
| `NO ACTION` (per defecte) | Error si hi ha files que hi apunten |
| `RESTRICT` | Igual, sense poder-ho ajornar |
| `CASCADE` | S'esborren o s'actualitzen les filles |
| `SET NULL` | La clau forana passa a nul |
| `SET DEFAULT` | Pren el valor per defecte. MariaDB (InnoDB) accepta la sintaxi i la ignora: es comporta com `NO ACTION` |

La columna apuntada ha de ser `PRIMARY KEY` o `UNIQUE`.

<!-- prova: pg falla=23503 ma falla=1452 -->
```sql title="Es rebutja: el llibre 99 no existeix"
INSERT INTO capitols VALUES (99, 1, 'Introducció');
```

**Referències circulars.** Si A apunta a B i B a A, no es pot crear cap de les dues taules amb les dues claus. Es creen sense una, i s'afegeix amb `ALTER TABLE`. Per inserir, PostgreSQL
permet restriccions `DEFERRABLE INITIALLY DEFERRED`, que es comproven al `COMMIT`.

### `CHECK`

- La condició només pot mirar columnes **de la mateixa fila**.
- Es rebutja la fila si la condició és **falsa**. Si és desconeguda per culpa d'un nul, s'accepta.
- No es poden fer servir funcions que canvien, com la data actual, a MariaDB. PostgreSQL ho permet, però és una mala idea: una fila correcta avui pot no ser-ho demà, i la
  restauració d'una còpia fallaria.

<!-- prova: pg falla=23514 ma falla=4025 -->
```sql title="Es rebutja: retorn anterior a la sortida"
INSERT INTO prestecs VALUES (7, 1, 1, '2026-04-10', '2026-04-01');
```

### Regles que necessiten alguna cosa més

«Un llibre no pot tenir dos préstecs oberts» afecta diverses files. A PostgreSQL es resol amb un **índex únic parcial**:

<!-- prova: pg -->
```sql title="PostgreSQL"
CREATE UNIQUE INDEX prestecs_obert_uk ON prestecs (llibre_id) WHERE retorn IS NULL;
```

<!-- prova: pg falla=23505 -->
```sql title="Es rebutja: el llibre 2 encara és fora"
INSERT INTO prestecs VALUES (8, 2, 4, '2026-04-02', NULL);
```

### On s'han de comprovar les regles

| Lloc | A favor | En contra |
| --- | --- | --- |
| **Base de dades** | Val per a tothom, també per als guions i les importacions | Missatges d'error tècnics |
| **Aplicació** | Missatges clars i immediats | Cada aplicació ho ha de repetir, i una se n'oblida |

No és una tria: la base **garanteix** i l'aplicació **ajuda**.

## Complements per als criteris d'avaluació

### Estructures físiques d'emmagatzematge (criteri 3.1)

| Concepte | Què és |
| --- | --- |
| **Pàgina** o bloc | Unitat mínima de lectura i escriptura: 8 KiB a PostgreSQL i SQL Server, 16 KiB a InnoDB |
| **Extensió** | Grup de pàgines contigües |
| **Segment** | Conjunt d'extensions d'un objecte |
| **Espai de taules** (*tablespace*) | Lloc del disc on es desen els objectes |
| **Partició** | Fragment d'una taula gran, per data o per valor |

Dues maneres d'organitzar les files:

- **Monticle** (*heap*, PostgreSQL): les files van on hi ha lloc, i tots els índexs apunten a la posició.
- **Agrupada per la clau primària** (InnoDB): la taula **és** l'índex de la clau primària. Buscar per clau és molt ràpid; una clau llarga fa més grans tots els altres índexs.

Estimació de la mida: *files × octets per fila*, més un marge per a capçaleres, espai lliure i índexs. Amb 200.000 préstecs i uns 60 octets per fila amb la capçalera són uns 12 MB de
dades. Les mides petites no justifiquen decisions complicades.

### Verificació amb dades de prova (criteri 3.6)

Un bon joc de proves té:

| Tipus de prova | Exemple |
| --- | --- |
| Cas normal | Un préstec i el seu retorn |
| Valors límit | Preu 0; retorn el mateix dia |
| Nuls permesos | Llibre sense preu, soci sense correu |
| **Casos que han de fallar** | Un per a cada restricció |
| Text difícil | Accents, apòstrofs, noms llargs |
| Volum | Milers de files generades |

Les proves es desen en un guió i s'executen després de cada canvi d'esquema. No s'hi fan servir mai **dades personals reals**: les còpies de proves solen estar menys protegides.

### Diccionari de dades (criteri 3.9)

El **diccionari** o catàleg conté les metadades. Es consulta amb SQL:

| Font | Abast |
| --- | --- |
| `information_schema` | Estàndard: PostgreSQL, MariaDB, SQL Server |
| `pg_catalog` | PostgreSQL |
| `ALL_TABLES`, `ALL_TAB_COLUMNS` | Oracle |

<!-- prova: pg ma -->
```sql title="Restriccions d'una taula"
SELECT constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_name = 'capitols' AND constraint_type <> 'CHECK'
ORDER BY constraint_type;
```

<!-- sortida -->
```text title="Resultat a PostgreSQL"
  constraint_name   | constraint_type
--------------------+-----------------
 capitols_llibre_fk | FOREIGN KEY
 capitols_pk        | PRIMARY KEY
(2 rows)
```

El **document** del diccionari hi afegeix el significat, que cap motor pot saber:

| Taula | Columna | Tipus | Nul | Descripció | Exemple | Dada personal |
| --- | --- | --- | --- | --- | --- | --- |
| prestecs | retorn | DATE | Sí | Dia que torna. Nul: encara és fora | 2026-01-24 | No |
| socis | correu | VARCHAR(100) | Sí | Adreça per a avisos. Nul: no en té | berta@example.org | Sí |

## Per repassar

??? question "1. Quins valors admet `NUMERIC(4,2)`?"
    De −99,99 a 99,99: quatre xifres en total, dues de decimals.

??? question "2. Per què un `UNIQUE` sobre `correu` deixa inserir dos socis sense correu?"
    Perquè els nuls no es consideren iguals entre si.

??? question "3. Quina diferència hi ha entre `DELETE`, `TRUNCATE` i `DROP`?"
    `DELETE` esborra files segons una condició. `TRUNCATE` buida tota la taula. `DROP` n'elimina també l'estructura.

??? question "4. Per què una columna d'identitat no serveix per numerar factures?"
    Perquè una transacció desfeta consumeix el número i deixa un forat, i les factures han de ser correlatives.

??? question "5. Un `CHECK (edat >= 18)` rep un nul. Què passa?"
    S'accepta: la condició és desconeguda, no falsa. Si l'edat és obligatòria, cal `NOT NULL`.

??? question "6. Canvies un tipus amb `MODIFY` a MariaDB i la columna deixa de ser obligatòria. Per què?"
    Perquè `MODIFY` substitueix tota la definició i no s'hi ha tornat a escriure `NOT NULL`.

??? question "7. Què és un índex únic parcial i per a què serveix?"
    Un índex que només comprova la unicitat de les files que compleixen una condició, per exemple un sol préstec obert per llibre.

??? question "8. Per què no s'han de fer proves amb una còpia de les dades reals?"
    Perquè contenen dades personals i els entorns de prova solen tenir menys protecció i més gent amb accés.
