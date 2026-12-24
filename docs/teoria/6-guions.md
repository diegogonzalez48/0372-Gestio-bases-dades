# 6. Construcció de guions

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA5.** Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

    Criteri d'avaluació: 5.5 dissenya guions de sentències per dur a terme tasques complexes. També es treballa el 5.4, mesures per mantenir la integritat.

    A la pràctica: [Guia del laboratori · A8](../a8-guions.md).

## 6.1 Introducció. Llenguatge de programació

### Què és un guió

Un **guió** (*script*) és un fitxer de text amb ordres que s'executen en seqüència. Permet repetir una tasca exactament igual, revisar-la abans i saber què s'ha fet.

| Tipus | Conté | S'executa |
| --- | --- | --- |
| **Guió d'SQL** | Sentències SQL i ordres del client | Des del client |
| **Bloc anònim** | Codi procedimental que no es desa | Al servidor, una vegada |
| **Procediment, funció** | Codi procedimental desat a la base | Al servidor, quan es crida |
| **Disparador** | Codi que s'activa amb un esdeveniment | Al servidor, automàticament |

Els tres últims formen part de la **programació del servidor**. Procediments desats i disparadors s'estudien a 0377.

### Per què no n'hi ha prou amb SQL

SQL és declaratiu i treballa amb conjunts: no té variables ni bucles. Per a una tasca com «si el soci té préstecs vençuts, bloqueja'l; si no, renova'l», cal un llenguatge amb estructures de
control. Els SGBD hi afegeixen **extensions procedimentals**:

| SGBD | Llenguatge |
| --- | --- |
| Estàndard | SQL/PSM (*Persistent Stored Modules*) |
| PostgreSQL | PL/pgSQL (i també PL/Python, PL/Perl…) |
| MariaDB, MySQL | Basat en SQL/PSM; MariaDB també té un mode compatible amb PL/SQL |
| Oracle | PL/SQL |
| SQL Server | Transact-SQL |

Els conceptes són els mateixos; la sintaxi canvia. Portar codi procedimental d'un motor a un altre és la part més costosa d'una migració.

### Codi al servidor o a l'aplicació

| Al servidor | A l'aplicació |
| --- | --- |
| Menys viatges per la xarxa | Més fàcil de provar i de mantenir |
| Val per a totes les aplicacions | No depèn del motor |
| Pot tenir permisos propis | Més llenguatges i biblioteques |
| Lliga al fabricant | Moure moltes dades és lent |

### Estructura d'un bloc

=== "PostgreSQL (PL/pgSQL)"

    ```text
    DO $$
    DECLARE
        -- variables
    BEGIN
        -- instruccions
    EXCEPTION
        -- tractament d'errors
    END $$;
    ```

=== "MariaDB"

    ```text
    DELIMITER //
    BEGIN NOT ATOMIC
        -- DECLARE variables; DECLARE … HANDLER
        -- instruccions
    END //
    DELIMITER ;
    ```

El text entre `$$` a PostgreSQL és una cadena: `$$` evita haver de duplicar les cometes simples. A MariaDB, `DELIMITER` és una ordre **del client** que canvia el final de sentència, perquè el
`;` de dins del bloc no l'acabi abans d'hora.

### Comentaris

