# 2. Disseny lògic de bases de dades

<!-- base: biblioteca -->

!!! abstract "Resultat d'aprenentatge"
    **RA2.** Dissenya models lògics normalitzats interpretant diagrames d'entitat/relació.

    Criteris d'avaluació: 2.1 simbolisme dels diagrames E/R · 2.2 eines gràfiques · 2.3 taules · 2.4 camps · 2.5 relacions · 2.6 camps clau · 2.7 regles
    d'integritat · 2.8 normalització · 2.9 restriccions que no es poden plasmar.

    A la pràctica: [Guia del laboratori · A2](../a2-entitat-relacio.md) i [A3](../a3-relacional.md).

## 2.1 Model de dades

### Les fases del disseny

Dissenyar una base de dades és passar de la realitat a unes taules, en tres passos:

| Fase | Entrada | Resultat | Depèn de l'SGBD? |
| --- | --- | --- | --- |
| **Conceptual** | Entrevistes i documents | Diagrama entitat/relació | No |
| **Lògica** | Diagrama E/R | Esquema relacional normalitzat | Només del model (relacional) |
| **Física** | Esquema relacional | Taules, tipus, índexs, fitxers | Sí |

Separar-les permet discutir el disseny amb qui coneix el negoci abans d'escriure cap ordre. Corregir un error al diagrama costa minuts; corregir-lo quan hi ha
dades i aplicacions, setmanes.

### Què té un model de dades

- **Part estructural**: amb quins elements es representa la realitat (entitats, taules).
- **Part d'integritat**: quines condicions han de complir (claus, dominis).
- **Part de manipulació**: quines operacions s'hi poden fer. El model E/R no en té: només descriu.

### L'anàlisi de requisits

Les fonts són les persones, els formularis i fulls de càlcul actuals i la normativa. El resultat és una llista de **regles de negoci**: frases curtes, verificables i
sense ambigüitat.

| Frase recollida | Regla de negoci |
| --- | --- |
| «Deixem llibres als socis» | Un soci pot tenir diversos préstecs; un préstec és d'un sol soci i d'un sol llibre |
| «A vegades hi ha més d'un autor» | Un llibre té un o més autors; un autor pot tenir diversos llibres |
| «Normalment el tornen en quinze dies» | Falta aclarir-ho: és un límit o un costum? |

Les paraules *normalment*, *a vegades* i *més o menys* indiquen una pregunta pendent.

## 2.2 La representació del problema: els diagrames E/R, entitats i relacions. Cardinalitat. Debilitat

El model **entitat/relació** (Peter Chen, 1976) representa la realitat amb entitats, atributs i relacions.

### Entitats i atributs

Una **entitat** és un tipus d'objecte del qual es volen desar dades: `LLIBRE`. Cada llibre concret n'és una **ocurrència**. Es representa amb un rectangle i es
posa en singular.

Un **atribut** és una propietat de l'entitat. Cada atribut pren valors d'un **domini**: l'any és un enter; el preu, un nombre positiu amb dos decimals.

| Tipus d'atribut | Definició | Exemple | Símbol de Chen |
| --- | --- | --- | --- |
| Simple | No es divideix | any | El·lipse |
| Compost | Es divideix en parts | adreça: carrer, número, codi postal | El·lipse amb el·lipses |
| Monovaluat | Un valor per ocurrència | títol | El·lipse |
| Multivaluat | Diversos valors | telèfons | El·lipse doble |
| Derivat | Es calcula | dies de préstec | El·lipse discontínua |
| Obligatori / opcional | Ha de tenir valor o no | títol / correu | S'indica amb text |
| Clau o identificador | Distingeix cada ocurrència | número de soci | Nom subratllat |

### Relacions

Una **relació** (o interrelació) és una associació entre entitats: `SOCI` *agafa* `LLIBRE`. Es dibuixa amb un rombe. Té:

- **Grau**: nombre d'entitats que hi participen. Reflexiva o unària (1), binària (2), ternària (3).
- **Rol**: el paper de cada entitat. És imprescindible escriure'l a les reflexives: el soci que convida i el soci convidat.
- **Atributs propis**: dades que no són de cap de les entitats per separat, com la data de sortida del préstec.

### Cardinalitat

[![1:N amb una clau forana, N:M amb una taula nova i 1:1 amb una clau forana única](../assets/images/cardinalitat.svg){ width="800" loading=lazy }](../assets/images/cardinalitat.svg)

La **cardinalitat** diu amb quantes ocurrències d'una entitat es pot relacionar una ocurrència de l'altra. S'expressa amb el mínim i el màxim.

