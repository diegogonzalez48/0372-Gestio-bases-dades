# 5. Edició de les dades

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA5.** Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades.

    Criteris d'avaluació: 5.1 eines i sentències · 5.2 inserir, esborrar i actualitzar · 5.3 inserir el resultat d'una consulta · 5.4 integritat i consistència ·
    5.6 transaccions · 5.7 anul·lació parcial o total · 5.8 polítiques de bloqueig. (El 5.5, sobre guions, és al [bloc 6](6-guions.md).)

    A la pràctica: [Guia del laboratori · A7](../a7-transaccions.md).

## 5.1 Eines gràfiques proporcionades pel sistema gestor per a l'edició de la informació

Els clients gràfics mostren la taula en una **graella editable**. En canviar una casella, l'eina genera un `UPDATE` amb la clau primària al `WHERE`. Per això, si la taula **no té clau
primària**, moltes eines no deixen editar-la: no sabrien quina fila tocar.

| Aspecte | Què cal saber |
| --- | --- |
| Mode de confirmació | **Automàtic**: cada canvi és definitiu. **Manual**: cal confirmar, i es pot desfer |
| Nul i text buit | Són diferents. L'eina té una opció específica per posar nul |
| Previsualització | Permet veure l'SQL abans d'executar-lo |
| Traça | No en queda cap, tret que es desi l'SQL |

L'edició gràfica és adequada per corregir una dada puntual en un entorn de proves. Per a canvis en massa o en producció, un guió revisat.

## 5.2 Les sentències INSERT, DELETE i UPDATE

### `INSERT`

```text
INSERT INTO taula [(columnes)] VALUES (valors) [, (valors) …];
```

<!-- prova: pg ma -->
```sql title="Una fila i diverses files"
INSERT INTO autors (id, nom, pais) VALUES (5, 'Laura Bosc', 'AD');

INSERT INTO llibres (id, titol, categoria, any_pub, preu) VALUES
    (8, 'Bases de dades al núvol', 'dades', 2025, 45.00),
    (9, 'Contenidors', 'sistemes', 2024, DEFAULT);
```

- Les columnes que no s'escriuen prenen el valor per defecte o nul. Si són obligatòries i no tenen valor per defecte, error.
- Sense llista de columnes, cal donar-les **totes i en l'ordre de la taula**. No ho facis en un guió: es trenca quan la taula canvia.
- Un `INSERT` de diverses files és més ràpid que molts d'una fila, i és **atòmic**: si una fila falla, no n'entra cap.

### `UPDATE`

```text
UPDATE taula SET columna = expressió [, …] [WHERE condició];
```

<!-- prova: pg ma -->
```sql
UPDATE llibres
SET preu = ROUND(preu * 1.05, 2)
WHERE categoria = 'dades' AND preu IS NOT NULL;
```

Totes les expressions de la dreta fan servir els valors **anteriors** al canvi. `UPDATE t SET a = b, b = a` intercanvia els valors segons l'estàndard i a PostgreSQL. MariaDB, per
defecte, assigna d'esquerra a dreta i dona un resultat diferent.

### `DELETE`

```text
DELETE FROM taula [WHERE condició];
```

<!-- prova: pg ma -->
```sql
DELETE FROM llibres WHERE id = 9;
```