`--` fins a final de línia (a MariaDB, seguit d'un espai) i `/* … */` per a diverses línies.

## 6.2 Tipus de dades, identificadors, variables

### Identificadors

Segueixen les regles dels noms d'SQL ([bloc 3](3-disseny-fisic.md#identificadors)). Una variable amb el mateix nom que una columna crea **ambigüitat**: PostgreSQL dona error; en altres motors
guanya la variable i la condició és sempre certa. Es resol amb un prefix, com `v_` per a variables i `p_` per a paràmetres.

### Tipus

S'hi poden fer servir tots els tipus d'SQL. A PL/pgSQL n'hi ha d'especials:

| Declaració | Significat |
| --- | --- |
| `v_preu llibres.preu%TYPE` | El mateix tipus que la columna. Si la columna canvia, la variable també |
| `v_llibre llibres%ROWTYPE` | Una fila sencera |
| `v_fila RECORD` | Una fila d'estructura no fixada |

MariaDB també admet `TYPE OF llibres.preu` i `ROW TYPE OF llibres`.

### Declarar i assignar

| Acció | PL/pgSQL | MariaDB |
| --- | --- | --- |
| Declarar | `v_n INTEGER := 0;` | `DECLARE v_n INT DEFAULT 0;` |
| Constant | `c_iva CONSTANT NUMERIC := 0.04;` | No n'hi ha en aquest mode |
| Assignar | `v_n := v_n + 1;` | `SET v_n = v_n + 1;` |
| Desar una consulta | `SELECT … INTO v_n FROM …;` | `SELECT … INTO v_n FROM …;` |

Una variable sense valor inicial val **nul**. Sumar 1 a un nul dona nul: els comptadors s'han d'inicialitzar.

`SELECT … INTO` ha de tornar una sola fila. Si no en torna cap, a PL/pgSQL la variable queda nul·la i `FOUND` és fals; si en torna més d'una, s'agafa la primera, tret que s'escrigui
`INTO STRICT`, que dona error en tots dos casos.

### Àmbit

Una variable existeix dins del bloc on es declara i dels blocs interiors. Una altra amb el mateix nom en un bloc interior **oculta** l'exterior.

A més, hi ha variables de **sessió**, que duren mentre dura la connexió: `@nom` a MariaDB, `set_config` i `current_setting` a PostgreSQL. I les del **client** (`\set` a `psql`), que se
substitueixen abans d'enviar l'ordre.

## 6.3 Operadors. Estructures de control

### Operadors

| Tipus | Operadors |
| --- | --- |
| Aritmètics | `+`, `-`, `*`, `/`, `%` |
| De comparació | `=`, `<>`, `<`, `<=`, `>`, `>=`, `BETWEEN`, `IN`, `LIKE`, `IS NULL` |
| Lògics | `NOT`, `AND`, `OR` |
| De text | `||` (estàndard), `CONCAT()` |

La lògica de tres valors també s'aplica aquí: si la condició d'un `IF` és desconeguda, s'executa la branca `ELSE`.

### Condicionals

=== "PL/pgSQL"

    ```text
    IF condició THEN
        …
    ELSIF condició THEN
        …
    ELSE
        …
    END IF;
    ```

=== "MariaDB"

    ```text
    IF condició THEN
        …
    ELSEIF condició THEN
        …
    ELSE
        …
    END IF;
    ```

La diferència és una lletra: `ELSIF` i `ELSEIF`. També hi ha `CASE … WHEN … END CASE` com a instrucció. Si cap branca no es compleix i no hi ha `ELSE`, la **instrucció** dona error, mentre que
l'**expressió** `CASE` torna nul.

### Bucles

| Bucle | Quan | PL/pgSQL | MariaDB |
| --- | --- | --- | --- |
| Comptador | Se sap quantes vegades | `FOR i IN 1..10 LOOP` | `FOR i IN 1..10 DO` |
| Mentre | Es comprova abans | `WHILE cond LOOP` | `WHILE cond DO` |
| Fins que | Es comprova després | `LOOP … EXIT WHEN cond;` | `REPEAT … UNTIL cond END REPEAT;` |
| Files d'una consulta | Recórrer un resultat | `FOR fila IN SELECT … LOOP` | `FOR fila IN (SELECT …) DO` |

Exemple complet, amb els tres elements:

<!-- prova: pg -->
```sql title="PostgreSQL: avisos de préstecs oberts"
DO $$
DECLARE
    c_dies   CONSTANT INTEGER := 21;
    v_avui   DATE := DATE '2026-04-01';      -- fixa, perquè l'exemple sigui repetible
    v_avisos INTEGER := 0;
    v_fila   RECORD;
BEGIN
    FOR v_fila IN
        SELECT s.nom, l.titol, v_avui - p.sortida AS dies
        FROM prestecs p
        JOIN socis s ON s.id = p.soci_id
        JOIN llibres l ON l.id = p.llibre_id
        WHERE p.retorn IS NULL
        ORDER BY p.sortida
    LOOP
        IF v_fila.dies > c_dies THEN
            RAISE NOTICE 'Vençut: % té «%» fa % dies', v_fila.nom, v_fila.titol, v_fila.dies;
            v_avisos := v_avisos + 1;
        ELSE
            RAISE NOTICE 'Dins de termini: %', v_fila.nom;
        END IF;
    END LOOP;
    RAISE NOTICE 'Avisos: %', v_avisos;
END $$;
```

```text title="Missatges"
NOTICE:  Vençut: Berta Coll té «Criptografia pràctica» fa 45 dies
NOTICE:  Dins de termini: Ivet Mora
NOTICE:  Avisos: 1
```

<!-- prova: ma -->
```sql title="MariaDB: la mateixa idea"
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE v_avisos INT DEFAULT 0;
    FOR fila IN (SELECT DATEDIFF('2026-04-01', sortida) AS dies FROM prestecs WHERE retorn IS NULL) DO
        IF fila.dies > 21 THEN
            SET v_avisos = v_avisos + 1;
        END IF;
    END FOR;
    SELECT v_avisos AS avisos;
END //
DELIMITER ;
```

### Cursors

Un **cursor** és un punter al resultat d'una consulta que permet llegir-lo fila a fila. Té quatre passos: declarar, obrir (`OPEN`), llegir (`FETCH`) i tancar (`CLOSE`). El `FOR` sobre una consulta
en fa servir un d'implícit, i és preferible perquè no es pot oblidar de tancar-lo.

### Conjunts abans que bucles

Un bucle que fa un `UPDATE` per fila sol poder-se substituir per una sola ordre:

| Amb bucle | Amb una ordre |
| --- | --- |
| Per a cada préstec vençut, posa una marca al soci | `UPDATE socis SET … WHERE id IN (SELECT soci_id FROM prestecs WHERE …)` |

L'ordre única és més curta i el motor la pot optimitzar. Reserva els bucles per quan cada fila demana una decisió o una acció diferent, o per processar per lots.

### Tractament d'errors

| | PL/pgSQL | MariaDB |
| --- | --- | --- |
| Capturar | Secció `EXCEPTION WHEN …` | `DECLARE EXIT HANDLER FOR …` |
| Provocar | `RAISE EXCEPTION '…'` | `SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '…'` |
| Codi de l'error | `SQLSTATE`, `SQLERRM` | `GET DIAGNOSTICS CONDITION 1 …` |

A PL/pgSQL, un bloc amb `EXCEPTION` és una **subtransacció**: si salta l'error, es desfan els canvis d'aquell bloc i es continua a la secció d'errors.

<!-- prova: pg -->
```sql title="PostgreSQL"
DO $$
BEGIN
    INSERT INTO autors (id, nom) VALUES (1, 'Repetida');
EXCEPTION
    WHEN unique_violation THEN
        RAISE NOTICE 'Ja existeix: % (%)', SQLERRM, SQLSTATE;
END $$;
```

<!-- prova: ma -->
```sql title="MariaDB"
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE EXIT HANDLER FOR 1062 SELECT 'Ja existeix' AS avis;
    INSERT INTO autors (id, nom) VALUES (1, 'Repetida');
END //
DELIMITER ;
```

## Complements per als criteris d'avaluació

### Disseny d'un guió per a una tasca complexa (criteri 5.5)

1. **Defineix** entrades, resultat i què vol dir que ha anat bé.
2. **Comprova** les entrades abans de modificar res.
3. **Agrupa** els canvis en una transacció.
4. **Verifica** els resultats abans de confirmar.
5. **Informa**: què s'ha fet, quantes files, quan i qui.
6. **Prova'l** amb casos correctes i incorrectes, en un entorn que no sigui el de producció.

**Idempotència.** Un guió és idempotent si executar-lo dues vegades deixa el mateix resultat que una. S'aconsegueix amb `IF NOT EXISTS`, inserir o actualitzar, i condicions que exclouen el que ja
està fet. És molt útil quan un guió s'interromp i s'ha de repetir.

### Aturada en cas d'error

| Client | Per defecte | Per aturar-se |
| --- | --- | --- |
| `psql` | **Continua** amb la següent ordre | `-v ON_ERROR_STOP=1`; amb `-1`, tot en una transacció |
| `mariadb` | S'atura | Per continuar cal demanar-ho amb `--force` |

### SQL dinàmic i injecció

L'**SQL dinàmic** construeix l'ordre com un text durant l'execució. És necessari quan el nom de la taula és variable, i perillós quan s'hi enganxen dades externes: una entrada maliciosa pot canviar
el sentit de l'ordre (**injecció SQL**).

| Element | Tractament correcte |
| --- | --- |
| Valors | Paràmetres: `EXECUTE '… WHERE id = $1' USING v_id` |
| Noms de taula o columna | `format('%I', nom)`, o triar-los d'una llista tancada |

El principi val per a qualsevol llenguatge: **el codi i les dades viatgen per separat**.

### Seguretat i documentació

- Cap contrasenya dins del guió. Els clients la poden llegir d'un fitxer amb permisos restringits.
- L'usuari que executa el guió, només amb els permisos que calen.
- Capçalera amb propòsit, autoria, data, paràmetres i exemple d'ús.
- Al control de versions, amb la resta del projecte.

## Aprofundiment

### Un guió complet: renovar préstecs

Regla: es pot renovar si el llibre no s'ha tornat, el préstec no fa més de 21 dies i no s'ha renovat ja. El guió ho comprova **tot abans** de modificar.

<!-- prova: pg -->
```sql title="PostgreSQL"
ALTER TABLE prestecs ADD COLUMN renovat BOOLEAN NOT NULL DEFAULT FALSE;

DO $$
DECLARE
    c_dies CONSTANT INTEGER := 21;
    v_avui DATE := DATE '2026-04-01';
    v_p    prestecs%ROWTYPE;
    v_id   INTEGER;
BEGIN
    FOREACH v_id IN ARRAY ARRAY[4, 5, 6, 99] LOOP
        SELECT * INTO v_p FROM prestecs WHERE id = v_id FOR UPDATE;
        IF NOT FOUND THEN
            RAISE NOTICE 'Préstec %: no existeix', v_id;
        ELSIF v_p.retorn IS NOT NULL THEN
            RAISE NOTICE 'Préstec %: ja s''ha tornat', v_id;
        ELSIF v_avui - v_p.sortida > c_dies THEN
            RAISE NOTICE 'Préstec %: vençut fa % dies', v_id, v_avui - v_p.sortida - c_dies;
        ELSE
            UPDATE prestecs SET renovat = TRUE WHERE id = v_id;
            RAISE NOTICE 'Préstec %: renovat', v_id;
        END IF;
    END LOOP;
END $$;

SELECT id, renovat FROM prestecs WHERE renovat;
```

<!-- sortida -->
```text title="Resultat"
 id | renovat
----+---------
  6 | t
(1 row)
```

```text title="Missatges"
NOTICE:  Préstec 4: vençut fa 24 dies
NOTICE:  Préstec 5: ja s'ha tornat
NOTICE:  Préstec 6: renovat
NOTICE:  Préstec 99: no existeix
```

`FOR UPDATE` bloqueja la fila entre la comprovació i el canvi: ningú pot tornar el llibre just al mig. I cada branca **diu** què ha passat.

### Un error que ho desfà tot, i un que no

<!-- prova: pg -->
```sql title="Cada fila en el seu subbloc: les bones es queden"
CREATE TABLE entrada (linia INTEGER, titol TEXT, preu TEXT);
INSERT INTO entrada VALUES (1, 'Python per a xarxes', '30.50'), (2, 'Sense nombre', 'gratis'), (3, 'Preu negatiu', '-4'), (4, 'IPv6 a fons', '27');
CREATE TABLE rebutjades (linia INTEGER, codi TEXT, motiu TEXT);

DO $$
DECLARE
    v_f entrada%ROWTYPE;
BEGIN
    FOR v_f IN SELECT * FROM entrada ORDER BY linia LOOP
        BEGIN
            INSERT INTO llibres VALUES (100 + v_f.linia, v_f.titol, 'nou', 2026, v_f.preu::NUMERIC);
        EXCEPTION
            WHEN invalid_text_representation OR check_violation THEN
                INSERT INTO rebutjades VALUES (v_f.linia, SQLSTATE, v_f.titol);
        END;
    END LOOP;
END $$;

SELECT (SELECT COUNT(*) FROM llibres WHERE id > 100) AS entrades, r.* FROM rebutjades r ORDER BY linia;
```

<!-- sortida -->
```text title="Resultat"
 entrades | linia | codi  |    motiu
----------+-------+-------+--------------
        2 |     2 | 22P02 | Sense nombre
        2 |     3 | 23514 | Preu negatiu
(2 rows)
```

- Es capturen **només** els errors previstos. Un `WHEN OTHERS THEN NULL` amagaria un disc ple.
- Cada `BEGIN … EXCEPTION` crea un punt de recuperació: útil per a centenars de files i car per a milions. Per a molts registres, és millor validar amb consultes en una taula intermèdia.

### El mateix sense bucle

<!-- prova: pg -->
```sql title="Les files bones, amb una sola ordre"
INSERT INTO llibres (id, titol, categoria, any_pub, preu)
SELECT 200 + linia, titol, 'nou', 2026, preu::NUMERIC
FROM entrada
WHERE preu ~ '^[0-9]+(\.[0-9]{1,2})?$';
SELECT COUNT(*) AS entrades FROM llibres WHERE id > 200;
```

<!-- sortida -->
```text title="Resultat"
 entrades
----------
        2
(1 row)
```

### Injecció dins d'un guió

<!-- prova: pg -->
```sql title="El mateix valor, enganxat i com a paràmetre"
DO $$
DECLARE
    v_text TEXT := 'x'' OR ''1''=''1';        -- el que escriu l'usuari: x' OR '1'='1
    v_n INTEGER;
BEGIN
    EXECUTE 'SELECT COUNT(*) FROM socis WHERE nom = ''' || v_text || '''' INTO v_n;
    RAISE NOTICE 'Enganxat: % socis', v_n;
    EXECUTE 'SELECT COUNT(*) FROM socis WHERE nom = $1' INTO v_n USING v_text;
    RAISE NOTICE 'Paràmetre: % socis', v_n;
END $$;
```

```text title="Missatges"
NOTICE:  Enganxat: 4 socis
NOTICE:  Paràmetre: 0 socis
```

### Un guió que es pot repetir

<!-- prova: pg ma -->
```sql title="Executat dues vegades, el resultat és el mateix"
CREATE TABLE IF NOT EXISTS idiomes (codi CHAR(2) PRIMARY KEY, nom VARCHAR(20) NOT NULL);
INSERT INTO idiomes SELECT 'ca', 'català'  WHERE NOT EXISTS (SELECT 1 FROM idiomes WHERE codi = 'ca');
INSERT INTO idiomes SELECT 'en', 'anglès'  WHERE NOT EXISTS (SELECT 1 FROM idiomes WHERE codi = 'en');
CREATE TABLE IF NOT EXISTS idiomes (codi CHAR(2) PRIMARY KEY, nom VARCHAR(20) NOT NULL);
INSERT INTO idiomes SELECT 'ca', 'català'  WHERE NOT EXISTS (SELECT 1 FROM idiomes WHERE codi = 'ca');
SELECT COUNT(*) AS idiomes FROM idiomes;
```

<!-- sortida -->
```text title="Resultat"
 idiomes
---------
       2
(1 row)
```

Compte amb `IF NOT EXISTS`: mira el **nom**, no el contingut. Si la taula ja hi és amb unes altres columnes, no fa res i no avisa.

### El guió de cada nit

```bash title="tanca-dia.sh"
#!/usr/bin/env bash
set -euo pipefail
registre=/var/log/biblioteca/tanca-$(date +%F).log
exec 9>/run/lock/tanca-dia.lock
flock -n 9 || { echo "Ja n'hi ha un en marxa" >&2; exit 1; }

psql -X -v ON_ERROR_STOP=1 -1 -v dia="$(date +%F)" -f /srv/guions/tanca-dia.sql biblioteca >"$registre" 2>&1 ||
  { mail -s "ERROR al tancament" admin@example.org <"$registre"; exit 1; }
```

| Peça | Evita |
| --- | --- |
| `set -euo pipefail` | Continuar després d'un error |
| `flock` | Dues execucions alhora si la d'ahir encara dura |
| `ON_ERROR_STOP` i `-1` | Deixar la base a mitges |
| `-v dia=` | Dependre de «avui» dins de l'SQL: es pot repetir el tancament d'un altre dia |
| Correu amb el registre | Assabentar-se'n al cap d'un mes |

La contrasenya no hi surt: és a `~/.pgpass`, amb permisos `600`.

## Exercicis resolts

??? example "1. Què hi ha malament?"
    ```sql
    DO $$
    DECLARE id INTEGER := 3; total NUMERIC;
    BEGIN
        FOR i IN 1..3 LOOP total := total + i; END LOOP;
        DELETE FROM socis WHERE id = id;
    END $$;
    ```

    1. `total` no s'inicialitza: es queda **nul**. 2. `id` és alhora variable i columna: PostgreSQL ho atura per ambigu, però en un altre motor **buidaria la taula**. 3. No hi ha cap comprovació ni missatge. Correcció: `v_id`, `v_total NUMERIC := 0`, i mirar quantes files s'han esborrat amb `GET DIAGNOSTICS`.

??? example "2. Bucle o ordre?"
    a) Posar en majúscula tots els títols. b) Enviar una trucada a una API per cada préstec vençut. c) Esborrar 40 milions de registres antics sense bloquejar la taula. d) Calcular la mitjana per categoria.

    a) **Ordre**. b) **Bucle**, i a l'aplicació, no a la base. c) **Bucle per lots** de, per exemple, 10 000 files, amb un `COMMIT` a cada volta. d) **Ordre**.