| Notació | Significat | Participació |
| --- | --- | --- |
| (0,1) | Cap o una | Opcional |
| (1,1) | Una i només una | Obligatòria |
| (0,N) | Cap, una o moltes | Opcional |
| (1,N) | Una o moltes | Obligatòria |

Amb els màxims de cada banda es classifica la relació:

| Tipus | Exemple |
| --- | --- |
| **1:1** | Un país té una capital; una capital ho és d'un país |
| **1:N** | Una editorial publica molts llibres; un llibre és d'una editorial |
| **N:M** | Un llibre té diversos autors; un autor, diversos llibres |

**Com es determina.** Fixa **una** ocurrència d'una banda i pregunta quantes n'hi pot haver a l'altra. Després, al revés. Exemple amb soci i llibre:

1. Un soci, quants llibres agafa al llarg del temps? De zero a molts: (0,N).
2. Un llibre, quants socis l'agafen al llarg del temps? De zero a molts: (0,N).
3. La relació és N:M.

El temps importa. «Un llibre, qui el té **ara**?» té una altra resposta: zero o un soci. Si es vol l'historial, la relació és N:M; si només interessa la situació
actual, 1:N. Aquesta pregunta s'ha de fer al client.

!!! warning "Cada notació posa els números en un lloc"
    En la notació de Chen, el màxim s'escriu al costat de l'entitat que es compta. En altres notacions amb (mínim, màxim), s'escriu al costat de l'entitat fixada, i
    queda just al contrari. Abans de llegir un diagrama, busca una relació que coneguis i mira quin conveni segueix.

### Debilitat

Una entitat és **feble** quan depèn d'una altra, la **forta**:

| Dependència | Què vol dir | Exemple |
| --- | --- | --- |
| **D'existència** | Sense la forta no té sentit, però té clau pròpia | Un préstec sense soci |
| **D'identificació** | A més, la seva clau no és suficient sola | El capítol 3 d'un llibre |

Es dibuixa amb un rectangle doble i la relació que la identifica, amb un rombe doble. El número de capítol és una **clau parcial** o discriminador: la clau completa és
(llibre, número).

### Relacions ternàries

Una relació ternària associa tres entitats **alhora**. Exemple: un docent imparteix una matèria a un grup. No equival a tres relacions binàries. Si se sap que l'Anna fa
Xarxes, que l'Anna té el grup A i que el grup A fa Xarxes, encara no se sap si és l'Anna qui fa Xarxes **al grup A**.

Per trobar-ne la cardinalitat es fixen **dues** entitats i es compta la tercera: donats una matèria i un grup, quants docents? Si és un, la clau de la relació és
(matèria, grup).

### Notacions

