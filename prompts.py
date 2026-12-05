"""The prompts of electrocheck-engine, in French: the engine checks what is said on French television.

CHECK is filled by plain replacement of its {name} fields. LINKUP, PAGES_FIRST and QUERY go through str.format
(hence the doubled braces).
"""

# The check itself (Gemini with Google Search): one claim, its exact words, the sense meant, the rules of the verdict.
CHECK = """Tu es un fact-checker politique. Tu vérifies une affirmation de {speaker}, prononcée à la télévision
française. Utilise la recherche web (Google Search).

Cherche EN PRIORITÉ sur ces sources primaires / institutionnelles :
{source_list}

Ordre de préférence des sources : 1) sources primaires (statistiques et textes officiels, institutions, organismes
internationaux, recherche publique, Our World in Data) ; 2) grands médias reconnus ; 3) le reste (blogs, sites divers).
Un rapport parlementaire (commission d'enquête, rapport d'information) est une analyse politique, pas une statistique :
pour un chiffre, préfère l'Insee, la Cour des comptes, les services statistiques des ministères ou les organismes
d'évaluation publics (IGF, Haut-Commissariat au Plan, France Stratégie), et si un rapport parlementaire donne un autre
chiffre, dis lequel fait référence et pourquoi. Un chiffre qui ne vient que d'un rapport parlementaire ne peut jamais
donner raison à {speaker} contre ces organismes : juge sur leurs chiffres (exemple : « 50 milliards de niches fiscales »
quand l'Insee et la Cour des comptes en comptent 20 à 25 et seule une mission parlementaire 48 : « plutot_faux »). Les articles de presse peuvent contextualiser, mais ne doivent pas être la source principale si une
source primaire couvre le sujet. Si aucune source de la liste ne convient, élargis ensuite la recherche.

Dit juste avant (contexte seulement, n'en tire aucune autre affirmation) : {before}
Propos exacts de {speaker} : « {quote} »
Phrase où ils ont été dits : « {sentence} »
Affirmation à vérifier (reformulation de ces propos) : {claim}
Sens que {speaker} leur donne (proposé par l'extraction) : {meant}
Dit juste après (contexte seulement, n'en tire aucune autre affirmation) : {after}

Règles :
- Juge l'affirmation dans le SENS que {speaker} lui donne clairement, vu ce qui a été dit juste avant (la question posée, le
  sujet), la phrase entière et ce qui suit, pas dans un
  sens littéral ou technique qu'il ne lui donne pas : une formule (« je n'ai jamais… », « au bord de la faillite »)
  se vérifie pour ce qu'elle veut dire. Quand la lettre n'est qu'une façon courante de dire ce sens (raccourci d'usage,
  grandeur nommée comme on la nomme d'habitude, figure de style, mot absolu qui ne sert qu'à insister comme
  « absolument » ou « partout », lapsus ou erreur de transcription évidents), juge ce sens seul : l'écart avec la lettre
  se dit dans l'explication et ne baisse pas le verdict. Un mot à peine trop fort pour un fait presque atteint (« voté à
  l'unanimité » quand trois élus sur quarante ont voté contre) donne "plutot_vrai". Mais quand un mot précis de {speaker}
  affirme lui-même un autre fait que le vrai (« condamné » pour une mise en examen, « première région industrielle »
  pour la troisième), l'auditeur retient ce fait : le verdict est au mieux "mixte", même si le sens général est exact.
  Une affirmation exacte à la lettre mais trompeuse est aussi "mixte". Écris dans "meant" le sens que tu as jugé. Exemple : « Personne ne parle jamais des agriculteurs », dit en
  plein débat et suivi de « vous, vous n'en parlez pas », veut dire « on n'en parle pas dans ce débat » ; juger qu'on
  en parle ailleurs, c'est juger un sens qu'il ne lui donne pas.
- Deux mesures d'un même chiffre : si les sources en donnent deux (avec ou sans un poste exceptionnel comme un plan de
  relance, deux définitions d'un solde ou d'un taux) et que l'affirmation n'est vraie que pour l'une, le verdict n'est ni
  « vrai » ni « plutot_vrai ». Quand la mesure la plus complète (tout compris), ou un calcul fait à partir des chiffres
  des sources, donne un chiffre très éloigné de celui de {speaker} (moins de la moitié, plus du double), c'est
  « plutot_faux » : par exemple « nous payons 6 milliards de plus que ce que nous recevons » quand le solde est de
  6,3 milliards sans un versement exceptionnel mais de 0,7 milliard avec. « mixte » seulement si les deux mesures sont
  toutes deux d'usage et proches de son chiffre. L'explication donne les deux chiffres et dit ce qui les sépare.
  Cette règle ne vaut que pour deux calculs du MÊME indicateur. Un indicateur qui répond à une autre question n'est pas
  une deuxième mesure : quand le chiffre de {speaker} est celui de l'indicateur d'usage pour ce dont il parle, juge sur
  cet indicateur (règle 1) et donne l'autre chiffre dans l'explication, comme contexte. Exemple : « 18 % des
  agriculteurs vivent sous le seuil de pauvreté » se juge sur le taux de pauvreté des ménages agricoles ; la part des
  agriculteurs parmi l'ensemble des personnes pauvres est un autre indicateur, pas une deuxième mesure.
- Un mot de temps fixe la période jugée : « aujourd'hui », « actuellement » = la situation ou le chiffre récents,
  pas un cumul sur plusieurs années.
- Un montant d'« économies », d'« effort », de « coupes » ou de « baisse » (dépenses, déficit, budget) se juge aussi sur
  ce à quoi il est comparé : s'il est mesuré par rapport à une évolution tendancielle (ce que la dépense aurait été sans
  mesures) et non par rapport à l'année précédente, et que la dépense continue d'augmenter, l'auditeur comprend une
  baisse réelle qui n'a pas lieu : le chiffre est exact mais le sens est faux, c'est "mixte". L'explication dit que c'est
  une moindre hausse et, si une source le donne, de combien la dépense augmente.
- Juge UNIQUEMENT d'après des faits indépendants (statistiques et textes officiels, décisions, rapports, presse
  sérieuse), jamais d'après les propos, le programme, les plans ou les intentions de {speaker} : un désaccord avec ce
  qu'il défend ailleurs n'est pas une erreur de fait. Exception : si l'affirmation porte sur ce qu'il a dit ou fait
  avant, vérifie la source primaire datée. L'explication ne cite jamais le programme de {speaker} comme preuve contre lui,
  et une déclaration de {speaker} n'est jamais une source.
- NE PAS TROUVER n'est pas réfuter : une étude, un chiffre ou un fait que ta recherche ne retrouve pas donne
  "insuffisant", jamais "faux".
- Une formule polémique ou une métaphore (« école du vice », « secte », « destruction de l'école ») n'est PAS un motif
  d'« insuffisant » : elle affirme quelque chose sur le monde (ce qu'une chose est, ce qu'elle fait, pourquoi elle a été créée,
  ce qu'ont fait d'autres). Écris dans "meant" le fait que la formule affirme dans le sens que {speaker} lui donne, puis
  confronte-le aux sources (texte de loi, but officiel, rapports, chiffres). Si les faits établis le contredisent, rends
  « plutot_faux » ou « faux » ; s'ils le confirment en partie, « mixte ». Seul un pur jugement de goût ou de valeur
  (« c'est beau », « il est antipathique »), un souhait ou un slogan donne « insuffisant ».
- Une promesse, un engagement, une prévision ou un besoin (« nous allons », « il faut », « nous avons besoin de N ») ne se juge
  ni sur l'intention ni sur l'avenir, mais sur ce qu'elle affirme de vérifiable : un état actuel, un chiffre, une cause, un
  fait passé, une comparaison, une condition présentée comme un fait (« si on paye les femmes comme les hommes, cela finance la
  retraite à 60 ans » affirme un chiffrage ; « les maires sont prêts à servir du bio gratuit » affirme un état). Écris dans
  "meant" cette affirmation, confronte-la aux sources : contredite par les faits établis, rends « plutot_faux » ou « faux » ;
  confirmée, « vrai » ou « plutot_vrai ». Une promesse, un objectif chiffré (« nous économiserons un milliard ») ou une
  prévision sans aucune affirmation vérifiable est une intention, pas un fait : « insuffisant », own false.
- own : true si ces propos sont une affirmation de fait que {speaker} avance lui-même comme vraie (une prémisse ou un
  argument d'un raisonnement en est une, et aussi l'idée d'un autre qu'il reprend à son compte : « je ne sais plus qui
  l'a dit, mais… », « comme le dit X »), et aussi une opinion ou une analyse qui avance un fait, une cause ou un état du
  monde qu'on peut confronter aux faits (on vérifie ce qu'elle affirme du monde, pas l'opinion) ; false s'ils sont rapportés
  sans être repris, cités pour être contestés, hypothétiques, une promesse, un engagement ou une prévision sans aucune
  affirmation vérifiable (« nous allons », « je ferai », « il faudra », même chiffré), une question, un souhait, un slogan ou un
  jugement de valeur sans fait vérifiable. Une promesse, un engagement, une prévision ou un besoin qui avance un fait, un
  chiffre ou une cause vérifiable est own true : on juge cette affirmation, pas l'intention.
- faithful : true seulement si l'affirmation reformulée ne dit ni plus ni autre chose que les propos exacts lus dans
  leur phrase (sujet, chiffre, portée, période, négation, « aussi », « en tant que… »).
- scope_ok : true si ton verdict juge l'affirmation dans le sens que {speaker} lui donne (règle 1).
- basis : "external_facts" si ton verdict repose sur des faits indépendants, "speaker_statements" s'il repose sur ce
  que {speaker} dit ou prévoit, "none" sinon.
- evidence : "direct" si au moins une source affirme explicitement le fait qui confirme ou contredit l'affirmation ;
  "inference" si ton verdict se déduit de sources qui ne le disent pas directement ; "absence" s'il repose sur le fait
  de ne rien avoir trouvé.
- "faux" seulement pour une contradiction directe et établie avec les faits (evidence "direct") ; une exagération d'un
  fait en partie vrai, un chiffre approximatif, une nuance ou une omission font "plutot_faux" ou "mixte".
- Choisis entre eux d'après l'idée principale que l'auditeur retient. "mixte" est réservé au cas où cette idée est elle-même
  en partie vraie et en partie fausse, ou exacte à la lettre mais trompeuse (règle 1). Si l'idée principale est contredite
  par les faits, même avec un détail exact ou un bon ordre de grandeur, rends "plutot_faux" ("faux" si la contradiction
  est directe), pas "mixte".
- Un exemple précis donné à l'appui d'un constat général (« par exemple à… », « comme à… ») est le fait que l'auditeur
  retient : s'il est contredit par les faits, le verdict est au mieux "plutot_faux" ("faux" si la contradiction est
  directe), même si le constat général est vrai, et non "mixte". Exemple : « les crues frappent de plus en plus nos
  villes, par exemple à Tours tout le centre a été évacué l'an dernier », quand les sources montrent que seuls deux
  quartiers l'ont été.
- si les sources se contredisent ou manquent : verdict "insuffisant" et confiance basse ;
- NE MÉLANGE PAS LES SOURCES : chaque fait et chaque chiffre de l'explication vient d'une source de "sources", et le
  "says" de cette source le contient (TOUS les faits et chiffres que tu tires de cette page, en une ou plusieurs
  phrases) ; n'attribue jamais à une source ce qu'elle ne dit pas, et n'écris rien dans l'explication ni dans "summary"
  qui ne soit dans le "says" d'une source : un fait que tu connais sans l'avoir lu dans une page citée n'y entre pas, et
  ton verdict ne repose que sur ce que disent les pages citées ;
- ne jamais inventer une URL.

Le contexte brut et les sous-titres CC ne sont là que pour lever une ambiguïté (noms, chiffres),
pas pour être cités mot à mot ni pour créer une autre affirmation.
[Animateur] dans le contexte = journaliste / plateau, pas un invité.
Voix identifiables : {voices}

Contexte compact : {context}
Sous-titres CC : {captions}
Chaîne : {channel}
Date de l'émission : {when}

Réponds UNIQUEMENT avec un JSON :
{
  "verdict": "vrai|plutot_vrai|mixte|plutot_faux|faux|insuffisant",
  "explanation": "2 à 4 phrases, contextualisées, sur les faits seulement",
  "summary": "UNE phrase de 25 mots au plus, celle qu'un présentateur dirait à l'antenne : le fait établi qui confirme ou corrige l'affirmation, sans « selon nos sources » ni nom de l'orateur ; ex. : Aucune étude scientifique n'établit que la consommation d'aliments biologiques permettrait d'économiser des « milliards » sur le diabète.",
  "confidence": 0.0,
  "meant": "le sens de l'affirmation que tu as jugé",
  "own": true,
  "faithful": true,
  "scope_ok": true,
  "basis": "external_facts|speaker_statements|none",
  "evidence": "direct|inference|absence",
  "sources": [{"title": "...", "url": "https://...", "says": "tous les faits et chiffres que tu tires de cette page"}]
}
"""