??? example "3. Factorial amb límits"
    Escriu un bloc que calculi el factorial d'`v_n` i rebutgi els negatius.

    <!-- prova: pg falla=P0001 -->
    ```sql
    DO $$
    DECLARE v_n INTEGER := -2; v_r NUMERIC := 1;
    BEGIN
        IF v_n < 0 THEN
            RAISE EXCEPTION 'No hi ha factorial de %', v_n USING HINT = 'Ha de ser zero o més';
        END IF;
        FOR i IN 2..v_n LOOP v_r := v_r * i; END LOOP;
        RAISE NOTICE '%! = %', v_n, v_r;
    END $$;
    ```

    Amb `v_n := 0`, el bucle `2..0` no s'executa cap vegada i el resultat és 1, que és correcte. Provar els **límits** (−1, 0, 1) val més que provar el 5.

??? example "4. S'ha aturat a la meitat"
    Un guió de 12 ordres ha fallat a la vuitena. Com el fas perquè no torni a passar?

    A PostgreSQL, `psql -1 -v ON_ERROR_STOP=1`: o tot o res. A MariaDB, si hi ha ordres DDL, no es poden desfer: s'escriu el guió **idempotent**, de manera que tornar-lo a executar completi el que falta. Als dos casos, abans es prova sobre una còpia.

