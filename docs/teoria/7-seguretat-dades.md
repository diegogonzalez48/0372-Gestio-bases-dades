# 7. Gestió de la seguretat de les dades

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA6.** Executa tasques d'assegurament de la informació, analitzant-les i aplicant mecanismes de salvaguarda i transferència.

    Criteris d'avaluació: 6.1 eines per a còpies · 6.2 realitzar còpies · 6.3 restaurar · 6.4 eines per importar i exportar · 6.5 exportar · 6.6 importar ·
    6.7 missatges d'error i fitxers de registre · 6.8 transferir informació entre sistemes gestors.

    A la pràctica: [Guia del laboratori · A9](../a9-copies.md).

## 7.1 Recuperació d'errors

### Tipus de fallada

| Fallada | Exemple | Es perd | Com es recupera |
| --- | --- | --- | --- |
| **De transacció** | Una restricció, un interbloqueig | La transacció | `ROLLBACK` automàtic |
| **De sistema** | Tall de corrent, reinici | La memòria, no el disc | Registre de transaccions, en engegar |
| **De suport** | Disc avariat | Fitxers | Còpia de seguretat i registre |
| **Humana o lògica** | `DELETE` equivocat | Dades correctes | Còpia i recuperació a un moment |
| **Desastre o atac** | Incendi, programari de segrest | Tot el centre | Còpia externa i no modificable |

### El registre de transaccions

Escriure les pàgines modificades al disc a cada `COMMIT` seria lent, perquè són en llocs dispersos. La solució és el **registre anticipat** (*write-ahead logging*, WAL):

1. El canvi s'anota al registre, que s'escriu seguit.
2. En confirmar, el registre s'assegura al disc. Només llavors es respon «fet».
3. Les pàgines de dades s'escriuen més tard, amb calma.

| Motor | Nom del registre |
| --- | --- |
| PostgreSQL | WAL (`pg_wal`) |
| MariaDB (InnoDB) | *Redo log*; a part, el **registre binari** per a rèplica i recuperació |
| Oracle | *Redo log* i *archive log* |
| SQL Server | *Transaction log* |

### Recuperació després d'una fallada de sistema

En engegar, el motor llegeix el registre des de l'últim **punt de control** (*checkpoint*), el moment en què se sap que les pàgines eren al disc:

- **Refà** (*redo*) els canvis de les transaccions confirmades que no havien arribat als fitxers.
- **Desfà** (*undo*) o ignora els de les que no havien acabat.

```text
        punt de control                    fallada
 ──────────┬──────────────────────────────────╳
   T1 ─────┼───── COMMIT                         → es refà
   T2      │   ────────────── COMMIT             → es refà
   T3      │          ────────────────           → es desfà
```

És automàtic. L'administrador només ha de llegir el registre d'esdeveniments per confirmar que ha acabat bé. El que **no** s'ha de fer mai és esborrar els fitxers del registre per guanyar espai: la
base pot quedar inservible.

### Recuperació a un moment

Amb una còpia física i **tots** els registres posteriors arxivats, es pot reconstruir la base en qualsevol instant (*point-in-time recovery*, PITR): es restaura la còpia i es refan els canvis fins just
abans de l'error.

## 7.2 Còpies de seguretat

### Objectius: RPO i RTO

| Mesura | Pregunta | Determina |
| --- | --- | --- |
| **RPO** (*Recovery Point Objective*) | Quantes dades ens podem permetre perdre, en temps? | Cada quant es copia |
| **RTO** (*Recovery Time Objective*) | Quant podem estar aturats? | Com es restaura |

Els fixa el negoci, no l'informàtic. Un RPO de 24 h s'aconsegueix amb una còpia diària; un de 5 minuts necessita arxivar el registre contínuament.

### Classificacions

**Segons el contingut**

