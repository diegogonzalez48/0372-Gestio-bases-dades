# 1. Sistemes d'emmagatzematge de la informació

!!! abstract "Resultat d'aprenentatge"
    **RA1.** Reconeix els elements de les bases de dades analitzant-ne les funcions i valorant la utilitat dels sistemes gestors.

    Criteris d'avaluació: 1.1 sistemes lògics d'emmagatzematge · 1.2 tipus segons el model de dades · 1.3 tipus segons la ubicació · 1.4 utilitat d'un SGBD ·
    1.5 elements d'un SGBD · 1.6 classificació dels SGBD.

    A la pràctica: [Guia del laboratori · A1](../a1-sgbd.md).

## 1.1 Fitxers (plans, indexats i accés directe, entre d'altres)

### Dada, informació i persistència

Una **dada** és un valor sense context (`39.00`). La **informació** és la dada interpretada («el llibre *Tallafocs i VPN* va costar 39 €»). Un programa té les
dades a la memòria mentre s'executa; perquè sobrevisquin quan s'acaba, les ha de desar en un suport permanent. D'això se'n diu **persistència**, i la forma més
senzilla d'aconseguir-la és el fitxer.

Un fitxer de dades es compon de **registres** (un llibre), i cada registre, de **camps** (títol, any, preu).

| Concepte | Al fitxer | Exemple |
| --- | --- | --- |
| Camp | Una dada elemental | `2020` |
| Registre | Els camps d'un mateix element | `6;Tallafocs i VPN;2020;39.00` |
| Fitxer | Conjunt de registres del mateix tipus | `llibres.csv` |
| Camp clau | El que identifica cada registre | `6` |

### Registres de longitud fixa i variable

| | Longitud fixa | Longitud variable |
| --- | --- | --- |
| Com se separen els camps | Cada camp ocupa sempre els mateixos octets | Amb un separador (`;`) o indicant la mida |
| Avantatge | La posició del registre *n* es calcula: (*n* − 1) × mida | No es malgasta espai |
| Inconvenient | Sobra espai en els valors curts i se'n talla en els llargs | Per trobar el registre *n* cal passar pels anteriors |

Exemple: amb registres fixos de 128 octets, el registre 501 comença a l'octet 500 × 128 = 64.000. El programa hi salta directament.

### Organització dels fitxers

