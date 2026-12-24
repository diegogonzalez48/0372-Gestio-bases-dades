# Teoria del currículum

Aquesta secció desenvolupa els **continguts oficials** del mòdul 0372 *Gestió de bases de dades* (currículum del CFGS ASIX, perfil professional en
ciberseguretat). Hi trobaràs els mateixos títols i la mateixa numeració que el currículum, explicats de manera general.

- **Teoria del currículum** (aquesta secció): conceptes, model relacional i SQL estàndard, amb les diferències entre els SGBD més habituals. Serveix per
  estudiar i per preparar les proves.
- **Guia del laboratori** (secció següent del menú): com es fa tot això amb els motors i les eines de l'aula, activitat per activitat.

Cada pàgina indica el resultat d'aprenentatge (RA) que treballa. Al final hi ha un apartat de **complements** per als criteris d'avaluació que no surten a
la llista de continguts; un **aprofundiment** amb casos, mesures i proves reals; **exercicis resolts**, i unes preguntes per repassar.

| Bloc de continguts | Resultat d'aprenentatge | Guia del laboratori |
| --- | --- | --- |
| [1. Sistemes d'emmagatzematge de la informació](1-sistemes-emmagatzematge.md) | RA1. Reconeix els elements de les bases de dades analitzant-ne les funcions i valorant la utilitat dels sistemes gestors. | [A1](../a1-sgbd.md) |
| [2. Disseny lògic de bases de dades](2-disseny-logic.md) | RA2. Dissenya models lògics normalitzats interpretant diagrames d'entitat/relació. | [A2](../a2-entitat-relacio.md), [A3](../a3-relacional.md) |
| [3. Disseny físic de bases de dades](3-disseny-fisic.md) | RA3. Realitza el disseny físic de bases de dades utilitzant assistents, eines gràfiques i el llenguatge de definició de dades. | [A4](../a4-ddl.md) |
| [4. Realització de consultes](4-consultes.md) | RA4. Consulta la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades. | [A5](../a5-consultes.md), [A6](../a6-composicions.md) |
| [5. Edició de les dades](5-edicio.md) | RA5. Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades. | [A7](../a7-transaccions.md) |
| [6. Construcció de guions](6-guions.md) | RA5 (criteri 5.5) | [A8](../a8-guions.md) |
| [7. Gestió de la seguretat de les dades](7-seguretat-dades.md) | RA6. Executa tasques d'assegurament de la informació, analitzant-les i aplicant mecanismes de salvaguarda i transferència. | [A9](../a9-copies.md) |

!!! note "Sobre els títols"
    Els títols reprodueixen els del currículum. Només s'han corregit errates evidents del text oficial (per exemple, «las base» al 3.1 o «sentencia» al 4.2).

## La base dels exemples

Els exemples fan servir una **biblioteca** inventada. El fitxer
[`exemples/biblioteca.sql`](https://github.com/diegogonzalez48/0372-Gestio-bases-dades/blob/main/exemples/biblioteca.sql) la crea a PostgreSQL, a MariaDB i a
SQLite.

| Taula | Files | Columnes |
| --- | --- | --- |
| `autors` | 4 | `id`, `nom`, `pais` |
| `llibres` | 7 | `id`, `titol`, `categoria`, `any_pub`, `preu` |
| `autories` | 8 | `llibre_id`, `autor_id` (qui ha escrit què) |
| `socis` | 4 | `id`, `nom`, `correu`, `alta`, `porta_id` (soci que el va convidar) |
| `prestecs` | 6 | `id`, `llibre_id`, `soci_id`, `sortida`, `retorn` |

## Convencions

- Els blocs sense motor al títol són **SQL estàndard** o funcionen igual a PostgreSQL i a MariaDB. Quan canvien, s'indica.
- Els resultats mostrats són de PostgreSQL.
- Els correus són del domini de documentació `example.org`.