| | Lògica | Física |
| --- | --- | --- |
| Desa | Ordres SQL o dades en text | Fitxers del motor |
| Portable entre versions i sistemes | Sí | No, o molt poc |
| Restaurar un sol objecte | Sí | Restaurant-la a part |
| Velocitat amb molt volum | Lenta: es refan els índexs | Ràpida |
| Permet recuperació a un moment | No | Sí, amb el registre |

**Segons la quantitat**

| Tipus | Copia | Per restaurar cal |
| --- | --- | --- |
| **Completa** | Tot | Aquella còpia |
| **Diferencial** | Els canvis des de l'última completa | La completa i l'última diferencial |
| **Incremental** | Els canvis des de l'última còpia, del tipus que sigui | La completa i **totes** les incrementals, en ordre |

Exemple amb una completa el diumenge i una fallada el dijous al matí: amb diferencials diàries calen dues còpies (diumenge i dimecres); amb incrementals, quatre (diumenge, dilluns, dimarts i dimecres).

**Segons la disponibilitat**

| Tipus | Servei |
| --- | --- |
| En fred | Aturat |
| En calent | Funcionant, amb lectures i escriptures |

Copiar els fitxers d'un servidor **en marxa** amb les eines del sistema operatiu no és una còpia vàlida: els fitxers es llegeixen en moments diferents i no són coherents. Cal l'eina del motor o una
instantània atòmica del sistema de fitxers.

### Política de còpies

Un pla ha de respondre: què es copia, amb quin tipus i freqüència, on, quant de temps es conserva, qui n'és responsable, com es xifra i **quan es prova la restauració**.

**Regla 3-2-1:** tres còpies de les dades, en dos suports diferents, una fora de l'edifici. Contra el programari de segrest s'hi afegeix una còpia **immutable** o desconnectada.

**Rotació.** L'esquema avi-pare-fill conserva, per exemple, set còpies diàries, quatre de setmanals i dotze de mensuals.

**El que sovint s'oblida:** usuaris i permisos, configuració del servidor, extensions, claus de xifratge i guions de tasques.

### La còpia i les dades personals

Una còpia conté les mateixes dades personals que l'original i el RGPD s'hi aplica igual: xifratge, accés limitat i un termini de conservació definit. Si una persona exerceix el dret de supressió, cal
garantir que les seves dades no tornen quan es restaura una còpia antiga.

### El que no és una còpia

| Mecanisme | Protegeix de | No protegeix de |
| --- | --- | --- |
| RAID | Avaria d'un disc | Esborrats, atacs, incendis |
| Rèplica | Avaria del servidor | Esborrats: es repliquen |
| Instantània al mateix disc | Errors recents | Pèrdua del disc |

## 7.3 Eines gràfiques i utilitats proporcionades pel sistema gestor per a la realització i recuperació de còpies de seguretat

| SGBD | Lògica | Física | Gràfica |
| --- | --- | --- | --- |
| PostgreSQL | `pg_dump`, `pg_dumpall`, `pg_restore` | `pg_basebackup`, pgBackRest, Barman | pgAdmin |
| MariaDB | `mariadb-dump` | `mariadb-backup` | HeidiSQL, DBeaver |
| MySQL | `mysqldump`, MySQL Shell | MySQL Enterprise Backup, XtraBackup | Workbench |
| SQL Server | `bcp`, BACPAC | `BACKUP DATABASE` | SSMS |
| Oracle | Data Pump (`expdp`, `impdp`) | RMAN | Enterprise Manager |

### PostgreSQL

```bash title="Còpia lògica"
$ pg_dump -Fc biblioteca > biblioteca.dump         # format propi, comprimit
$ pg_dump --schema-only biblioteca > esquema.sql   # només l'estructura
$ pg_dump -t prestecs biblioteca > prestecs.sql    # una taula
$ pg_dumpall --globals-only > globals.sql          # usuaris i espais de taules
```

