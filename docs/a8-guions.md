# A8 · Guions SQL

<!-- base: empresa -->

> **RA5.** Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [6. Construcció de guions](teoria/6-guions.md).

!!! abstract "A8 · Guions SQL (8 h, setmanes 26–27)"
    - **Pt8** Guió que dona de baixa una persona: reassigna el que té, en deixa constància i no es queda mai a mitges.
    - **Q8** Qüestionari de guions. La prova **Pe3** (setmana 31) també avalua el RA5.

L'exemple d'aquesta pàgina és un **canvi de departament**. Els procediments desats i els disparadors són de 0377.

## 1. Què ha de tenir un bon guió

| Qualitat | Com |
| --- | --- |
| S'atura al primer error | `ON_ERROR_STOP` a `psql`; `mariadb` ja ho fa si no hi poses `--force` |
| Tot o res | Una sola transacció |
| Rep dades de fora | Paràmetres, no valors escrits a dins |
| Comprova abans de tocar | La persona i el departament existeixen? |
| Deixa rastre | Sortida desada amb data |
| No porta contrasenyes | `~/.pgpass`, `~/.my.cnf` o secrets, amb permisos `600` |

## 2. Un guió amb paràmetres

<!-- prova: pg vars=persona:10,dept:4 -->
```sql title="canvi-departament.sql (PostgreSQL)"
\set ON_ERROR_STOP on

BEGIN;
UPDATE empleats
SET departament_id = :'dept'
WHERE id = :'persona';

SELECT e.nom, d.nom AS departament
FROM empleats e JOIN departaments d ON d.id = e.departament_id
WHERE e.id = :'persona';
COMMIT;
```

<!-- sortida -->
```text title="Resultat"
    nom    | departament
-----------+-------------
 Iker Soto | Suport
(1 row)
```

```bash title="Execució, amb la sortida desada"
$ docker compose exec -T postgres psql -U postgres -v persona=10 -v dept=4 empresa \
    < canvi-departament.sql 2>&1 | tee canvi-$(date +%F).log
```

Si oblides un paràmetre, `psql` deixa el text `:'dept'` tal com és, l'ordre falla per sintaxi i `ON_ERROR_STOP` atura el guió amb un codi de sortida
diferent de zero. Si el crida un altre guió, posa-hi `set -o pipefail`: sense això, `tee` amaga l'error.

A MariaDB es fan servir variables de sessió:

<!-- prova: ma -->
```sql title="MariaDB"
SET @persona = 10, @dept = 4;
START TRANSACTION;
UPDATE empleats SET departament_id = @dept WHERE id = @persona;
SELECT ROW_COUNT() AS files_canviades;
COMMIT;
```

Aquest guió encara té un forat: si la persona no existeix, canvia zero files i **acaba bé**. Cal lògica.

## 3. Llenguatge procedimental

SQL diu *què* vols. Per decidir i repetir cal un llenguatge amb variables i estructures de control. A PostgreSQL és **PL/pgSQL**, i un bloc `DO`
l'executa sense desar res.

<!-- prova: pg -->
```sql title="Estructura d'un bloc"
DO $$
DECLARE
    llindar  CONSTANT NUMERIC := 2000;       -- constant
    quants   INTEGER;                        -- variable
    persona  RECORD;                         -- una fila sencera
BEGIN
    SELECT COUNT(*) INTO quants FROM empleats WHERE sou < llindar;

    IF quants = 0 THEN
        RAISE NOTICE 'Ningú per sota de %', llindar;
    ELSIF quants < 5 THEN
        RAISE NOTICE '% persones per sota de %', quants, llindar;
    ELSE
        RAISE WARNING 'Revisa-ho: % persones', quants;
    END IF;

    FOR persona IN SELECT nom, sou FROM empleats WHERE sou < llindar ORDER BY sou LOOP
        RAISE NOTICE '  %: % €', persona.nom, persona.sou;
    END LOOP;
END $$;
```

| Element | PL/pgSQL |
| --- | --- |
| Assignar | `quants := 0;` |
| Desar el resultat d'una consulta | `SELECT … INTO variable` |
| Tipus copiat d'una columna | `el_sou empleats.sou%TYPE;` |
| Operadors | `+ - * /`, `=`, `<>`, `AND`, `OR`, `NOT`, `||` |
| Condició | `IF … ELSIF … ELSE … END IF;` · `CASE` |
| Bucles | `FOR … LOOP`, `WHILE … LOOP`, `EXIT WHEN …` |
| Files afectades | `GET DIAGNOSTICS n = ROW_COUNT;` |
| Aturar-se amb un error | `RAISE EXCEPTION '…';` |

!!! tip "Primer, una sola ordre"
    Abans d'escriure un bucle que fa un `UPDATE` per fila, pensa si no el pot fer un sol `UPDATE` amb un bon `WHERE`. Serà més curt i més ràpid.

A MariaDB, la mateixa idea és `BEGIN NOT ATOMIC … END`, amb `DELIMITER` per poder escriure punts i comes a dins:

<!-- prova: ma -->
```sql title="MariaDB"
DELIMITER //
BEGIN NOT ATOMIC
    DECLARE quants INT DEFAULT 0;
    SELECT COUNT(*) INTO quants FROM empleats WHERE sou < 2000;
    IF quants > 0 THEN
        SELECT CONCAT(quants, ' persones per sota de 2000') AS avis;
    END IF;
END //
DELIMITER ;
```

## 4. Comprovar i gestionar errors

Dins de `$$ … $$`, `psql` no substitueix les seves variables. Es passen amb `set_config`:

<!-- prova: pg vars=persona:10,dept:2 -->
```sql title="canvi-departament.sql, versió amb comprovacions"
\set ON_ERROR_STOP on
BEGIN;
SELECT set_config('canvi.persona', :'persona', true), set_config('canvi.dept', :'dept', true) \g /dev/null

DO $$
DECLARE
    v_persona  INTEGER := current_setting('canvi.persona');
    v_dept     INTEGER := current_setting('canvi.dept');
    v_abans    INTEGER;
BEGIN
    SELECT departament_id INTO v_abans FROM empleats WHERE id = v_persona FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'No hi ha cap persona amb l''id %', v_persona;
    END IF;

    UPDATE empleats SET departament_id = v_dept WHERE id = v_persona;
    RAISE NOTICE 'Persona %: del departament % al %', v_persona, v_abans, v_dept;
EXCEPTION
    WHEN foreign_key_violation THEN
        RAISE EXCEPTION 'No hi ha cap departament amb l''id %', v_dept;
END $$;
COMMIT;
```

Amb una persona que no existeix, s'atura i no canvia res:

```text
ERROR:  No hi ha cap persona amb l'id 99
```

| Error | Nom a `EXCEPTION WHEN` |
| --- | --- |
| Valor repetit | `unique_violation` |
| Clau forana | `foreign_key_violation` |
| `CHECK` | `check_violation` |
| `SELECT INTO STRICT` sense files | `no_data_found` |
| Qualsevol altre | `OTHERS` |

!!! warning "No amaguis errors"
    `WHEN OTHERS THEN NULL;` fa callar el problema i el guió sembla que ha anat bé. Captura només l'error que saps tractar; la resta, que aturi el guió.

## 5. Dades de fora: la injecció SQL

Un guió de *shell* que enganxa text dins de l'SQL:

```bash title="MALAMENT"
psql -c "SELECT nom, usuari FROM empleats WHERE usuari = '$1'" empresa
```

Si algú passa `x' OR '1'='1`, la consulta és una altra i torna **totes** les files:

<!-- prova: pg ma -->
```sql title="El que acaba executant el motor"
SELECT COUNT(*) AS files FROM empleats WHERE usuari = 'x' OR '1'='1';
```

<!-- sortida -->
```text title="Resultat"
 files
-------
    10
(1 row)
```

La causa és barrejar **codi i dades**. La solució és passar-les per separat:

```bash title="BÉ: psql posa les cometes que calen"
echo "SELECT nom, usuari FROM empleats WHERE usuari = :'u'" | psql -v u="$1" empresa
```

| Lloc | Què s'ha de fer servir |
| --- | --- |
| `psql` | `:'variable'` per a valors, `:"variable"` per a noms |
| PL/pgSQL amb SQL dinàmic | `EXECUTE format('… %I …', taula) USING valor` |
| Una aplicació (0376) | Consultes **parametritzades** |

Treure cometes a mà o prohibir paraules **no** és una solució. A 0376 ho aplicaràs a una web, a C037 ho reconeixeràs i a C038 ho atacaràs al laboratori.

!!! danger "🔒 Només al teu laboratori"
    Provar una injecció en una web o un servei sense autorització pot ser delicte. Vegeu les [normes](laboratori.md).

## 6. Comprovació

**Pt8:** el guió amb paràmetres i comprovacions; quatre execucions desades: correcta, persona inexistent, paràmetre que falta i error provocat a mitges;
per a cadascuna, l'estat de les taules abans i després, que demostri que és tot o res; i una frase que expliqui com evita la injecció.

## Autoavaluació

??? question "Un guió amb deu ordres falla a la cinquena. Què en queda aplicat?"
    Amb una transacció i aturada en cas d'error, res. Sense això, poden quedar aplicades quatre ordres, o fins i tot nou.

??? question "Un `UPDATE` que no troba cap fila, és un error?"
    Per al motor, no. Si per a tu ho és, ho has de comprovar amb `NOT FOUND` o `ROW_COUNT`.

??? question "Per què `:'persona'` no funciona dins d'un bloc `DO`?"
    Perquè el bloc és un text entre `$$`, i `psql` no substitueix variables dins d'un text. Es passen amb `set_config` i `current_setting`.

??? question "Validar que un paràmetre no tingui cometes, protegeix de la injecció?"
    No del tot: hi ha atacs sense cometes, i hi ha noms legítims que en porten, com O'Connor. Cal separar codi i dades.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 5d Adopta mesures per mantenir la integritat i consistència de la informació. | 1, 4 |
| 5e* Dissenya guions de sentències per dur a terme tasques complexes, amb control d'errors i sense concatenar dades externes a l'SQL. | 1–5 |