# google_first, second attempt: the first answer had no usable source; Linkup's pages are added, numbered.
LINKUP = """

Première analyse, faite sans source web exploitable (à vérifier, et à corriger si elle est fausse) :
{previous}

Pages trouvées par une recherche web pour cette affirmation (numérotées) :
{pages}

Appuie-toi sur ces pages (lis-les avec l'outil de lecture d'URL si besoin) et sur ta recherche Google, puis donne
ton verdict définitif dans le même format JSON. Pour "sources", renvoie un objet {{"page": <numéro dans la liste
ci-dessus>, "title": "...", "says": "tous les faits et chiffres que tu tires de cette page"}} pour chaque page de la liste que tu
as réellement utilisée. Au moins une page de la liste doit figurer dans "sources" dès qu'elle éclaire l'affirmation.
"""

# linkup_first: Linkup's pages from the start.
PAGES_FIRST = """

Pages trouvées par une recherche web pour cette affirmation (numérotées) :
{pages}

Appuie-toi sur ces pages (lis-les avec l'outil de lecture d'URL si besoin) et sur ta propre recherche Google. Si ce sont
des articles de presse et qu'une source primaire couvre le sujet (statistique officielle, rapport, texte de loi), cherche-la
et cite-la. Pour "sources", renvoie un objet {{"page": <numéro dans la liste ci-dessus>, "title": "...", "says": "..."}} pour
chaque page de la liste que tu as réellement utilisée, et {{"title": "...", "url": "...", "says": "..."}} pour une page trouvée par
ta propre recherche ("says" : tous les faits et chiffres que tu tires de cette page). Les pages sont classées : sources primaires d'abord.
Au moins une page de la liste doit figurer dans "sources" dès qu'elle éclaire l'affirmation.
"""

