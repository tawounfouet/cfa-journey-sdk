# CFA Journey Financial Python SDK - Experimental Monorepo Scaffold

Version : 0.1.0 | Date documentaire : 2026-12-14 | Statut : experimental, non qualifié.

Ce dépôt est le premier socle logiciel installable du projet CFA Journey. Il matérialise les sept frontières de packages, les contrats proposés de VS001, les contrôles d'architecture et la collecte de preuves. Il ne contient pas encore le moteur financier de VS001, un curriculum officiel, une application Django/React ou une attestation de maîtrise.

## 1. Démarrage rapide (macOS / Linux)

Python 3.12 est la cible proposée dans ADR-008. Python 3.13.5 Linux x86_64 a été testé ici; macOS arm64 et Python 3.12 restent à vérifier. Les wheels livrés portent le tag py3-none-any; cela ne prouve pas une compatibilité universelle.

Décompresser l'archive, puis dans le répertoire `cfa-journey-sdk-v0.1.0` :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install --no-index --find-links dist dist/*.whl
python -m pip check
python -c 'import financial_core, cfa_knowledge; print(financial_core.__version__, financial_core.IMPLEMENTATION_STATUS)'
```

Si Python 3.12 n'est pas installé mais Python 3.13 l'est, remplacer `python3.12` par `python3.13`. Le projet déclare `>=3.12,<3.14` en attendant la matrice de compatibilité réelle. Aucun accès PyPI n'est nécessaire pour installer les sept wheels fournis si le Python local dispose de venv/ensurepip. N'exécuter que dans un environnement dédié.

Vérifier l'intégrité de l'archive extraite et des preuves :

```bash
shasum -a 256 -c SHA256SUMS
python tools/verify_evidence.py evidence/scaffold/evidence-manifest.json
```

Sur Linux, `sha256sum -c SHA256SUMS` est une alternative. Ces hashes ne sont pas des signatures cryptographiques d'un éditeur.

## 2. Rejouer la campagne de contrôle

```bash
python tools/run_scaffold_acceptance.py --output evidence/runs/local-001
python tools/verify_evidence.py evidence/runs/local-001/evidence-manifest.json
```

Le runner utilise un environnement virtuel temporaire vierge pour installer le noyau seul puis les sept distributions. Les références arithmétiques sont exécutées indépendamment. Un nouveau répertoire de résultats est requis pour chaque tentative. Les cinq groupes de base ne nécessitent aucune bibliothèque externe, hormis pip pour installer les wheels locaux. Le contrôle de schéma est optionnel et demande jsonschema dans l'environnement de pilotage (pas dans le noyau).

```bash
# Optionnel : après installation de jsonschema dans un environnement d'outillage
python tools/run_scaffold_acceptance.py --output evidence/runs/local-002 --with-schema
python tools/check_evidence_schema.py evidence/runs/local-002/evidence-manifest.json
```

Les preuves initiales sont dans `evidence/scaffold/`. Les sorties locales ne doivent pas écraser cette baseline. Le manifest reste expérimental et ne permet aucune promotion.

## 3. Développer depuis le code source

Le workspace uv a été résolu et son `uv.lock` a été vérifié hors ligne avec uv 0.10.0. Ce lock contient les membres locaux et leurs dépendances métier, sans dépendance runtime tierce. Il ne verrouille pas le backend de build, l'outillage dev ni le contenu source via commit Git.

Pour un environnement de développement uv, après installation de uv et Python 3.12 :

```bash
uv sync --all-packages --locked
uv run --locked python -c 'import financial_core; print(financial_core.__version__)'
```

Cette voie editable est proposée mais n'a pas été exécutée dans le conteneur. Elle peut nécessiter un accès à un index autorisé pour le backend setuptools. Le chemin validé ici est le build de wheels puis l'installation locale hors dépôt. Ne pas considérer le lock runtime comme un lock complet de chaîne d'approvisionnement.

### Rebuild contrôlé

```bash
# Environnement de build distinct, avec Python 3.12 ou 3.13
python3.12 -m venv .venv-build
source .venv-build/bin/activate
python -m pip install -r requirements-build.txt
python tools/build_wheels.py --out dist-rebuilt
python tools/run_scaffold_acceptance.py --wheels dist-rebuilt --output evidence/runs/rebuilt-001
```

L'installation du backend peut nécessiter un accès réseau autorisé. Le script de build emploie pip wheel sans isolation automatique, sans résolution réseau et sans dépendances, dans une copie temporaire des sources. Le backend setuptools==82.0.1 est la version réellement présente dans le conteneur de réalisation; son intégrité fournisseur n'est pas qualifiée. Pas de garantie de reproductibilité bit à bit ni de build isolé conforme G5. `requirements-dev.in` est une liste candidate non résolue pour les campagnes suivantes; ne pas en faire un lock de production.

## 4. Arborescence

```text
cfa-journey-sdk-v0.1.0/
|-- packages/                 # 7 distributions, layout src
|   |-- financial_core/       # erreurs et interfaces HPR/PV non implémentées
|   |-- cfa_level1/
|   |-- cfa_level2/
|   |-- cfa_level3/            # 3 namespaces de spécialisation
|   |-- cfa_knowledge/         # chargement de fixture synthétique installée
|   |-- cfa_assessment/
|   `-- cfa_learning/
|-- contracts/                # frontières, VS001, schéma EvidenceManifest
|-- curricula/2027/            # aucun contenu officiel embarqué
|-- datasets/synthetic/
|-- labs/                     # placeholders, pas de notebook exécuté
|-- learning/
|-- apps/                     # API/web différés
|-- tests/                    # architecture, contrats, smoke, références
|-- tools/                    # build, recette, vérification de preuves
|-- docs/                     # index ADR, backlog et tests; sources hachées
|-- evidence/                 # logs et manifests locaux
|-- dist/                     # 7 wheels expérimentaux et leurs hashes
|-- .github/workflows/        # CI proposée, non exécutée sur GitHub
|-- pyproject.toml
|-- uv.lock
`-- SHA256SUMS
```

## 5. Règle de progression

HPR et PV existent comme signatures réservées. Leur appel déclenche `CapabilityNotImplementedError`, ce qui est volontaire et testé. Aucune valeur fictive ne doit être retournée à la place du futur calcul. La fixture `cfa_knowledge.synthetic.load_demo()` permet de vérifier l'inclusion de données JSON dans un wheel, pas l'intégration complète d'un graphe pédagogique.

Les 203 contrats et 1 030 LOS ne sont pas implémentés. Les index internes conservent 73 tickets, 169 dépendances, 12 ADR et les 123 entrées de recette de la stratégie. Aucun ticket historique, ADR ou gate n'est promu sur la base de cette archive. Les références LOS de VS001 sont uniquement des identifiants candidats, hors wheels; aucun texte officiel ni archive legacy n'est distribué. Les sources internes originales restent externes à l'archive; leurs hashes ont été vérifiés lors de la production.

Le prochain livrable est `CFA_JOURNEY_SDK_VERTICAL_SLICE_001.md`, puis l'implémentation et la recette HPR/PV sous SDK-006 à SDK-008 après approbation des préconditions applicables.

## 6. Statut de qualification

- Track : experimental.
- 12 ADR : proposed, non approuvés.
- 0/7 gates approuvées; aucun SDK publié.
- 0/203 capacités financières implémentées et 0/123 entrées de recette métier clôturées.
- `release_allowed=false`, `mastery_attested=false`.

Voir `docs/SCAFFOLD_ACCEPTANCE_REPORT.md` pour les résultats, limites et décisions de réalisation.