```bash title="Restauració"
$ createdb biblioteca_nova
$ pg_restore -d biblioteca_nova --exit-on-error biblioteca.dump
$ pg_restore -l biblioteca.dump                    # què hi ha a dins
$ psql -v ON_ERROR_STOP=1 -d altra -f esquema.sql  # si és text pla
```

| Format | Opció | Es restaura amb |
| --- | --- | --- |
| Text pla | `-Fp` | `psql` |
| Personalitzat | `-Fc` | `pg_restore` |
| Directori (en paral·lel amb `-j`) | `-Fd` | `pg_restore` |

`pg_dump` treballa amb una fotografia coherent de l'inici i no atura els usuaris. Copia **una** base de dades.

### MariaDB

```bash title="Còpia i restauració lògiques"
$ mariadb-dump --single-transaction --routines --events biblioteca > biblioteca.sql
$ mariadb -e "CREATE DATABASE biblioteca_nova"
$ mariadb biblioteca_nova < biblioteca.sql
```

```bash title="Còpia física"
$ mariadb-backup --backup  --target-dir=/copies/completa
$ mariadb-backup --prepare --target-dir=/copies/completa      # aplica el registre
$ mariadb-backup --copy-back --target-dir=/copies/completa    # servidor aturat i directori de dades buit
```

`--single-transaction` és coherent només per a taules InnoDB. El pas `--prepare` és imprescindible: sense ell, els fitxers no són coherents.

### Comprovar una còpia

1. **Integritat**: la mida és raonable, el resum criptogràfic coincideix i l'eina ha acabat sense errors.
2. **Restauració** en un altre servidor.
3. **Contingut**: recomptes, sumes i la data del registre més nou.
4. **Funcionament**: l'aplicació hi treballa.
5. **Temps**: es compara amb l'RTO.

S'ha de fer periòdicament i deixar-ne constància.

### Eines gràfiques

Els assistents demanen base, format i opcions, i executen les mateixes utilitats. Són útils per a una còpia puntual. Les còpies de producció s'han d'**automatitzar** i vigilar: una còpia que depèn que algú
hi pensi, un dia no es farà.

## 7.4 Sentències per a la realització i recuperació de còpies de seguretat

L'estàndard SQL **no** defineix cap ordre de còpia: són pròpies de cada motor.

**SQL Server** les té dins del llenguatge:

```sql title="SQL Server"
BACKUP DATABASE biblioteca TO DISK = 'D:\copies\biblioteca.bak' WITH CHECKSUM;
BACKUP DATABASE biblioteca TO DISK = 'D:\copies\biblioteca_dif.bak' WITH DIFFERENTIAL, CHECKSUM;
BACKUP LOG biblioteca TO DISK = 'D:\copies\biblioteca.trn';

RESTORE VERIFYONLY FROM DISK = 'D:\copies\biblioteca.bak';
RESTORE DATABASE biblioteca FROM DISK = 'D:\copies\biblioteca.bak' WITH NORECOVERY;
RESTORE LOG biblioteca FROM DISK = 'D:\copies\biblioteca.trn' WITH STOPAT = '2026-04-01T11:42:00', RECOVERY;
```

**PostgreSQL** té funcions per marcar l'inici i el final d'una còpia física feta amb altres eines (`pg_backup_start` i `pg_backup_stop`) i `COPY` per a taules.

**MariaDB** té `BACKUP STAGE`, que fan servir les eines de còpia física, i `FLUSH TABLES … FOR EXPORT` per copiar una taula InnoDB.

### Còpies de taules amb SQL

Per a un canvi puntual, una còpia dins de la mateixa base és ràpida:

<!-- prova: pg ma -->
```sql title="Abans d'un canvi delicat"
CREATE TABLE prestecs_20260401 AS SELECT * FROM prestecs;
```

