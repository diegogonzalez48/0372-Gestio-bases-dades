# A1 · Del full de càlcul al SGBD

> **RA1.** Reconeix els elements de les bases de dades analitzant-ne les funcions i valorant la utilitat dels sistemes gestors.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [1. Sistemes d'emmagatzematge de la informació](teoria/1-sistemes-emmagatzematge.md).

!!! abstract "A1 · Del full de càlcul al SGBD (12 h, setmanes 1–3)"
    - **Pt1** Informe que recomana un SGBD per a `empresa.lab`, amb els problemes del full de càlcul actual i el laboratori en marxa.
    - **Q1** Qüestionari de fitxers, models i SGBD. La prova **Pe1** (setmana 10) també avalua el RA1.

## 1. Què falla en un full de càlcul compartit

`empresa.lab` apunta els cursos interns en un full que toquen quatre persones:

| Nom | Correu | Curs | Hores | Inici | Tutora |
| --- | --- | --- | --- | --- | --- |
| Clara Font | clara.font@empresa.lab | Linux bàsic | 20 | 12/01/2027 | Anna Puig |
| Clara Font | clara.fnt@empresa.lab | SQL inicial | 30 | 2027-02-03 | Anna P. |
| Iker Soto | iker.soto@empresa.lab | Linux bàsic | 25 | 12/01/2027 | Anna Puig |

| Problema | On es veu | Conseqüència |
| --- | --- | --- |
| **Redundància** | El nom, el curs i les hores es repeteixen | Cal canviar la mateixa dada a molts llocs |
| **Inconsistència** | «Linux bàsic» té 20 h i també 25 h | Ningú no sap quina és la bona |
| **Cap control** | Dos formats de data i un correu mal escrit | Els filtres i els càlculs fallen sense avisar |
| **Accés simultani** | Dues persones desen alhora | Es perden els canvis d'una de les dues |
| **Permisos** | Qui obre el full ho veu tot | Dades personals a la vista de tothom |

## 2. Fitxers: plans, indexats i d'accés directe

| Tipus | Com es troba un registre | Exemple |
| --- | --- | --- |
| **Pla** o seqüencial | Llegint des del principi | CSV, registres de text |
| **Indexat** | Un índex ordenat diu on és cada clau | L'índex d'un llibre; els índexs d'una base de dades |
| **D'accés directe** | Una fórmula (*hash*) dona la posició a partir de la clau | Taules *hash* |

```bash
$ grep 'iker.soto' formacio.csv      # fitxer pla: es llegeix tot el fitxer, línia a línia
```

Un SGBD desa les dades en fitxers, però se n'ocupa ell: tu demanes dades, no posicions.

## 3. Tipus de bases de dades segons el model

| Model | Com organitza les dades | Quan encaixa | Exemples |
| --- | --- | --- | --- |
| Jeràrquic | Arbre: cada element té un sol pare | Sistemes antics; directoris LDAP | IMS |
| En xarxa | Graf amb punters entre registres | Històric | IDMS |
| **Relacional** | Taules relacionades per valors | Gestió: persones, factures, inventari | PostgreSQL, MariaDB, SQL Server, Oracle |
| Orientat a objectes | Objectes amb atributs i mètodes | Poc habitual avui | ObjectDB |
| Documental | Documents JSON | Dades amb estructura variable | MongoDB |
| Clau-valor | Una clau, un valor | Memòria cau, sessions web | Valkey, Redis |
| De columnes amples | Files amb columnes variables, repartides en nodes | Volums molt grans d'escriptures | Cassandra |
| De grafs | Nodes i relacions | Xarxes socials, rutes d'atac | Neo4j |
| **Vectorial** | Vectors numèrics; busca per semblança | Cerca semàntica i assistents d'IA | pgvector (extensió de PostgreSQL) |

!!! note "NoSQL no vol dir «millor»"
    Molts SGBD relacionals també desen JSON. Si les dades tenen relacions clares i regles, comença pel model relacional.

## 4. Segons on és la informació

| Ubicació | Avantatge | Inconvenient |
| --- | --- | --- |
| **Centralitzada** | Fàcil d'administrar i de copiar | Si cau, cau tot |
| **Distribuïda** | Aguanta la caiguda d'un node i reparteix la càrrega | Més complexa; cal coordinar els canvis |
| **Al núvol** (servei gestionat) | El proveïdor fa còpies i actualitzacions | Cost, dependència i cal saber en quin país són les dades |

En una base distribuïda, la **fragmentació** reparteix les dades (per files o per columnes) i la **replicació** en guarda més d'una
còpia. Es treballen a fons a 0377.

## 5. Què fa un SGBD

Un **sistema gestor de bases de dades** (SGBD) és el programa que es posa entre les aplicacions i els fitxers. Garanteix la
integritat, l'accés simultani, la seguretat i la recuperació després d'una fallada.

| Component | Funció |
| --- | --- |
| Analitzador i **optimitzador** | Entén la consulta i en tria el camí més barat |
| **Motor d'emmagatzematge** | Llegeix i escriu les pàgines de dades al disc |
| **Gestor de transaccions** | Fa que un grup de canvis s'apliqui tot o gens |
| **Registre de transaccions** | Anota els canvis abans d'aplicar-los; serveix per recuperar-se d'un tall |
| **Diccionari de dades** | Descriu les taules, les columnes, les regles i els usuaris |
| Control d'accés | Decideix qui pot fer què |

| Llenguatge | Ordres | Per a què | On es treballa |
| --- | --- | --- | --- |
| **DDL** (definició) | `CREATE`, `ALTER`, `DROP` | Crear l'estructura | [A4](a4-ddl.md) |
| **DML** (manipulació) | `SELECT`, `INSERT`, `UPDATE`, `DELETE` | Consultar i canviar dades | [A5](a5-consultes.md)–[A7](a7-transaccions.md) |
| **TCL** (transaccions) | `COMMIT`, `ROLLBACK`, `SAVEPOINT` | Confirmar o desfer | [A7](a7-transaccions.md) |
| **DCL** (control) | `GRANT`, `REVOKE` | Donar i treure permisos | 0377 |

**Qui la fa servir:** l'administrador (DBA), qui la dissenya, qui programa aplicacions i l'usuari final, que normalment no
veu mai l'SQL.

## 6. Els tres nivells ANSI/SPARC

| Nivell | Què descriu | Exemple |
| --- | --- | --- |
| **Extern** | El que veu cada usuari | Recursos humans veu el sou; suport, no |
| **Conceptual** | Totes les taules i les relacions | L'esquema de l'[A3](a3-relacional.md) |
| **Intern** | Com es desa al disc | Fitxers, pàgines, índexs |

- **Independència física**: pots moure els fitxers a un altre disc sense tocar les consultes.
- **Independència lògica**: pots afegir una columna sense trencar les aplicacions que no la fan servir.

## 7. Com es classifiquen i com se'n tria un

| SGBD | Llicència | Tipus | Punt fort |
| --- | --- | --- | --- |
| **PostgreSQL** | Lliure (PostgreSQL License) | Client/servidor | Estricte amb les regles i molt complet |
| **MariaDB** | Lliure (GPLv2) | Client/servidor | Molt present en webs; parent de MySQL |
| MySQL | Doble: GPLv2 i comercial (Oracle) | Client/servidor | Molt estès |
| **SQLite** | Domini públic | **Incrustat**: un sol fitxer | Mòbils, navegadors, proves |
| SQL Server | Propietària (edició Express gratuïta) | Client/servidor | Entorns Microsoft |
| Oracle Database | Propietària (edició Free gratuïta) | Client/servidor | Grans organitzacions |

Preguntes per triar-lo:

1. Quantes persones o aplicacions hi escriuen alhora?
2. Quina llicència i quin suport ens podem permetre?
3. **Fins quan té suport la versió?** Una versió sense suport no rep pegats de seguretat.
4. Qui l'administrarà, i què ja coneix?

| Versió del curs | Suport fins al |
| --- | --- |
| PostgreSQL 18 | [14/11/2030](https://www.postgresql.org/support/versioning/) |
| MariaDB 11.8 LTS (comunitat) | [4/6/2028](https://mariadb.org/about/#maintenance-policy) |

## 8. Engegar el laboratori

Segueix [Laboratori i normes](laboratori.md) i entra als dos motors. Aquestes ordres et diuen on ets:

<!-- prova: pg ma -->
```sql title="PostgreSQL i MariaDB"
SELECT version();
```

=== "PostgreSQL"

    ```text
    empresa=# \conninfo      -- a quin servidor i amb quin usuari
    empresa=# \l             -- bases de dades
    empresa=# \dt            -- taules
    empresa=# \d empleats    -- columnes i regles d'una taula
    ```

=== "MariaDB"

    ```text
    MariaDB [empresa]> status
    MariaDB [empresa]> SHOW DATABASES;
    MariaDB [empresa]> SHOW TABLES;
    MariaDB [empresa]> DESCRIBE empleats;
    ```

!!! danger "🔒 Seguretat: qui pot arribar al port?"
    ```bash
    $ ss -ltn | grep -E ':(5432|3306)'
    ```
    Hi ha de sortir `127.0.0.1:5432` i `127.0.0.1:3306`. Si hi surt `0.0.0.0`, tota la xarxa de l'aula pot provar
    contrasenyes contra la teva base.

## 9. Comprovació

**Pt1:** taula de problemes del full de càlcul amb un exemple real de cadascun; comparació de tres SGBD amb llicència, tipus i data de
fi de suport (amb la font); recomanació raonada en mitja pàgina; captures de la connexió als dos motors amb el client i amb
DBeaver, i sortida de `ss` que demostra que els ports només són locals.

## Autoavaluació

??? question "Quina diferència hi ha entre una base de dades i un SGBD?"
    La base de dades són les dades i la seva estructura. L'SGBD és el programa que les gestiona. PostgreSQL és un SGBD; `empresa` és una base de dades.

??? question "Per què la redundància porta a la inconsistència?"
    Si una dada és a dos llocs, tard o d'hora se'n canvia només un, i aleshores es contradiuen.

??? question "Una aplicació de mòbil ha de desar dades sense connexió. Quin SGBD hi encaixa?"
    SQLite: és incrustat, no necessita servidor i ho desa tot en un fitxer.

??? question "Canvies la base de dades a un disc nou i les consultes funcionen igual. Com se'n diu, d'això?"
    Independència física de les dades: canvia el nivell intern i no el conceptual.

??? question "Per què no n'hi ha prou que un SGBD sigui gratuït?"
    Cal mirar també el suport de la versió, els coneixements de l'equip i els requisits. Una versió sense pegats surt cara.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 1a Analitza els diferents sistemes lògics d'emmagatzematge i les seves funcions. | 1, 2 |
| 1b* Identifica els diferents tipus de bases de dades segons el model de dades utilitzat (relacional, documental, clau-valor, de grafs, vectorial). | 3 |
| 1c Identifica els diferents tipus de bases de dades en funció de la ubicació de la informació. | 4 |
| 1d Reconeix la utilitat d'un sistema gestor de bases de dades. | 1, 5 |
| 1e Descriu la funció de cadascun dels elements d'un sistema gestor de bases de dades. | 5, 6 |
| 1f Classifica els sistemes gestors de bases de dades. | 7 |