| | Chen | Pota de gall (*crow's foot*) | UML |
| --- | --- | --- | --- |
| Entitat | Rectangle | Rectangle amb els atributs a dins | Classe |
| Relació | Rombe | Línia | Associació |
| Atributs de la relació | El·lipses al rombe | Cal una entitat intermèdia | Classe associativa |
| N:M | Es pot dibuixar | Es pot dibuixar, però sovint ja es parteix | Es pot dibuixar |
| Ús | Ensenyament i anàlisi | Eines de bases de dades | Enginyeria del programari |

Els símbols de la pota de gall i un exemple complet en les dues notacions són a la [Guia del laboratori · A2](../a2-entitat-relacio.md).

### Errors freqüents als diagrames

- **Entitat «Sistema» o «Empresa»** relacionada amb tot: si només n'hi ha una ocurrència, no és una entitat.
- **Atribut que és una entitat**: `editorial` com a text dins de llibre, quan l'editorial té adreça i telèfon.
- **Clau forana dibuixada com a atribut**: `id_soci` dins de `PRÉSTEC`. La relació ja ho diu.
- **Relació redundant**: es pot deduir recorrent-ne d'altres. Si un llibre és d'una editorial i l'editorial és d'un país, no cal relacionar llibre i país.
- **Trampa de connexió**: dues relacions 1:N que surten de la mateixa entitat no permeten saber la relació entre les dues entitats «filles».

## 2.3 El model E/R ampliat

El model ampliat (EER) hi afegeix conceptes per a casos que l'original no expressa bé.

### Generalització i especialització

Una **superentitat** recull el que és comú i les **subentitats**, el que és propi. Les subentitats **hereten** els atributs, la clau i les relacions.

```text
                   MATERIAL (codi, títol, any)
                          △
          ┌───────────────┼───────────────┐
   LLIBRE (ISBN,     REVISTA (número,   DVD (durada)
     pàgines)           periodicitat)
```

- **Generalitzar** és anar de baix a dalt: es descobreix que tres entitats comparteixen atributs.
- **Especialitzar** és anar de dalt a baix: es veu que algunes ocurrències tenen dades pròpies.

Dues restriccions defineixen la jerarquia:

| | Exclusiva (disjunta) | Solapada |
| --- | --- | --- |
| **Total** | Tot material és exactament d'un tipus | Tota persona és soci, treballadora o les dues coses |
| **Parcial** | Pot ser d'un tipus o de cap | Pot ser de cap, d'un o de diversos |

### Agregació

Permet que una **relació** participi en una altra relació. Exemple: un soci fa una *reserva* d'un llibre, i sobre aquella reserva concreta s'envia un *avís*. L'avís no és
del soci ni del llibre, sinó de la reserva.

### Altres restriccions entre relacions

| Restricció | Exemple |
| --- | --- |
| **Exclusió** | Un exemplar es presta o es consulta a sala, no les dues coses alhora |
| **Inclusió** | Per ressenyar un llibre, el soci l'ha d'haver agafat abans |
| **Ordre temporal** | El retorn és posterior a la sortida |

Moltes d'aquestes restriccions s'han de documentar amb text ([complements](#complements-per-als-criteris-davaluacio)).

## 2.4 El model relacional: terminologia del model relacional. Característiques d'una relació. Claus primàries i claus foranes

El model **relacional** (Edgar F. Codd, 1970) es basa en la teoria de conjunts: una relació és un conjunt de tuples.

### Terminologia

| Terme formal | Terme pràctic | A `llibres` |
| --- | --- | --- |
| Relació | Taula | `llibres` |
| Atribut | Columna, camp | `titol` |
| Tupla | Fila, registre | El llibre 6 |
| Domini | Conjunt de valors vàlids | Preus ≥ 0 amb dos decimals |
| Grau | Nombre d'atributs | 5 |
| Cardinalitat | Nombre de tuples | 7 |
| Esquema de relació | Capçalera | llibres (**id**, titol, categoria, any_pub, preu) |

### Característiques d'una relació

1. Cada relació té un nom diferent dins de l'esquema.
2. **No hi ha tuples repetides**, perquè és un conjunt.
3. L'**ordre de les tuples no importa**.
4. L'ordre dels atributs tampoc: s'hi accedeix pel nom.
5. Cada valor és **atòmic**: un sol valor per casella.
6. Tots els valors d'un atribut són del mateix domini.

SQL és menys estricte: una taula sense clau primària pot tenir files repetides, i una consulta també pot tornar-ne.

### El valor nul

`NULL` indica absència de valor. Pot voler dir *desconegut* (no sabem el país de l'autor), *no aplicable* (la data de retorn d'un llibre que encara és fora) o *no
informat*. No és zero ni text buit, i dos nuls no són iguals.

### Tipus de claus

| Clau | Definició |
| --- | --- |
| **Superclau** | Qualsevol conjunt d'atributs que identifica cada tupla, encara que en sobrin |
| **Candidata** | Superclau **mínima**: si se'n treu un atribut, deixa d'identificar |
| **Primària** (PK) | La candidata triada |
| **Alternativa** | Les candidates no triades |
| **Forana** (FK) | Atributs que fan referència a una clau candidata d'una altra relació, o de la mateixa |

Exemple amb `socis (id, nom, correu, alta)`, si el correu fos obligatori:

- Superclaus: {id}, {correu}, {id, nom}, {id, nom, alta}…
- Candidates: {id} i {correu}. El conjunt {id, nom} no ho és, perquè sobra `nom`.
- Primària: {id}. Alternativa: {correu}.

**Criteris per triar la primària:** que no canviï, que sigui curta, que sempre tingui valor i que no reveli dades personals. Si cap candidata natural els compleix, es
crea una clau **artificial** o subrogada.

La clau forana pot tenir un nom diferent del de la clau a la qual apunta, però el domini ha de ser el mateix. Pot ser nul·la si la relació és opcional, i pot formar part
de la clau primària.

### Regles d'integritat

- **Integritat d'entitat**: cap atribut de la clau primària pot ser nul.
- **Integritat referencial**: tota clau forana és nul·la o coincideix amb un valor existent de la clau referenciada.
- **Integritat de domini**: cada valor pertany al domini de l'atribut.
- **Integritat definida per l'usuari**: regles pròpies del negoci.

Per mantenir la integritat referencial quan s'esborra o es modifica la tupla referenciada:

| Política | Comportament |
| --- | --- |
| No acció / restricció | Es rebutja l'operació |
| Cascada | Es propaga a les tuples que la referencien |
| Posar nul | La clau forana passa a nul·la |
| Valor per defecte | Pren un valor definit prèviament |

### Àlgebra relacional

És la base teòrica del SQL: operacions que prenen relacions i tornen relacions.

| Operació | Símbol | Què fa | En SQL |
| --- | --- | --- | --- |
| Selecció | σ | Tria files | `WHERE` |
| Projecció | π | Tria columnes | `SELECT DISTINCT a, b` |
| Unió | ∪ | Files de les dues | `UNION` |
| Intersecció | ∩ | Files comunes | `INTERSECT` |
| Diferència | − | Files de la primera que no són a la segona | `EXCEPT` |
| Producte cartesià | × | Totes les combinacions | `CROSS JOIN` |
| Composició | ⋈ | Producte i selecció | `JOIN … ON` |

«Títols dels llibres de xarxes» s'escriu π *titol* (σ *categoria = 'xarxes'* (llibres)).

## 2.5 Pas del diagrama E/R al model relacional

### Regles bàsiques

**1. Entitat forta** → una taula. Els atributs simples són columnes i l'identificador, clau primària. Els compostos es desglossen. Els derivats no es desen, tret que
hi hagi una raó de rendiment.

**2. Atribut multivaluat** → una taula nova amb la clau de l'entitat i el valor: telefons (**soci_id** → socis, **telefon**).

**3. Relació 1:N** → la clau de la banda 1 passa com a clau forana a la taula de la banda N. Els atributs de la relació també hi van.

**4. Relació N:M** → una taula nova amb les dues claus foranes. La clau primària sol ser la combinació de totes dues. Si la mateixa parella es pot repetir (un soci
agafa el mateix llibre dues vegades), cal afegir-hi la data o una clau artificial.

**5. Relació 1:1** → clau forana amb restricció d'unicitat en una de les taules. Es posa a la banda amb participació **obligatòria**, per evitar nuls. Si és
obligatòria a totes dues, també es poden fusionar en una sola taula.

**6. Entitat feble d'identificació** → la clau primària és la de la forta més la clau parcial: capitols (**llibre_id** → llibres, **num**, titol).

**7. Relació reflexiva** → com les anteriors, però la clau forana apunta a la mateixa taula. 1:N: `porta_id` dins de `socis`. N:M: taula nova amb dues claus foranes cap a la
mateixa taula, amb noms de rol diferents.

**8. Relació ternària** → una taula amb tres claus foranes. La clau primària depèn de les cardinalitats: si amb matèria i grup hi ha un sol docent, és (**matèria**, **grup**).

### Resum de relacions 1:N segons la participació

| Banda N | Clau forana |
| --- | --- |
| Obligatòria (1,1): tot préstec és d'un soci | `NOT NULL` |
| Opcional (0,1): un soci pot no tenir padrí | Admet nuls |

El mínim de l'altra banda (tot llibre té **com a mínim** un autor) no es pot expressar amb claus: s'ha de documentar.

### Generalitzacions

| Opció | Com queda | Convé quan |
| --- | --- | --- |
| **Una sola taula** | Tots els atributs més una columna `tipus` | Els subtipus tenen pocs atributs propis. Hi haurà nuls |
| **Una taula per subtipus** | Cada una amb els atributs comuns i els propis | La jerarquia és total i exclusiva, i rarament es consulten tots junts |
| **Superentitat i subentitats** | Taula comuna i una per subtipus amb la mateixa clau, que també és forana | Hi ha molts atributs propis o relacions diferents |

### Exemple complet

Diagrama: `AUTOR` (0,N) *escriu* (1,N) `LLIBRE`; `SOCI` (0,N) *agafa en préstec* (0,N) `LLIBRE`, amb sortida i retorn; `SOCI` (0,1) *convida* (0,N) `SOCI`.

| Element | Regla | Resultat |
| --- | --- | --- |
| Autor, llibre, soci | 1 | Tres taules |
| Escriu (N:M) | 4 | autories (**llibre_id** → llibres, **autor_id** → autors) |
| Agafa en préstec (N:M amb repetició) | 4 | prestecs (**id**, llibre_id → llibres, soci_id → socis, sortida, retorn) |
| Convida (reflexiva 1:N) | 7 | `porta_id` → socis, dins de `socis`, amb nuls |

És l'esquema de la base d'exemple d'aquesta secció.

## 2.6 Normalització

### Per què: les anomalies

Una taula mal dissenyada funciona, però dona problemes en modificar-la:

| soci_id | soci | llibre_id | titol | editorial | tel_editorial | sortida |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Berta Coll | 2 | SQL pas a pas | Node | 555 010 | 10/01 |
| 2 | Hugo Pons | 1 | Introducció a les xarxes | Node | 555 010 | 12/01 |
| 2 | Hugo Pons | 2 | SQL pas a pas | Node | 555 010 | 03/02 |

- **Anomalia d'inserció**: no es pot donar d'alta un llibre fins que algú l'agafa.
- **Anomalia de modificació**: si l'editorial canvia de telèfon, cal canviar moltes files. Si se n'oblida una, hi ha contradicció.
- **Anomalia d'esborrat**: si s'esborra el préstec de la Berta, es perd tot el que se sabia d'ella.

**Normalitzar** és descompondre una taula en altres de més petites que no tinguin aquestes anomalies, sense perdre informació.

### Dependències funcionals

**B depèn funcionalment d'A** (A → B) si a cada valor d'A li correspon un sol valor de B. A és el **determinant**.

- `soci_id → soci`: sabent el número, se sap el nom.
- `soci → soci_id` **no** es compleix: hi pot haver dues persones amb el mateix nom.

Les dependències surten del significat, no de les dades. Que ara no hi hagi dos noms repetits no demostra res.

| Tipus | Definició | Exemple |
| --- | --- | --- |
| **Completa** | Depèn de tot el determinant i no d'una part | (soci_id, llibre_id, sortida) → retorn |
| **Parcial** | Depèn d'una part de la clau | soci_id → soci |
| **Transitiva** | Depèn a través d'un atribut que no és clau | llibre_id → editorial → tel_editorial |

### Primera forma normal (1FN)

Una relació és en 1FN si tots els valors són atòmics i no hi ha grups repetitius.

Incompleixen la 1FN: una casella amb «555 010, 555 011»; tres columnes `telefon1`, `telefon2`, `telefon3`.

**Solució:** una fila per valor en una taula a part.

### Segona forma normal (2FN)

És en 1FN i tot atribut que no forma part de la clau depèn de **tota** la clau.

A la taula d'exemple, amb clau (soci_id, llibre_id, sortida), hi ha dependències parcials: `soci_id → soci` i `llibre_id → titol, editorial, tel_editorial`.

**Solució:** una taula per a cada determinant.

- socis (**soci_id**, soci)
- llibres (**llibre_id**, titol, editorial, tel_editorial)
- prestecs (**soci_id**, **llibre_id**, **sortida**)

### Tercera forma normal (3FN)

És en 2FN i cap atribut no clau depèn transitivament de la clau.

A `llibres` encara hi ha `editorial → tel_editorial`.

**Solució:**

- llibres (**llibre_id**, titol, editorial_id → editorials)
- editorials (**editorial_id**, nom, telefon)

### Forma normal de Boyce-Codd (FNBC)

És en 3FN i **tot determinant és una clau candidata**. Només difereix de la 3FN quan hi ha claus candidates compostes que se solapen.

Exemple: tutories (alumne, matèria, docent), on cada docent fa **una sola** matèria i cada alumne té un sol docent per matèria.

- Claus candidates: (alumne, matèria) i (alumne, docent).
- `docent → matèria`, però `docent` no és clau candidata. És en 3FN i no en FNBC.
- Es descompon en docents (**docent**, matèria) i tutories (**alumne**, **docent**).

El preu és que ara la regla «un sol docent per alumne i matèria» no la garanteix cap clau. Per això de vegades es prefereix quedar-se en 3FN.

### Quarta i cinquena

La **4FN** elimina les dependències **multivaluades**: si una autora té diversos idiomes i diversos premis, independents entre si, posar-los a la mateixa taula obliga a
combinar-los tots amb tots. Van en dues taules. La **5FN** tracta casos encara més rars, en què una taula s'ha de descompondre en tres o més.

### Procediment pràctic

1. Escriu la taula de partida i tria la clau.
2. Fes la llista de dependències funcionals.
3. Treu els grups repetitius → 1FN.
4. Treu el que depèn d'una part de la clau → 2FN.
5. Treu el que depèn d'un atribut no clau → 3FN.
6. Comprova que, tornant a unir les taules, surten exactament les files originals (**descomposició sense pèrdua**). Passa quan les columnes comunes són clau d'una de les
   dues taules.

### Desnormalització

És introduir redundància expressament per evitar composicions costoses, per exemple desar el nombre total de préstecs a la fitxa del llibre. Només es justifica si:

- s'ha **mesurat** un problema de rendiment,
- hi ha un mecanisme que manté la dada al dia, i
- queda documentat.

No s'ha de confondre amb desar **dades històriques**. L'import d'una multa el dia que es va posar no és redundant amb la tarifa actual: són fets diferents.

## Complements per als criteris d'avaluació

### Eines gràfiques per al disseny (criteri 2.2)

| Tipus d'eina | Exemples | Aporta |
| --- | --- | --- |
| Dibuix general | draw.io, Dia | Qualsevol notació, sense comprovar res |
| Modelatge de bases de dades | pgModeler, MySQL Workbench | Generen l'SQL a partir del diagrama |
| Client amb diagrames | DBeaver, pgAdmin | Dibuixen el diagrama d'una base existent (**enginyeria inversa**) |
| Text a diagrama | DBML, PlantUML | El disseny es desa com a codi i es veuen els canvis |

### Restriccions que no es poden plasmar al disseny lògic (criteri 2.9)

El model relacional expressa claus, unicitat, nuls i dominis. La resta s'ha d'escriure a la documentació:

| Tipus | Exemple | Mecanisme possible |
| --- | --- | --- |
| Entre columnes d'una fila | retorn ≥ sortida | `CHECK` |
| Entre files de la mateixa taula | Un llibre no pot tenir dos préstecs oberts | Índex únic parcial, disparador |
| Entre taules | Un soci amb una multa no pot agafar llibres | Disparador, transacció |
| Participació mínima | Tot llibre té com a mínim un autor | Transacció, comprovació periòdica |
| De transició | Un sou no pot baixar | Disparador |
| De temps | No es pot fer un préstec en dia festiu | Aplicació |

Model de fitxa:

> **R-07.** Un llibre no pot tenir més d'un préstec sense retorn. *Taules:* prestecs. *Es comprova a:* base de dades (índex únic parcial). *Si no es compleix:* es
> rebutja el préstec amb el missatge «Llibre no disponible».

## Aprofundiment

### Del formulari al diagrama

Un taller mecànic porta aquest full:

> **Full 1042** · 03/02/2027 · Matrícula 1234 BCD · Client: Joana Pi, 555 0123 · Feines: canvi d'oli (0,5 h, en Pol), frens davant (2 h, la Rut) · Peces: filtre ×1 a 12 €, pastilles ×2 a 35 €

| El que es llegeix | Què és | Per què |
| --- | --- | --- |
| Full 1042 | Entitat **REPARACIÓ** | Té número, data i relacions |
| Matrícula | Entitat **VEHICLE** | Torna altres vegades |
| Client | Entitat **CLIENT** | Pot tenir diversos vehicles |
| En Pol, la Rut | Entitat **MECÀNIC** | |
| 0,5 h | Atribut de la **relació** mecànic–reparació | No és del Pol ni de la reparació, sinó de tots dos |
| Filtre, pastilles | Entitat **PEÇA** | |
| ×2 a 35 € | Atributs de la relació reparació–peça | El preu és el d'**aquell dia** |

Preguntes que cal fer abans de dibuixar: un vehicle pot canviar de client? Si es ven, de qui són les reparacions antigues? Poden dos mecànics fer la mateixa feina? Cap formulari ho diu.

Resultat relacional:

- clients (**id**, nom, telefon)
- vehicles (**matricula**, client_id → clients)
- reparacions (**id**, matricula → vehicles, data)
- mecanics (**id**, nom)
- feines (**reparacio_id** → reparacions, **num**, descripcio, mecanic_id → mecanics, hores)
- peces (**id**, nom, preu_actual)
- peces_usades (**reparacio_id** → reparacions, **peca_id** → peces, quantitat, **preu_unitari**)

`feines` és una entitat **feble**: la feina 1 només vol dir alguna cosa dins d'una reparació.

### El preu que canvia el passat

Si `peces_usades` no desés el preu i es consultés `peces.preu_actual`, pujar una tarifa canviaria **totes les factures antigues**. No és redundància: són dos fets, «quant val avui» i «quant es va cobrar».

La mateixa trampa surt amb l'adreça d'enviament d'una comanda, l'IVA d'una factura i el nom del càrrec en un contracte.

### Descompondre sense perdre ni inventar

Partim d'una taula sense normalitzar:

<!-- prova: pg ma -->
```sql title="Una taula amb dependències parcials i transitives"
CREATE TABLE tot (soci_id INT, soci VARCHAR(30), llibre_id INT, titol VARCHAR(40), editorial VARCHAR(20), telefon VARCHAR(10), sortida DATE);
INSERT INTO tot VALUES
  (1, 'Berta Coll', 2, 'SQL pas a pas', 'Node', '555 010', '2026-01-10'),
  (2, 'Hugo Pons', 1, 'Introducció a les xarxes', 'Node', '555 010', '2026-01-12'),
  (2, 'Hugo Pons', 2, 'SQL pas a pas', 'Node', '555 010', '2026-02-03'),
  (3, 'Ivet Mora', 6, 'Tallafocs i VPN', 'Arrel', '555 020', '2026-03-01');

CREATE TABLE d_socis AS SELECT DISTINCT soci_id, soci FROM tot;
CREATE TABLE d_editorials AS SELECT DISTINCT editorial, telefon FROM tot;
CREATE TABLE d_llibres AS SELECT DISTINCT llibre_id, titol, editorial FROM tot;
CREATE TABLE d_prestecs AS SELECT DISTINCT soci_id, llibre_id, sortida FROM tot;
```

La comprovació: tornar a unir-ho ha de donar **exactament** les files de partida.

<!-- prova: pg ma -->
```sql
SELECT (SELECT COUNT(*) FROM tot) AS original,
       (SELECT COUNT(*) FROM d_prestecs p JOIN d_socis s ON s.soci_id = p.soci_id
          JOIN d_llibres l ON l.llibre_id = p.llibre_id JOIN d_editorials e ON e.editorial = l.editorial) AS reunides;
```

<!-- sortida -->
```text title="Resultat"
 original | reunides
----------+----------
        4 |        4
(1 row)
```

Una descomposició **dolenta**: separar (soci, editorial) i (editorial, llibre), que comparteixen una columna que no és clau de cap de les dues.

<!-- prova: pg ma -->
```sql title="Apareixen files que no han existit mai"
SELECT COUNT(*) AS reunides
FROM (SELECT DISTINCT soci_id, editorial FROM tot) a
JOIN (SELECT DISTINCT editorial, llibre_id FROM tot) b ON a.editorial = b.editorial;
```

<!-- sortida -->
```text title="Resultat"
 reunides
----------
        5
(1 row)
```

Hi havia quatre parelles soci–llibre i en surten cinc: la base diu que la Berta va agafar un llibre que no ha tocat mai. **Pèrdua** no vol dir que faltin files, sinó que ja no se sap quines són de debò.

### Buscar dependències amb dades

Les dades no poden **demostrar** una dependència, però sí **desmentir-la**. `editorial → telefon`?

<!-- prova: pg ma -->
```sql
INSERT INTO tot VALUES (4, 'Quim Lara', 1, 'Introducció a les xarxes', 'Node', '555 011', '2026-04-02');
SELECT editorial, COUNT(DISTINCT telefon) AS telefons
FROM tot
GROUP BY editorial
HAVING COUNT(DISTINCT telefon) > 1;
```

<!-- sortida -->
```text title="Resultat"
 editorial | telefons
-----------+----------
 Node      |        2
(1 row)
```

O bé l'editorial té dos telèfons i la dependència és falsa, o bé algú s'ha equivocat. La consulta diu on mirar; la resposta la té una persona. És la manera d'analitzar un full de càlcul heretat.

### Cas complet de normalització

`COMANDA (num, data, nif, client, codi_producte, producte, quantitat, preu, telefons_client)`

| Pas | Què es veu | Resultat |
| --- | --- | --- |
| Dependències | num → data, nif · nif → client · codi → producte · (num, codi) → quantitat, preu | Clau: (num, codi) |
| **1FN** | `telefons_client` en té diversos | telefons (**nif**, **telefon**) |
| **2FN** | data i nif depenen només de num; producte, només de codi | comandes, productes, linies |
| **3FN** | num → nif → client | clients (**nif**, client) |

- clients (**nif**, client)
- telefons (**nif** → clients, **telefon**)
- comandes (**num**, data, nif → clients)
- productes (**codi**, producte)
- linies (**num** → comandes, **codi** → productes, quantitat, preu)

`preu` es queda a `linies` perquè hem escrit la dependència amb (num, codi): és el preu **d'aquella comanda**. Si fos el de catàleg, dependria només de `codi`. La normalització és mecànica; decidir les dependències, no.

### Clau natural o artificial

| Candidata | Problema |
| --- | --- |
| DNI | Dada personal; hi ha persones sense, i es copiaria a totes les taules relacionades |
| Correu | Canvia |
| Matrícula | Un cotxe es pot tornar a matricular |
| ISBN | Llibres antics sense; alguns repetits per error |
| Codi de país ISO | Curt, estable i públic: **bona clau natural** |

Amb clau artificial, l'altra **s'ha de declarar `UNIQUE`** igualment. Si no, la mateixa persona acabarà donada d'alta tres vegades amb tres identificadors diferents.

## Exercicis resolts

??? example "1. Cardinalitats"
    Un hotel: les reserves són d'un client i poden incloure diverses habitacions; una habitació surt en moltes reserves. Cada estada té un preu per nit.

    CLIENT (1,1)–(0,N) RESERVA; RESERVA (0,N)–(1,N) HABITACIÓ, és a dir **N:M**. El preu per nit és atribut de la **relació** reserva–habitació. Regla que no es pot dibuixar: una habitació no pot ser en dues reserves amb dates que se solapen.

??? example "2. Passa'l a taules"
    PROFESSOR *dirigeix* DEPARTAMENT (1:1; tot departament té director, no tot professor dirigeix) i PROFESSOR *pertany a* DEPARTAMENT (N:1, obligatòria).

    - professors (**id**, nom, departament_id → departaments, **no nul**)
    - departaments (**id**, nom, director_id → professors, **no nul i únic**)

    La clau de «dirigeix» va a `departaments`, la banda obligatòria. Són referències **circulars**: per inserir la primera fila cal una restricció ajornable o deixar una de les dues nul·la un moment.

??? example "3. En quina forma normal és?"
    a) emprestits (**id**, soci, dies, tarifa, import) amb import = dies × tarifa. b) aules (**edifici**, **num**, capacitat, adreca_edifici). c) alumnes (**id**, nom, cp, poblacio), si cada codi postal és d'una sola població.

    a) Hi ha un atribut **derivat**: import depèn de (dies, tarifa), que no són clau. No és en 3FN. b) `adreca_edifici` depèn només d'`edifici`: és en **1FN**. c) id → cp → poblacio: és en **2FN**. A la pràctica, el cas c sovint es deixa així expressament, i s'ha de documentar.