<!-- prova: pg ma -->
```sql title="Recuperar només el que s'ha espatllat"
DELETE FROM prestecs WHERE soci_id = 3;             -- l'error

INSERT INTO prestecs
SELECT c.*
FROM prestecs_20260401 c
WHERE NOT EXISTS (SELECT 1 FROM prestecs p WHERE p.id = c.id);

SELECT COUNT(*) AS prestecs FROM prestecs;
```

<!-- sortida -->
```text title="Resultat"
 prestecs
----------
        6
(1 row)
```

No substitueix la còpia de seguretat: és al mateix servidor i no conserva claus ni restriccions. S'ha d'eliminar quan ja no cal.

## 7.5 Eines gràfiques i utilitats per a la importació i exportació de dades

### Exportar i importar

| SGBD | Des del servidor | Des del client |
| --- | --- | --- |
| PostgreSQL | `COPY … TO / FROM 'fitxer'` | `\copy` |
| MariaDB | `SELECT … INTO OUTFILE`, `LOAD DATA INFILE` | `LOAD DATA LOCAL INFILE`, `mariadb-import` |
| SQL Server | `BULK INSERT` | `bcp` |
| Oracle | Data Pump, taules externes | SQL*Loader |

La diferència és **on és el fitxer**. Les ordres del servidor llegeixen i escriuen al seu disc i demanen permisos elevats, perquè permetrien llegir qualsevol fitxer del servidor. Les del client fan servir els
permisos de la persona.

### El format CSV

CSV sembla senzill i té molts detalls sense resoldre:

| Detall | Opcions |
| --- | --- |
| Separador | Coma, punt i coma (habitual on el decimal és la coma), tabulador |
| Capçalera | Hi és o no |
| Text amb el separador a dins | Entre cometes: `"Coll, Berta"` |
| Cometes dins del text | Duplicades: `"Diu ""hola"""` |
| Nul | Buit, `\N`, `NULL` |
| Codificació | UTF-8, UTF-8 amb marca inicial (BOM), Windows-1252 |
| Dates i decimals | Segons el país |

Qui exporta i qui importa han d'acordar tots aquests punts per escrit. Els fulls de càlcul, a més, canvien valors en obrir el fitxer: treuen zeros inicials i converteixen textos en dates.

!!! danger "Fórmules dins d'un CSV"
    Un camp que comença per `=`, `+`, `-` o `@` pot ser interpretat com una **fórmula** quan s'obre amb un full de càlcul. Si les dades les ha escrit gent de fora, cal neutralitzar-les abans d'exportar.

### JSON i XML

Els motors poden generar i llegir aquests formats:

<!-- prova: pg -->
```sql title="PostgreSQL: de JSON a files"
SELECT titol, any_pub
FROM jsonb_to_recordset('[{"titol": "Xarxes sense fils", "any_pub": 2024},
                          {"titol": "Python per a xarxes", "any_pub": 2022}]')
     AS x(titol TEXT, any_pub INTEGER)
ORDER BY any_pub;
```

<!-- sortida -->
```text title="Resultat"
        titol        | any_pub
---------------------+---------
 Python per a xarxes |    2022
 Xarxes sense fils   |    2024
(2 rows)
```

<!-- prova: ma -->
```sql title="MariaDB: JSON_TABLE, també estàndard i a PostgreSQL 17 o posterior"
SELECT titol, any_pub
FROM JSON_TABLE('[{"titol": "Xarxes sense fils", "any_pub": 2024}]', '$[*]'
     COLUMNS (titol VARCHAR(100) PATH '$.titol', any_pub INT PATH '$.any_pub')) AS x;
```

### Procés d'importació segur

1. **Conèixer** el fitxer: codificació, separador, primeres i últimes línies, nombre de línies.
2. **Carregar** en una taula intermèdia de text, sense restriccions.
3. **Validar** amb consultes: duplicats, valors fora de rang, dates impossibles, referències inexistents.
4. **Transformar** i inserir a les taules definitives, en una transacció.
5. **Quadrar**: files llegides = files inserides + files rebutjades.
6. **Informar** de les rebutjades.

