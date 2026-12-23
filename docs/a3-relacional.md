# A3 · Model relacional i normalització

> **RA2.** Dissenya models lògics normalitzats interpretant diagrames d'entitat/relació.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [2. Disseny lògic de bases de dades](teoria/2-disseny-logic.md).

!!! abstract "A3 · Model relacional i normalització (12 h, setmanes 8–10)"
    - **Pt3** Esquema relacional del teu cas, normalitzat fins a 3FN, amb les regles d'integritat i les restriccions que no hi caben.
    - **Q3** Qüestionari de claus i normalització.
    - **Pe1** Prova del RA1 i del RA2 (setmana 10).

## 1. Vocabulari

| Model relacional | A la pràctica | Exemple |
| --- | --- | --- |
| Relació | Taula | `cursos` |
| Tupla | Fila | (`LNX01`, «Linux bàsic», 20) |
| Atribut | Columna | `hores` |
| Domini | Valors permesos | Enters més grans que 0 |
| Grau | Nombre de columnes | 3 |
| Cardinalitat | Nombre de files | 12 |

En una relació **no hi ha files repetides**, l'ordre no importa i cada casella té **un sol valor**.

!!! note "Dues «relacions» i dues «cardinalitats»"
    Al diagrama E/R, *relació* és el rombe i *cardinalitat* és 1:N. Al model relacional, *relació* és la taula i *cardinalitat*, el nombre
    de files. Pel context es distingeixen.

## 2. Claus

| Clau | Què és | Exemple |
| --- | --- | --- |
| **Candidata** | Conjunt mínim de columnes que identifica cada fila | `id`; també `correu` |
| **Primària** (PK) | La candidata que es tria | `id` |
| **Alternativa** | Una candidata que no s'ha triat | `correu` (serà `UNIQUE`) |
| **Forana** (FK) | Apunta a la clau d'una altra taula, o de la mateixa | `tutor_id` |
| Composta | Formada per més d'una columna | (`curs_codi`, `num`) |

**Natural o artificial?** Una clau natural (el codi del curs) ja existeix i té significat. Una d'artificial (`id`) no canvia mai. Evita fer
servir com a clau primària dades personals o que puguin canviar: ni el DNI ni el correu.

## 3. Del diagrama a les taules

| Al diagrama | A l'esquema relacional |
| --- | --- |
| Entitat | Una taula; l'atribut clau passa a PK |
| Atribut compost | Una columna per part |
| Atribut multivaluat | Una taula nova amb FK |
| Atribut derivat | No es desa: es calcula |
| Relació **1:N** | FK a la taula de la banda **N** |
| Relació **N:M** | Taula nova amb les dues FK, que juntes solen ser la PK |
| Relació **1:1** | FK en una de les dues taules, amb `UNIQUE` |
| Entitat **feble** | La seva PK inclou la FK de la forta |
| Relació **reflexiva** 1:N | FK a la mateixa taula |
| **Generalització** | Una sola taula amb columna de tipus, o una taula per subtipus amb la mateixa PK |

L'exemple de l'[A2](a2-entitat-relacio.md) queda així (PK en negreta, FK amb fletxa):

- persones (**id**, nom, correu, tutor_id → persones)
- cursos (**codi**, titol, hores)
- edicions (**curs_codi** → cursos, **num**, inici, fi, places)
- inscripcions (**persona_id** → persones, **(curs_codi, edicio_num)** → edicions, data_alta, nota)

## 4. Regles d'integritat

| Regla | Diu |
| --- | --- |
| **D'entitat** | La clau primària no pot ser nul·la ni repetir-se |
| **Referencial** | Una clau forana és nul·la o apunta a una fila que existeix |
| De domini | Cada valor ha de ser dels permesos |

Quan s'esborra o es modifica la fila apuntada, cal decidir què passa:

| Acció | Efecte | A l'exemple |
| --- | --- | --- |
| `RESTRICT` / `NO ACTION` | No ho deixa fer | No es pot esborrar un curs amb edicions |
| `CASCADE` | S'esborren també les files que hi apunten | Esborrar una persona n'esborra les inscripcions |
| `SET NULL` | La FK queda nul·la | Si se'n va el tutor, la persona queda sense tutor |

!!! danger "🔒 Seguretat: `CASCADE` esborra en silenci"
    Un sol `DELETE` pot endur-se milers de files d'altres taules. Fes servir `CASCADE` només quan la fila filla no té sentit sense la mare,
    i mai amb dades que calgui conservar per llei, com les factures.