??? example "4. Generalització"
    PAGAMENT pot ser amb targeta (últims 4 dígits, autorització), per transferència (IBAN, referència) o en efectiu. Tots tenen data i import, i cada dia se sumen tots. Quina opció?

    **Superentitat i subentitats**, o **una sola taula** amb `tipus` i `CHECK`, perquè la consulta principal els vol tots junts. Una taula per subtipus obligaria a fer `UNION` cada dia. Si es tria una sola taula, el `CHECK` ha de garantir que cada tipus té les seves columnes: `CHECK (tipus <> 'targeta' OR autoritzacio IS NOT NULL)`. El número sencer de la targeta **no es desa** mai.

## Per repassar

??? question "1. Un metge visita molts pacients i un pacient pot anar a diversos metges, en dates diferents. Com es passa a taules?"
    Relació N:M amb atributs: taula `visites` amb les claus foranes de metge i pacient i la data. La clau pot ser (metge, pacient, data) si no es repeteix el mateix dia, o
    una d'artificial.

??? question "2. Quina diferència hi ha entre superclau i clau candidata?"
    La candidata és mínima: no se li pot treure cap atribut. Una superclau pot tenir atributs de més.

??? question "3. Què és una entitat feble d'identificació i com es tradueix?"
    La que necessita la clau d'una altra per identificar-se. La seva clau primària inclou la clau forana de la forta més la clau parcial.

??? question "4. linies (**comanda**, **producte**, quantitat, nom_producte). En quina forma normal és?"
    En 1FN. `nom_producte` depèn només de `producte`, una part de la clau: incompleix la 2FN.

??? question "5. Per què no es pot demostrar una dependència funcional mirant les dades?"
    Perquè les dades actuals poden complir-la per casualitat. La dependència és una regla sobre totes les dades possibles.

??? question "6. En una relació 1:1 amb participació (1,1) i (0,1), on es posa la clau forana?"
    A la taula de l'entitat que sempre participa en la relació, perquè així no queda mai nul·la.

??? question "7. Generalització amb tres subtipus que només es diferencien en una etiqueta. Quina opció triaries?"
    Una sola taula amb una columna de tipus. No hi ha atributs propis que justifiquin taules separades.

??? question "8. Què s'ha de comprovar després de descompondre una taula?"
    Que en tornar-la a unir surten les mateixes files, sense perdre'n ni inventar-ne, i que les dependències encara es poden controlar.