En els entorns analítics aquest procés es diu **ETL** (extreure, transformar, carregar). Si es carrega abans de transformar, com aquí, **ELT**.

**Rendiment.** Per a volums grans: ordres de càrrega massiva en lloc de milers d'`INSERT`, crear els índexs després de carregar i actualitzar les estadístiques al final. Desactivar les claus foranes
accelera, però obliga a comprovar després que no hi ha orfes: MariaDB **no revisa** les files existents quan es tornen a activar.

### Minimització en l'exportació

Exportar treu les dades de la protecció de la base. Abans: quines columnes necessita el destinatari, amb quina base legal les rep, com s'envien i quan s'esborren.

| Tècnica | Resultat | És dada personal? |
| --- | --- | --- |
| **Anonimització** | No es pot tornar a identificar ningú | No |
| **Pseudonimització** | Un codi substitueix el nom, i hi ha una taula que els relaciona | **Sí** |

Treure el nom no sempre anonimitza: la data de naixement, el codi postal i el sexe junts identifiquen moltes persones.

## 7.6 Transferència de dades entre sistemes gestors

### Escenaris

- **Canvi de versió** del mateix SGBD: còpia lògica, o eina d'actualització pròpia (`pg_upgrade`, `mariadb-upgrade`).
- **Migració** a un altre SGBD: estructura, dades i codi.
- **Sincronització** contínua entre sistemes: replicació lògica, captura de canvis.
- **Consulta** de dades externes sense copiar-les: contenidors de dades externes (`postgres_fdw`), motors CONNECT i Spider a MariaDB, servidors enllaçats a SQL Server.

### Diferències entre motors

| Aspecte | Exemples |
| --- | --- |
| Tipus | `BOOLEAN`, `TEXT`, dates amb zona, `JSONB`, `DATETIME` |
| Autonumèrics | `IDENTITY`, `AUTO_INCREMENT`, seqüències |
| Text | Majúscules, accents, joc de caràcters |
| Text buit | A Oracle, `''` és **nul** |
| Funcions | Dates, concatenació, `LIMIT` i `TOP` |
| Noms | Cometes i majúscules |
| Codi | PL/pgSQL, PL/SQL i T-SQL són diferents: s'ha de reescriure |
| Transaccions | Nivell d'aïllament per defecte, DDL transaccional |

### Fases d'una migració

| Fase | Feina |
| --- | --- |
| 1. Inventari | Taules, volum, codi, usuaris i aplicacions que s'hi connecten |
| 2. Estructura | Convertir tipus i crear taules **sense** índexs secundaris ni claus foranes |
| 3. Dades | Càrrega massiva, en ordre |
| 4. Regles | Afegir claus foranes, índexs i ajustar els comptadors |
| 5. Codi | Reescriure procediments i consultes |
| 6. Verificació | Recomptes, sumes, mostres i proves de l'aplicació |
| 7. Canvi | Assaig, finestra de tall, últimes dades i **pla de marxa enrere** |

Dues estratègies de canvi: **de cop** (senzilla, amb una aturada) o **gradual**, amb els dos sistemes sincronitzats durant un temps (més complexa, amb menys aturada).

### Connectors estàndard

Les aplicacions i les eines accedeixen a diversos SGBD amb interfícies comunes: **ODBC** (general), **JDBC** (Java; és la que fa servir DBeaver) i **ADO.NET** (.NET). Cada SGBD proporciona el seu controlador.
El connector unifica la connexió, no el dialecte d'SQL.

### Verificar que no s'ha perdut res

<!-- prova: pg ma -->
```sql title="La mateixa consulta a l'origen i a la destinació"
SELECT COUNT(*)                        AS files,
       COUNT(retorn)                   AS amb_retorn,
       MIN(sortida)                    AS primera,
       MAX(sortida)                    AS ultima,
       SUM(soci_id * 1000 + llibre_id) AS control
FROM prestecs;
```