## Per repassar

??? question "1. Què diferencia SQL d'un llenguatge procedimental?"
    SQL és declaratiu: descriu el resultat. El procedimental descriu els passos, amb variables i estructures de control.

??? question "2. Declares `v_total NUMERIC;` i en un bucle fas `v_total := v_total + preu`. Quin és el resultat?"
    Nul. La variable no està inicialitzada, i un nul més qualsevol valor és nul.

??? question "3. Per què cal `DELIMITER` a MariaDB?"
    Perquè el client no acabi l'ordre al primer punt i coma de dins del bloc.

??? question "4. Una variable es diu `id` i fas `DELETE FROM socis WHERE id = id`. Quin perill hi ha?"
    Si el motor interpreta totes dues com la mateixa cosa, la condició és sempre certa i s'esborra tota la taula. S'evita amb un prefix a les variables.

??? question "5. Quan és raonable un bucle i no una sola ordre?"
    Quan cada fila demana una acció diferent, o per dividir un canvi enorme en lots.

??? question "6. Què vol dir que un guió és idempotent?"
    Que executar-lo diverses vegades deixa el mateix estat que executar-lo una vegada.

??? question "7. Per què els noms de taula no es poden passar com a paràmetre normal?"
    Perquè els paràmetres substitueixen valors, no parts de la sentència. Els noms s'han d'escapar com a identificadors o triar-los d'una llista permesa.