## 5. Normalització

Normalitzar és repartir les columnes perquè **cada dada estigui en un sol lloc**. Es basa en les **dependències funcionals**: `A → B` vol dir
que, si saps A, saps B. Per exemple, `curs_codi → titol`.

Punt de partida, amb clau (`persona`, `curs`, `num`):

| persona | nom | telèfons | curs | num | títol | hores | formadora | ext. formadora | nota |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | Clara Font | 211, 690 | LNX01 | 1 | Linux bàsic | 20 | Anna | 104 | 8,5 |
| 10 | Iker Soto | 215 | LNX01 | 1 | Linux bàsic | 20 | Anna | 104 | 6,0 |

| Forma | Exigeix | Què falla | Solució |
| --- | --- | --- | --- |
| **1FN** | Un sol valor per casella i una clau | `telèfons` en té dos | Taula `telefons` (persona, telèfon) |
| **2FN** | 1FN, i tot depèn de **tota** la clau | `persona → nom`; `curs → títol, hores` | Taules `persones` i `cursos` |
| **3FN** | 2FN, i res depèn d'una columna que no és clau | `formadora → ext. formadora` | Taula `formadores` |
| **FNBC** | A l'esquerra de cada dependència, sempre una clau candidata | Casos rars amb claus que se solapen | Partir la taula |

Resultat: `persones`, `telefons`, `cursos`, `formadores`, `edicions` (amb la formadora) i `inscripcions` (amb la nota).

!!! tip "La frase per recordar-ho"
    Cada columna depèn de **la clau** (1FN), de **tota la clau** (2FN) i de **res més que la clau** (3FN).

**Fins on?** La 3FN és suficient gairebé sempre. **Desnormalitzar** (repetir una dada a propòsit) pot accelerar una consulta, però cal
justificar-ho per escrit i dir qui en manté les còpies iguals. Compte: desar el **preu** a la línia d'una factura no és redundància, perquè
és el preu d'aquell dia.

## 6. Restriccions que no caben a l'esquema

| Regla | On es resoldrà | Activitat |
| --- | --- | --- |
| Final ≥ inici | `CHECK` | [A4](a4-ddl.md) |
| Nota entre 0 i 10 | `CHECK` | [A4](a4-ddl.md) |
| No més inscrits que places | Transacció amb bloqueig, o disparador | [A7](a7-transaccions.md), 0377 |
| Un tutor no pot tenir més de tres persones | Aplicació, guió o disparador | [A8](a8-guions.md), 0377 |

Documenta-les amb aquestes quatre columnes: **regla, taules afectades, on es comprova i què passa si no es compleix**.

## 7. Comprovació

**Pt3:** esquema relacional en text i en diagrama de pota de gall; taula de claus candidates, primàries i foranes amb l'acció d'esborrat
raonada; normalització pas a pas del full de càlcul de l'A1, amb les dependències funcionals i la taula resultant de cada forma; llista de
restriccions que no caben a l'esquema.

Prova ràpida: per a cada columna que no és clau, digues de què depèn. Si no pots respondre «de la clau, sencera i de res més», encara no és 3FN.

## Autoavaluació

??? question "En una relació 1:N entre departament i empleat, a quina taula va la clau forana?"
    A `empleats`, la banda N. Si fos a `departaments`, caldria una columna per empleat.

??? question "Una taula té la clau primària d'una sola columna i és en 1FN. Pot incomplir la 2FN?"
    No. La 2FN parla de dependències d'una part de la clau, i una clau d'una columna no té parts.

??? question "comandes (**num**, client_id, nom_client, data). Què falla?"
    `client_id → nom_client`: una dependència transitiva. No és 3FN; el nom va a `clients`.

??? question "Per què una clau forana pot ser nul·la i una de primària no?"
    La primària identifica la fila: sense valor no hi ha identitat. La forana nul·la vol dir que encara no hi ha relació, per exemple una persona sense tutor.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2b Utilitza eines gràfiques per representar el disseny lògic. | 3, 7 |
| 2c Identifica les taules del disseny lògic. | 1, 3 |
| 2d Identifica els camps que formen part de les taules del disseny lògic. | 1, 3 |
| 2e Identifica les relacions entre les taules del disseny lògic. | 3 |
| 2f Defineix els camps clau. | 2, 3 |
| 2g Aplica regles d'integritat. | 4 |
| 2h Aplica regles de normalització fins a un nivell adequat. | 5 |
| 2i Identifica i documenta les restriccions que no poden plasmar-se al disseny lògic. | 6 |