Si hi ha claus foranes que hi apunten, s'aplica l'acció definida ([bloc 3](3-disseny-fisic.md#35-implementacio-de-restriccions)).

**Esborrat lògic.** En lloc d'esborrar la fila, es marca (`baixa_el = CURRENT_DATE`). Conserva l'historial, però totes les consultes han de filtrar les baixes, i no compleix el **dret de
supressió** del RGPD si s'hi mantenen dades personals sense justificació.

### Quantes files s'han tocat

Cada ordre informa del nombre de files afectades. Zero files **no és un error**. Mirar aquest número és la comprovació més barata que existeix.

### El risc d'oblidar el `WHERE`

`UPDATE llibres SET preu = 0;` és una ordre correcta que destrueix tots els preus. Hàbits que ho eviten:

1. Escriu primer un `SELECT` amb el mateix `WHERE` i mira les files.
2. Canvia el `SELECT` per l'`UPDATE` o el `DELETE`, dins d'una transacció.
3. Compara el nombre de files amb el del pas 1.
4. Confirma només si coincideixen.

## 5.3 Subconsultes i combinacions d'ordres d'edició

### `INSERT … SELECT`

Insereix el resultat d'una consulta, d'una fila o de milions. No porta `VALUES`.

<!-- prova: pg ma -->
```sql title="Arxiu de préstecs tancats"
CREATE TABLE prestecs_arxiu (
    id INTEGER PRIMARY KEY, titol VARCHAR(100) NOT NULL, soci VARCHAR(60) NOT NULL, retorn DATE NOT NULL
);

INSERT INTO prestecs_arxiu (id, titol, soci, retorn)
SELECT p.id, l.titol, s.nom, p.retorn
FROM prestecs p
JOIN llibres l ON l.id = p.llibre_id
JOIN socis   s ON s.id = p.soci_id
WHERE p.retorn IS NOT NULL;
```

### `UPDATE` i `DELETE` amb subconsulta

<!-- prova: pg ma -->
```sql title="Apujar el preu dels llibres prestats dues vegades o més"
UPDATE llibres
SET preu = preu + 1
WHERE id IN (SELECT llibre_id FROM prestecs GROUP BY llibre_id HAVING COUNT(*) >= 2);
```

<!-- prova: pg ma -->
```sql title="Esborrar autors sense cap llibre"
DELETE FROM autors
WHERE NOT EXISTS (SELECT 1 FROM autories WHERE autories.autor_id = autors.id);
```

El valor assignat també pot ser una subconsulta escalar correlacionada. Compte: si no troba res, assigna **nul**.

Modificar una taula a partir d'una altra té sintaxi pròpia a cada motor:

| PostgreSQL | MariaDB |
| --- | --- |
| `UPDATE a SET x = b.x FROM b WHERE b.id = a.id;` | `UPDATE a JOIN b ON b.id = a.id SET a.x = b.x;` |
| `DELETE FROM a USING b WHERE b.id = a.id;` | `DELETE a FROM a JOIN b ON b.id = a.id;` |

### Inserir o actualitzar

Si la fila existeix es modifica i, si no, s'insereix (*upsert*):

| Motor | Sintaxi |
| --- | --- |
| Estàndard, PostgreSQL, SQL Server, Oracle | `MERGE INTO … USING … WHEN MATCHED … WHEN NOT MATCHED …` |
| PostgreSQL, SQLite | `INSERT … ON CONFLICT (clau) DO UPDATE SET …` |
| MariaDB, MySQL | `INSERT … ON DUPLICATE KEY UPDATE …` |

Fer-ho amb un `SELECT` i després decidir és incorrecte si hi ha més usuaris: entre les dues ordres, un altre pot haver inserit la fila.

### Moure files d'una taula a una altra

Són dues ordres, `INSERT … SELECT` i `DELETE`, que han d'anar **a la mateixa transacció**. Si falla la segona, les files quedarien duplicades.

## 5.4 Transaccions. Sentències de processament de transaccions

### Concepte

Una **transacció** és una seqüència d'operacions que es tracta com una sola unitat: s'executa tota o no se n'executa cap. L'exemple clàssic és una transferència: restar d'un compte i sumar a
un altre.

### Propietats ACID

| Propietat | Garanteix | Qui se n'ocupa |
| --- | --- | --- |
| **A** · Atomicitat | Tot o res | Registre de transaccions |
| **C** · Consistència | De l'estat correcte a un altre de correcte | Restriccions i una aplicació ben feta |
| **I** · Aïllament (*isolation*) | Les transaccions simultànies no s'interfereixen | Bloquejos i versions |
| **D** · Durabilitat | El que s'ha confirmat no es perd | Registre escrit al disc abans de respondre |

### Estats

```text
             última ordre           escrita al registre
   ACTIVA ────────────────▶ PARCIALMENT ────────────────▶ CONFIRMADA
     │                      CONFIRMADA
     │ error                    │ fallada
     ▼                          ▼
   FALLIDA ─────────────────────┴───────▶ AVORTADA (s'han desfet els canvis)
```

### Sentències

| Sentència | Efecte |
| --- | --- |
| `BEGIN` · `START TRANSACTION` | Comença |
| `COMMIT` | Confirma: definitiu i visible per a tothom |
| `ROLLBACK` | Desfà tots els canvis |
| `SAVEPOINT nom` | Marca un punt intermedi |
| `ROLLBACK TO SAVEPOINT nom` | Desfà fins al punt, sense acabar la transacció |
| `RELEASE SAVEPOINT nom` | Elimina el punt |
| `SET TRANSACTION ISOLATION LEVEL …` | Tria el nivell d'aïllament |

<!-- prova: pg ma -->
```sql title="Anul·lació parcial"
START TRANSACTION;
UPDATE prestecs SET retorn = '2026-04-05' WHERE id = 4;
SAVEPOINT despres_retorn;
UPDATE llibres SET preu = 0;                       -- error: falta el WHERE
ROLLBACK TO SAVEPOINT despres_retorn;
COMMIT;
SELECT (SELECT retorn FROM prestecs WHERE id = 4) AS retorn,
       (SELECT COUNT(*) FROM llibres WHERE preu = 0) AS llibres_a_zero;
```

<!-- sortida -->
```text title="Resultat: el retorn s'ha desat i els preus s'han salvat"
   retorn   | llibres_a_zero
------------+----------------
 2026-04-05 |              0
(1 row)
```

### Confirmació automàtica

Sense `BEGIN`, la majoria de clients treballen en mode **autocommit**: cada ordre és una transacció que es confirma sola. Oracle, en canvi, comença una transacció amb la primera ordre i
espera el `COMMIT`.

### Bones pràctiques

- **Curtes.** Una transacció oberta manté bloquejos i impedeix la neteja de versions antigues.
- **Sense esperar l'usuari.** No es pot obrir una transacció, mostrar un formulari i esperar.
- **Un sol propòsit.** Ha d'agrupar el que ha d'anar junt i res més.
- **Preparades per repetir-se**, perquè el motor en pot cancel·lar alguna.

## 5.5 Accés simultani a les dades: polítiques de bloqueig

### Problemes de la concurrència

Dues transaccions, T1 i T2, sense cap control:

| Problema | Seqüència |
| --- | --- |
| **Actualització perduda** | T1 i T2 llegeixen 10. T1 escriu 11. T2 escriu 11. S'ha perdut una suma |
| **Lectura bruta** | T1 modifica. T2 llegeix el canvi. T1 el desfà. T2 ha fet servir una dada que no ha existit mai |
| **Lectura no repetible** | T1 llegeix una fila. T2 la modifica i confirma. T1 la torna a llegir i és diferent |
| **Lectura fantasma** | T1 compta files. T2 n'insereix una i confirma. T1 torna a comptar i n'hi ha més |

### Nivells d'aïllament

L'estàndard en defineix quatre segons els fenòmens que permeten:

| Nivell | Lectura bruta | No repetible | Fantasma |
| --- | --- | --- | --- |
| `READ UNCOMMITTED` | Possible | Possible | Possible |
| `READ COMMITTED` | No | Possible | Possible |
| `REPEATABLE READ` | No | No | Possible |
| `SERIALIZABLE` | No | No | No |

Són mínims: un motor pot ser més estricte. PostgreSQL no permet mai lectures brutes, i el seu `REPEATABLE READ` tampoc mostra fantasmes. Per defecte, PostgreSQL, Oracle i SQL Server fan servir
`READ COMMITTED`; MariaDB i MySQL, `REPEATABLE READ`.

Com més aïllament, menys anomalies i més esperes o cancel·lacions.

### Tipus de bloqueig

| Bloqueig | El demana | Compatible amb |
| --- | --- | --- |
| **Compartit** (S) | Qui llegeix i no vol que canviï | Altres compartits |
| **Exclusiu** (X) | Qui escriu | Cap |

| Demanat ↓ / Existent → | S | X |
| --- | --- | --- |
| S | Concedit | Espera |
| X | Espera | Espera |

**Granularitat.** Es pot bloquejar una fila, una pàgina o la taula sencera. Com més petita és la unitat, més usuaris alhora i més feina de gestió. PostgreSQL i InnoDB bloquegen per files.

**Bloqueig en dues fases.** Una transacció primer adquireix bloquejos i no en deixa cap fins al final. Això garanteix que el resultat equival a executar les transaccions una darrere l'altra
(**serialitzabilitat**).

### Control multiversió (MVCC)

En lloc de fer esperar els lectors, el motor conserva **versions antigues** de cada fila. Cada consulta veu la fotografia que li correspon.

- Qui llegeix no bloqueja qui escriu, i a l'inrevés.
- Dues escriptures de la mateixa fila sí que s'esperen.
- Les versions velles ocupen espai i s'han de netejar: `VACUUM` a PostgreSQL, procés de purga a InnoDB.

### Polítiques pessimista i optimista

| | Pessimista | Optimista |
| --- | --- | --- |
| Suposa que | Hi haurà conflictes | Seran rars |
| Actua | Bloqueja abans de modificar | Comprova en desar si algú ha canviat la fila |
| Eina | `SELECT … FOR UPDATE` | Columna de versió o de data de modificació |
| Risc | Esperes i interbloquejos | Cal repetir l'operació |
| Exemple | Venda d'entrades | Edició d'una fitxa en una web |

```sql title="Pessimista"
START TRANSACTION;
SELECT retorn FROM prestecs WHERE llibre_id = 3 FOR UPDATE;   -- ningú més no pot modificar aquestes files
-- es decideix, s'escriu
COMMIT;
```

```sql title="Optimista, amb una columna de versió"
UPDATE fitxes SET text = 'nou', versio = 8 WHERE id = 5 AND versio = 7;
-- 0 files afectades: una altra persona l'ha modificada abans
```

`FOR UPDATE NOWAIT` falla de seguida en lloc d'esperar. `SKIP LOCKED` se salta les files bloquejades i serveix per repartir feines entre diversos processos.

### Interbloqueig

Un **interbloqueig** (*deadlock*) és una espera circular: T1 té A i vol B; T2 té B i vol A. Cap de les dues no pot avançar.

El motor ho detecta buscant cicles al graf d'esperes i n'avorta una, la **víctima**, que rep un error i ha de repetir la transacció.

Per reduir-ne la probabilitat: accedir als objectes sempre **en el mateix ordre**, fer transaccions curtes i tenir índexs, perquè es bloquegin menys files.

No s'ha de confondre amb una **espera llarga**, que no és circular: s'acaba quan l'altra transacció acaba. Es limita amb un temps màxim (`lock_timeout` a PostgreSQL,
`innodb_lock_wait_timeout` a MariaDB).

## Complements per als criteris d'avaluació

### Mesures per mantenir la integritat i la consistència (criteri 5.4)

| Moment | Mesura |
| --- | --- |
| Disseny | Claus, restriccions i tipus adequats |
| Abans del canvi | Còpia, prova en un entorn a part, `SELECT` amb la mateixa condició |
| Durant | Transacció, bloqueig si cal, comprovació de files afectades |
| Després | Totals de control, revisió de files sense parella |

<!-- prova: pg ma -->
```sql title="Buscar préstecs orfes, útil si la base no té claus foranes"
SELECT p.id
FROM prestecs p
LEFT JOIN socis s ON s.id = p.soci_id
WHERE s.id IS NULL;
```

### Integritat i consistència no són el mateix

La **integritat** és el compliment de les regles declarades: la base la pot garantir. La **consistència** és que les dades siguin coherents amb la realitat del negoci: que el total d'una
factura sigui la suma de les línies. Aquesta depèn també que les transaccions estiguin ben delimitades.

## Per repassar

??? question "1. Un `INSERT` de 100 files falla per una clau repetida a l'última. Quantes n'hi ha entrat?"
    Cap. Cada ordre és atòmica.

??? question "2. Per què una eina gràfica no deixa editar una taula sense clau primària?"
    Perquè no pot construir un `WHERE` que identifiqui una sola fila.

??? question "3. Quina propietat ACID incompleix una base que perd un pagament confirmat després d'un tall de llum?"
    La durabilitat.

??? question "4. Diferència entre lectura no repetible i lectura fantasma?"
    En la primera, una fila ja llegida ha canviat. En la segona, apareixen o desapareixen files que compleixen la condició.

??? question "5. Per què un nivell `SERIALIZABLE` no és el valor per defecte?"
    Perquè provoca més esperes o cancel·lacions. S'aplica només a les operacions que ho necessiten.

??? question "6. Dues transaccions fan `SELECT … FOR UPDATE` de la mateixa fila. Què passa?"
    La segona espera fins que la primera confirma o desfà.

??? question "7. En una web, dues persones obren la mateixa fitxa i desen. Quina política aplicaries?"
    Optimista: una columna de versió. La segona rep un avís i torna a carregar la fitxa. Bloquejar-la mentre algú l'edita podria durar hores.

??? question "8. El motor avorta la teva transacció per interbloqueig. És un error del programa?"
    És una situació normal amb concurrència. El programa ha d'estar preparat per repetir la transacció sencera.