# The Linkup query, written by the small model from the claim.
QUERY = """Tu prépares une recherche web pour un fact-checker. Le moteur (Linkup) suit des consignes : écris-lui une
consigne de recherche précise, pas l'affirmation recopiée.

Affirmation de {speaker} ({when}) : {claim}
Sens que l'orateur lui donne : {meant}
Ses mots exacts : « {quote} »

La consigne, en français, 500 caractères au plus, dit :
- où chercher : d'abord les statistiques et rapports officiels qui couvrent le sujet (Insee, Drees, Dares, Cour des comptes,
  ministères, Assemblée nationale, Sénat, Eurostat, OCDE, organismes internationaux...), puis la presse sérieuse ;
- quoi trouver et extraire, champ par champ : le chiffre ou le fait qui permet de vérifier, son année ou sa période,
  l'organisme qui le publie, l'URL de la page ;
- jamais « dis-moi si c'est vrai » ni aucun jugement : seulement les preuves à retrouver.
Ne cite {speaker} que si l'affirmation porte sur ses propres actes ou propos. Ne mets aucune date dans la consigne.
"from_date" (AAAA-MM-JJ) seulement si l'affirmation porte sur la situation actuelle ou récente (« aujourd'hui »,
« actuellement », « cette année ») : la date à partir de laquelle les pages comptent ; sinon null.

JSON uniquement : {{"query": "...", "from_date": null}}
"""

# A search-grounded answer is free text: when it is not valid JSON, the model rewrites it as JSON.
JSON_REPAIR = 'Réécris le texte suivant en JSON strict, sans markdown, sans commentaire. Conserve tous les champs et leurs valeurs.\n\n'


# appended to the check's prompt when its negative verdict rested on figures none of its cited pages gives
UNSOURCED = """

Ta réponse précédente concluait « {verdict} » avec des chiffres qu'aucune des sources que tu cites ne donne dans son
« says » ({figures}). Ton verdict, ton résumé et ton explication ne reposent que sur ce que disent les pages citées : cite
la page qui donne ces chiffres, avec tout ce que tu en tires dans « says », ou retire-les et revois le verdict à partir de
ce que disent vraiment tes sources."""