<!-- sortida -->
```text title="Resultat"
 files | amb_retorn |  primera   |   ultima   | control
-------+------------+------------+------------+---------
     6 |          4 | 2026-01-10 | 2026-03-12 |   12016
(1 row)
```

El recompte de files detecta pèrdues; el de no nuls, conversions que han deixat columnes buides; les dates, errors de format; la suma, valors canviats.

## Complements per als criteris d'avaluació

### Interpretar missatges d'error i fitxers de registre (criteri 6.7)

Un missatge complet té: **gravetat**, **codi**, **text**, **detall** i **context**.

Els codis **SQLSTATE** són estàndard: cinc caràcters, i els dos primers indiquen la classe.

| Classe | Significat | Exemple |
| --- | --- | --- |
| `00` | Correcte | |
| `08` | Error de connexió | `08006` |
| `22` | Dada incorrecta | `22007`, format de data |
| `23` | Violació d'integritat | `23505`, duplicat |
| `25` | Estat de transacció incorrecte | `25P02`, transacció avortada |
| `28` | Autenticació | `28P01`, contrasenya incorrecta |
| `40` | Cal repetir la transacció | `40001`, `40P01` |
| `42` | Sintaxi o permisos | `42601`, `42P01` (la taula no existeix) |
| `53` | Falten recursos | `53100`, disc ple |

| Gravetat a PostgreSQL | Vol dir |
| --- | --- |
| `WARNING` | Avís: l'ordre s'ha executat |
| `ERROR` | S'avorta l'ordre |
| `FATAL` | S'acaba la connexió |
| `PANIC` | S'aturen totes les connexions i el servidor es recupera |

**Fitxers de registre**

| Registre | Conté |
| --- | --- |
| D'errors o general del servidor | Arrencada, aturada, recuperacions, errors |
| De consultes lentes | Les que superen un temps |
| D'auditoria | Qui ha fet què |
| De transaccions | Canvis en binari. **No** és per llegir-lo ni s'ha d'esborrar |

Mètode: situa l'hora, busca el **primer** error, llegeix les línies anteriors, copia el codi i consulta la documentació. Abans de compartir un registre, elimina'n les dades personals i les contrasenyes.

## Per repassar

??? question "1. El servidor es reinicia de cop. Es perd una transacció confirmada un segon abans?"
    No. El `COMMIT` no respon fins que el registre és al disc. En engegar, es refan els canvis.

??? question "2. Completa el diumenge i incrementals cada nit. La base falla el dimecres al matí. Quines còpies calen?"
    La del diumenge i les incrementals de dilluns i dimarts, en ordre.

??? question "3. Si una incremental intermèdia està malmesa, què es pot recuperar?"
    Fins a l'anterior. Les posteriors depenen d'ella i no es poden aplicar.

??? question "4. Per què copiar els fitxers d'un servidor en marxa no és vàlid?"
    Perquè cada fitxer es llegeix en un moment diferent i el conjunt no és coherent. Cal l'eina del motor o una instantània atòmica.

??? question "5. Quina diferència hi ha entre `COPY` i `\copy` a PostgreSQL?"
    `COPY` llegeix i escriu fitxers al servidor i necessita permisos especials. `\copy` ho fa a l'equip del client.

??? question "6. Exportes una taula canviant els noms per un número. És anònima?"
    Si algú conserva la relació entre número i persona, no: és pseudonimització i continua sent una dada personal.

??? question "7. Un error porta el codi `23503`. Què saps sense llegir-ne el text?"
    Que és de classe 23, integritat; en concret, una clau forana.

??? question "8. Què cal decidir abans del dia d'una migració, a més de com es fa?"
    Com es torna enrere: fins a quin moment, amb quines dades i qui ho decideix.