**Fitxers plans o seqüencials.** Els registres van un darrere l'altre. Per trobar-ne un cal llegir des del principi: de mitjana, la meitat del fitxer. Són ideals
per processar-ho tot (una nòmina, un registre d'esdeveniments) i dolents per buscar un sol element.

**Fitxers indexats.** Al costat del fitxer de dades n'hi ha un altre, l'**índex**, amb la clau i la posició de cada registre, ordenat per clau. Com que és petit i
està ordenat, s'hi busca molt de pressa. Els índexs actuals són arbres equilibrats (**arbre B+**): cada nivell descarta la major part de les claus que queden.

```text
                [ M ]                       Per trobar «Q»:
              /       \                     1. Q és més gran que M → dreta
        [ D | H ]    [ Q | T ]              2. Q hi és → posició 4096 del fitxer
```

**Fitxers d'accés directe o *hash*.** Una funció transforma la clau en una posició: `posició = f(clau)`. Es troba el registre amb una sola lectura. Quan dues claus
donen la mateixa posició hi ha una **col·lisió**, que cal resoldre desant-les encadenades o en una zona a part.

| Operació | Seqüencial | Indexat (arbre) | Directe (*hash*) |
| --- | --- | --- | --- |
| Buscar per clau exacta | Lent | Ràpid | El més ràpid |
| Buscar un interval (de l'A a la D) | Lent | Ràpid | No serveix: no guarda l'ordre |
| Recórrer-ho tot | Ràpid | Ràpid | Desordenat |
| Afegir | Molt ràpid (al final) | Cal actualitzar l'índex | Ràpid si no hi ha col·lisions |

La cerca binària il·lustra el guany: en un milió de claus ordenades en calen com a màxim 20 comparacions, perquè 2²⁰ = 1.048.576. Seqüencialment, mig milió
de mitjana.

### Formats de fitxer habituals

| Format | Estructura | Ús |
| --- | --- | --- |
| CSV, TSV | Una línia per registre, camps amb separador | Intercanvi amb fulls de càlcul |
| JSON | Objectes i llistes imbricats | API i configuració |
| XML | Etiquetes imbricades, amb esquema | Intercanvi formal (factura electrònica) |
| Binari propi | El defineix el programa | Rendiment |

### Els límits dels fitxers

Quan diversos programes comparteixen fitxers apareixen sempre els mateixos problemes:

1. **Redundància i inconsistència.** Cada aplicació té la seva còpia de les dades, i les còpies deixen de coincidir.
2. **Dependència entre programa i dades.** Afegir un camp obliga a modificar tots els programes que llegeixen el fitxer.
3. **Accés difícil.** Cada pregunta nova demana un programa nou.
4. **Concurrència.** Si dos programes escriuen alhora, un esborra els canvis de l'altre.
5. **Integritat.** Les regles (un préstec és d'un soci que existeix) s'han de programar a cada aplicació.
6. **Recuperació.** Un tall de corrent a mitja escriptura deixa el fitxer malmès.
7. **Seguretat.** Els permisos són sobre el fitxer sencer: no es pot deixar veure el títol i amagar el preu.

Les bases de dades neixen per resoldre aquests set punts.

## 1.2 Bases de dades. Conceptes, usos i tipus segons el model de dades, la ubicació de la informació

### Què és una base de dades

Una **base de dades** és un conjunt de dades relacionades entre si, organitzades segons una estructura i compartides per diverses aplicacions i usuaris, amb una
redundància controlada. Dues paraules importen: *relacionades* (no és un calaix de sastre) i *estructura* (hi ha una descripció de com són les dades).

Aquesta descripció és l'**esquema**: taules, columnes, tipus i regles. Les dades que hi ha en un moment concret són la **instància**. L'esquema canvia poques
vegades; la instància, contínuament.

### Usos

| Ús | Característiques | Exemple |
| --- | --- | --- |
| **Transaccional** (OLTP) | Moltes operacions petites, lectura i escriptura, resposta immediata | Botiga en línia, banc, préstecs |
| **Analític** (OLAP) | Poques consultes que llegeixen milions de files | Informes de vendes de cinc anys |

Les empreses solen separar-los: les dades transaccionals es copien periòdicament a un **magatzem de dades** (*data warehouse*) perquè els informes no alenteixin
el dia a dia.

### Una mica d'història

| Època | Fita |
| --- | --- |
| Anys 60 | Bases jeràrquiques (IMS, d'IBM) i en xarxa (CODASYL) |
| 1970 | Edgar F. Codd publica el **model relacional** |
| 1976 | Peter Chen publica el **model entitat/relació** |
| 1986–1987 | SQL es converteix en estàndard ANSI i ISO |
| Anys 2000 | NoSQL: dades massives i repartides en molts servidors |
| Actualitat | Serveis al núvol, SQL distribuït i cerca vectorial |

### Tipus segons el model de dades

Un **model de dades** defineix amb quines estructures es representen les dades, quines operacions s'hi poden fer i quines regles han de complir.

**Jeràrquic.** Les dades formen un arbre: cada registre té un sol pare. És ràpid per baixar de pare a fills. Falla quan un element té dos pares: un llibre amb
dues autores s'hauria de repetir. Avui en queda l'ús als directoris LDAP i en sistemes bancaris antics.

**En xarxa.** Un registre pot tenir diversos pares, enllaçats amb punters. Evita la repetició, però el programador ha de saber per quin camí navegar.

**Relacional.** Tot són **taules**. Les relacions no són punters, sinó **valors iguals** a dues taules. L'usuari diu què vol i no per on cal passar. És el model
dominant per a dades de gestió i el que estudia aquest mòdul ([bloc 2](2-disseny-logic.md)).

**Orientat a objectes i objecte-relacional.** El primer desa objectes amb herència i mètodes. Ha tingut poc èxit per si sol, però moltes de les seves idees (tipus
propis, columnes complexes) s'han incorporat als SGBD relacionals, que per això es diuen objecte-relacionals.

**NoSQL** (*not only SQL*) agrupa models diferents:

| Model | Unitat | Fort | Feble |
| --- | --- | --- | --- |
| Clau-valor | Un valor per clau | Molt ràpid, molt senzill | Només es busca per clau |
| Documental | Document JSON | Estructura flexible | Les relacions entre documents |
| Columnes amples | Fila amb famílies de columnes | Escriptures massives i repartides | Consultes que no s'havien previst |
| Grafs | Nodes i arestes | Camins i xarxes de contactes | Totals i informes |
| Sèries temporals | Mesura amb marca de temps | Sensors i monitoratge | Actualitzar dades antigues |

**Vectorial.** Cada element (un text, una imatge) es converteix en una llista de nombres, i es busquen els elements **més semblants**. Ho fan servir els cercadors
semàntics i els assistents d'IA. Pot ser un SGBD específic o una extensió d'un de relacional.

El mateix llibre en tres models:

```text
Relacional    llibres(6, 'Tallafocs i VPN', 2020)   autories(6,1) (6,3)   autors(1,'Elena Riu') (3,'Sofia Keller')

Documental    { "id": 6, "titol": "Tallafocs i VPN", "any": 2020, "autors": ["Elena Riu", "Sofia Keller"] }

Graf          (Elena Riu)──ESCRIU──▶(Tallafocs i VPN)◀──ESCRIU──(Sofia Keller)
```

Al model documental, llegir el llibre és immediat, però si una autora canvia de nom s'ha de corregir a tots els seus documents. És la redundància que el model
relacional evita.

### Tipus segons la ubicació de la informació

**Centralitzades.** Totes les dades són en un sol servidor. Administrar-les, protegir-les i copiar-les és més senzill. El servidor és un **punt únic de fallada** i el
límit de capacitat és el d'una màquina.

**Distribuïdes.** Les dades són en diversos nodes connectats per xarxa, però l'usuari les veu com una sola base. Es combinen dues tècniques:

| Tècnica | Què fa | Per a què |
| --- | --- | --- |
| **Fragmentació horitzontal** | Reparteix files: els socis de cada ciutat al seu node | Capacitat i proximitat |
| **Fragmentació vertical** | Reparteix columnes: dades de contacte a un node i historial a un altre | Aïllar dades sensibles |
| **Replicació** | Desa la mateixa dada a més d'un node | Disponibilitat i lectures més ràpides |

- **Homogènies**: tots els nodes tenen el mateix SGBD. **Heterogènies** o federades: SGBD diferents que cooperen.
- **Teorema CAP**: si la xarxa entre nodes es talla, cal triar entre continuar responent (disponibilitat) o respondre només si la dada és segur la més nova
  (coherència). No es poden garantir totes dues alhora mentre dura el tall.

**Al núvol.** Un proveïdor ofereix la base com a servei (**DBaaS**): s'encarrega del maquinari, les actualitzacions i les còpies. Continua sent responsabilitat del
client qui hi té accés, quines dades hi posa i en quina regió es desen, que és rellevant per al RGPD.

**Incrustades.** El motor és una biblioteca dins de l'aplicació i les dades són en un fitxer local, sense servidor.

## 1.3 Sistemes gestors de bases de dades: funcions, components i tipus

### Definició i objectius

Un **sistema gestor de bases de dades** (SGBD, *DBMS*) és el programari que permet definir, construir, manipular i compartir bases de dades. Cap aplicació toca els
fitxers: tothom passa per l'SGBD.

```text
  Aplicació web    Eina gràfica    Guió
        \               |           /
         ▼              ▼          ▼
     ┌───────────────  SGBD  ───────────────┐
     │ permisos · consultes · transaccions  │
     └───────────────────┬──────────────────┘
                         ▼
          dades · índexs · diccionari · registre
```

### Funcions

| Funció | Què resol |
| --- | --- |
| **Definició** | Crear i modificar l'esquema |
| **Manipulació** | Consultar, inserir, modificar i esborrar |
| **Integritat** | Rebutjar dades que no compleixen les regles |
| **Concurrència** | Molts usuaris alhora sense trepitjar-se |
| **Recuperació** | Tornar a un estat correcte després d'una fallada |
| **Seguretat** | Autenticar usuaris i limitar què pot fer cadascun |
| **Diccionari** | Descriure les pròpies dades (**metadades**) |
| **Rendiment** | Trobar el camí més barat per a cada consulta |

### Llenguatges

| Sigla | Nom | Ordres principals |
| --- | --- | --- |
| DDL | De definició de dades | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| DML | De manipulació de dades | `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `MERGE` |
| DCL | De control de dades | `GRANT`, `REVOKE` |
| TCL | De control de transaccions | `COMMIT`, `ROLLBACK`, `SAVEPOINT` |

Alguns autors posen `SELECT` a part, com a **DQL** (de consulta). SQL és **declaratiu**: descriu el resultat. Els llenguatges de programació habituals són
**imperatius**: descriuen els passos.

### Components

**Processador de consultes**

1. L'**analitzador** comprova la sintaxi i que les taules i columnes existeixen.
2. L'**optimitzador** genera diversos plans, n'estima el cost amb estadístiques i en tria un.
3. L'**executor** el porta a terme.

**Gestor d'emmagatzematge**

- **Gestor de fitxers i pàgines.** Les dades es llegeixen i s'escriuen en blocs de mida fixa, les **pàgines** (de 4 a 16 KiB, segons el motor).
- **Memòria intermèdia** (*buffer*). Guarda a la RAM les pàgines més usades. Llegir de la RAM és molts ordres de magnitud més ràpid que del disc.
- **Gestor de transaccions i de bloquejos.** Coordina els canvis simultanis ([bloc 5](5-edicio.md)).
- **Gestor de recuperació.** Fa servir el registre de transaccions ([bloc 7](7-seguretat-dades.md)).

**Estructures al disc**

| Estructura | Conté |
| --- | --- |
| Fitxers de dades | Les files |
| Índexs | Claus ordenades i posicions |
| Diccionari o catàleg | Metadades: taules, columnes, regles, usuaris |
| Registre de transaccions | Els canvis, abans d'aplicar-los a les dades |
| Fitxers de registre | Errors, connexions, consultes lentes |

**Persones**

| Rol | Feina |
| --- | --- |
| Administrador (DBA) | Instal·lació, seguretat, còpies i rendiment |
| Dissenyador | Esquema i regles |
| Desenvolupador | Aplicacions que consulten i modifiquen |
| Analista | Consultes i informes |
| Usuari final | Fa servir l'aplicació, sense saber que hi ha una base de dades |

### L'arquitectura ANSI/SPARC

El 1975, el comitè ANSI/X3/SPARC va proposar separar la descripció de les dades en tres nivells:

```text
   Vista 1      Vista 2      Vista 3        Nivell EXTERN      què veu cada usuari
       \           |           /
        └──── Esquema conceptual ────       Nivell CONCEPTUAL  totes les dades i relacions
                   |
             Esquema intern                 Nivell INTERN      fitxers, índexs, pàgines
```

La separació dona dues independències:

- **Lògica**: canviar l'esquema conceptual (afegir una columna) sense modificar les vistes ni les aplicacions que no la necessiten.
- **Física**: canviar l'esquema intern (un índex nou, un altre disc) sense modificar l'esquema conceptual.

La independència física s'aconsegueix gairebé sempre. La lògica, només en part: si s'esborra una columna que algú fa servir, la seva aplicació falla.

### Tipus de SGBD

| Criteri | Tipus |
| --- | --- |
| Model de dades | Relacionals, documentals, de grafs, clau-valor, multimodel |
| Nombre d'usuaris | Monousuari, multiusuari |
| Arquitectura | Client/servidor, incrustat, al núvol |
| Distribució | Centralitzat, distribuït |
| Llicència | Lliure (PostgreSQL, MariaDB), propietària (Oracle, SQL Server, Db2) |
| Propòsit | General o específic (sèries temporals, cerca, vectors) |

**Client/servidor en dues i tres capes.** En **dues capes**, l'aplicació de l'usuari es connecta directament a l'SGBD. En **tres**, parla amb un servidor d'aplicacions,
i només aquest es connecta a la base. Les tres capes permeten que la base no sigui accessible des dels equips dels usuaris: és el disseny habitual d'una web.

### Avantatges i inconvenients

| Avantatges | Inconvenients |
| --- | --- |
| Dades compartides i sense contradiccions | Instal·lar-lo i administrar-lo demana coneixements |
| Regles en un sol lloc | Consumeix més recursos que un fitxer |
| Accés simultani i recuperació | Si falla, afecta totes les aplicacions |
| Permisos detallats | Pot tenir cost de llicències |
| Un llenguatge estàndard | Canviar d'SGBD no és automàtic |

Un fitxer continua sent millor opció per a dades petites, d'un sol programa i sense escriptures simultànies, com una configuració.

## Complements per als criteris d'avaluació

### Quan val la pena un SGBD (criteri 1.4)

| Pregunta | Si la resposta és sí… |
| --- | --- |
| Hi escriuen diverses persones o programes alhora? | SGBD client/servidor |
| Les dades tenen relacions i regles? | Relacional |
| És una aplicació d'un sol usuari o un dispositiu? | Incrustat |
| Només es llegeix un fitxer de configuració? | No cal SGBD |
| L'estructura canvia a cada registre? | Documental, o columna JSON en un de relacional |

### Triar i classificar un SGBD concret (criteri 1.6)

A més de les funcions, compara la **política de versions** (quant de temps rep pegats), la llicència, la comunitat o el suport comercial, les eines de còpia, la
compatibilitat amb les aplicacions i els coneixements de l'equip. Un SGBD sense suport és un risc de seguretat encara que funcioni.

## Aprofundiment

### Trobar un registre entre un milió

Un fitxer de prova amb un milió de registres de 56 octets. Temps mitjà per trobar-ne un:

| Manera | Temps | Què fa |
| --- | --- | --- |
| Seqüencial | **68 ms** | Llegeix des del principi |
| Cerca binària, amb el fitxer ordenat | 0,019 ms | 19 comparacions de mitjana |
| Accés directe, sabent la posició | **0,001 ms** | Un salt: (*n* − 1) × 56 |

La cerca binària és unes 3 600 vegades més ràpida que la seqüencial. I la diferència **creix**: amb mil milions de registres, la seqüencial trigaria mil vegades més i la binària només faria deu comparacions més.

### Dos programes, un fitxer

Dos programes llegeixen un comptador, hi sumen 1 i el tornen a desar, mil vegades cadascun. Hauria de quedar 2 000.

| On es desa | Valor final |
| --- | --- |
| En un fitxer | **20** |
| En una taula, amb `UPDATE c SET n = n + 1` | **2 000** |

Al fitxer, un programa trepitja l'altre: tots dos llegeixen el mateix número, i a vegades un el llegeix **buit** just quan l'altre l'està reescrivint. El resultat canvia a cada execució, i mai no surt cap missatge d'error. És el motiu número quatre de la llista de límits dels fitxers.

### El camí d'una consulta

`SELECT titol FROM llibres WHERE id = 6;`

| Pas | Component | Què pot fallar |
| --- | --- | --- |
| 1 | Connexió i autenticació | `password authentication failed` |
| 2 | Analitzador: sintaxi | `syntax error at or near "FORM"` |
| 3 | Analitzador: noms, amb el **diccionari** | `relation "llibre" does not exist` |
| 4 | Permisos | `permission denied for table llibres` |
| 5 | Optimitzador: índex o taula sencera? | Tria malament si les estadístiques són velles |
| 6 | Executor: demana la pàgina | La troba a la memòria o va al disc |
| 7 | Resposta | — |

Saber en quin pas falla estalvia feina: un error de permisos no s'arregla reescrivint la consulta.

### Càlcul: quants octets?

Un registre de llibre amb longitud fixa: identificador 4, títol 100, categoria 20, any 2 i preu 4 octets.

- Registre: 4 + 100 + 20 + 2 + 4 = **130 octets**.
- En una pàgina de 8 192 octets, 8 192 / 130 = 63,01: hi caben **63** registres sencers.
- 50 000 llibres: 50 000 / 63 = 793,7 → **794 pàgines**, 6,2 MiB.
- Buscar-ne un sense índex: de mitjana, 397 lectures. Amb un arbre de tres nivells: 3 lectures de l'índex i 1 de la taula.

Si el títol mitjà té 25 lletres i no 100, amb longitud variable el registre baixa a uns 60 octets i tot ocupa menys de la meitat.

### Quin model de dades: quatre casos

| Cas | Tria | Raó |
| --- | --- | --- |
| Matrícules, assignatures i notes | **Relacional** | Relacions, regles i consultes que encara no es coneixen |
| Sessions d'usuaris d'un web | **Clau-valor** | Es busca sempre per la clau i caduquen soles |
| Temperatura de 400 sensors cada 10 s | **Sèries temporals** | 3,5 milions de mesures al dia: només s'afegeix i es resumeix |
| «Qui coneix algú que conegui…» | **Grafs** | Camins de llargada variable |

Començar per una relacional i canviar si es demostra que no n'hi ha prou és gairebé sempre l'opció assenyada. PostgreSQL, a més, admet JSON, vectors i sèries temporals amb extensions: un sol sistema per administrar.

### El teorema CAP, en un exemple

Una cadena té una base a Barcelona i una rèplica a Girona. Es talla la línia i un client de Girona vol comprar l'última unitat:

| Decisió | Què passa | Quan s'escull |
| --- | --- | --- |
| **Coherència** | «Ara no podem confirmar la compra» | Bancs, estoc únic |
| **Disponibilitat** | Es ven, i potser Barcelona també l'ha venut | Cistella, comentaris, «m'agrada» |

No és una propietat del producte que s'hagi comprat, sinó una **decisió de negoci** per a cada operació.

## Exercicis resolts

??? example "1. Fitxer o SGBD?"
    a) Els colors i la mida de lletra d'una aplicació. b) Les reserves d'aules de l'institut. c) Les notes d'una app de mòbil sense connexió. d) El registre d'accés d'un servidor web.

    a) **Fitxer**: un programa, poques dades. b) **SGBD client/servidor**: molta gent alhora i regles (una aula, una reserva). c) **SGBD incrustat**, com SQLite. d) **Fitxer** seqüencial, perquè només s'hi afegeix; si s'ha de consultar sovint, es carrega en un sistema de registres.

??? example "2. Quina col·lisió?"
    Funció de dispersió: *clau mod 7*. Insereix 15, 22, 10, 8 i 21. On va cadascuna?

    15 mod 7 = **1**; 22 mod 7 = **1** (col·lisió); 10 → **3**; 8 → **1** (una altra); 21 → **0**. A la posició 1 hi ha tres claus: buscar el 8 demana fins a tres comparacions. Una funció que reparteix malament converteix l'accés directe en seqüencial.

??? example "3. Independència"
    Digues si és lògica o física: a) es passa la base a un disc nou; b) s'afegeix la columna `idioma` i una aplicació antiga continua funcionant; c) es crea un índex; d) es parteix la taula `socis` en dues i es crea una **vista** amb el nom i les columnes d'abans.

    a) **Física**. b) **Lògica**. c) **Física**. d) **Lògica**: l'esquema conceptual ha canviat i la vista ho amaga a les aplicacions.

??? example "4. Una app que es connecta a la base"
    Una empresa reparteix una aplicació d'escriptori que es connecta directament a la base per internet, amb usuari i contrasenya dins del programa. Quins problemes hi veus?

    La contrasenya es pot treure del programa, i amb ella s'hi pot entrar **sense** l'aplicació i les seves comprovacions. El port de la base és obert a tothom. Canviar la contrasenya obliga a actualitzar tots els equips. Solució: **tres capes**, amb un servidor d'aplicacions que autentica cada persona i és l'únic que parla amb la base.

## Per repassar

??? question "1. Quina diferència hi ha entre esquema i instància?"
    L'esquema és la descripció de l'estructura (taules, columnes, regles). La instància són les dades que hi ha en un moment donat.

??? question "2. Un fitxer té registres fixos de 200 octets. On comença el registre 31?"
    A l'octet 30 × 200 = 6.000, comptant des de 0.

??? question "3. Per què un accés *hash* no serveix per buscar tots els cognoms entre A i D?"
    Perquè la funció reparteix les claus sense conservar-ne l'ordre: claus consecutives són en posicions allunyades.

??? question "4. Què aporta el model relacional respecte al model en xarxa?"
    Les relacions es fan per valors i no per punters. L'usuari demana què vol i el sistema decideix el camí.

??? question "5. Afegeixes un índex i cap aplicació s'ha de modificar. Quina independència és?"
    La física: només canvia el nivell intern.

??? question "6. Per què es replica una base de dades? Substitueix la còpia de seguretat?"
    Per tenir disponibilitat i repartir lectures. No substitueix la còpia: un esborrat equivocat també es replica.

??? question "7. En una web de tres capes, per què els navegadors no es connecten a la base de dades?"
    Perquè hi arriba només el servidor d'aplicacions. Així la base no és accessible des de fora i els permisos es controlen en un sol lloc.
