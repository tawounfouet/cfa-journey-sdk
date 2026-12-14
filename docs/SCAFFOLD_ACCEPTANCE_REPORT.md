# CFA Journey SDK - Scaffold Acceptance Report

Version 0.1.0 | Date documentaire 2026-12-14 | Experimental track.

## Résultat

Sept distributions ont été construites et installées à partir de leurs wheels locaux dans un venv neuf, en dehors du checkout. Le noyau a aussi été installé seul et ses deux interfaces réservées ont été importées sans package CFA ni dépendance scientifique. L'inventaire de l'environnement complet ne contient que les sept distributions et pip. Ce résultat valide le socle technique local, pas une release qualifiée.

| Contrôle | Résultat observé | Preuve |
|---|---|---|
| Workspace uv | 8 membres résolus (racine virtuelle + 7 distributions); lock vérifié | uv.lock; evidence/build/lock.log |
| Build | 7 wheels | dist/wheel-manifest.json; evidence/build/build.log |
| Installation | 7/7 distributions; noyau seul vérifié; pip check OK | SCF-INSTALL.log |
| Frontières | 7 packages, 6 dépendances, 16 fichiers Python examinés, 0 violation statique | import-graph.json |
| Tests architecture | 6/6 | SCF-ARCH-TESTS.log |
| Tests contrats et preuves | 7/7 | SCF-CONTRACT-TESTS.log |
| Smoke tests des wheels installés | 6/6 | SCF-INSTALL.log |
| Total unittest | 19/19 | logs précédents |
| Références autonomes | 75/75 (15 reconstruites L1, 24 L2 et 36 L3 rejouées) | reference-results.json |
| Schéma EvidenceManifest | 4/4 contrôles; manifest final validé | SCF-SCHEMA.log et contrôle final |
| Intégrité des preuves | 19 artefacts vérifiés | evidence-manifest.json |
| Sources | 51 empreintes historiques vérifiées et 6 sources supplémentaires hachées puis revérifiées | docs/source-manifest.json |

Les six groupes du runner SCF ont renvoyé un code 0. Les contrôles de schéma, de build, de lock, de noyau seul et les 75 calculs indépendants ne sont pas ajoutés au décompte des 19 unittest. Les résultats de référence ne sont pas des tests de fonctions financières du nouveau SDK.

## Environnement réel

Python 3.13.5, Linux x86_64; uv 0.10.0; setuptools 82.0.1; pip 25.1.1. Le détail est dans `evidence/scaffold-summary.json`. Les wheels sont construits avec pip wheel et le backend local déjà installé, sans isolation du build. Les logs comportent un avertissement non bloquant sur le cache pip non accessible. Python 3.12 demeure la cible proposée, mais n'était pas disponible. La CI macOS/Linux sur 3.12 et 3.13 est écrite et non exécutée sur GitHub. L'installation editable uv reste à tester.

## Incident et résolution

Le premier agrégateur attendait une sortie JSON pour les trois scripts historiques. Level III écrit du texte lorsqu'il est exécuté comme script. Le premier échec est conservé dans `evidence/build/reference-initial-failure.log`. Le runner final appelle la fonction `run()` de chacun des trois scripts inchangés dans un sous-processus isolé Python et sérialise ses résultats. Les 75 résultats ont alors passé les contrôles. Les scripts sources sont copiés à l'identique; les références L1 restent celles reconstruites par la Testing Strategy.

## Choix de réalisation et limites

- Workspace uv et setuptools matérialisés comme propositions exploratoires. Le lock ne couvre que les dépendances runtime locales; l'outillage dev et la chaîne de build doivent être verrouillés et qualifiés ultérieurement. Ni SBOM, ni signature de release, ni audit de vulnérabilité complet, ni commit Git attesté.
- Tests stdlib unittest pour la baseline hors ligne; pytest, Hypothesis, Ruff et mypy non exécutés. Le contrôle optionnel jsonschema a été exécuté avec la bibliothèque disponible dans le conteneur. Les 95 % lignes et 90 % branches ne sont pas mesurés.
- Le scanner AST détecte les imports ordinaires et les exemples d'imports interdits, pas tous les imports dynamiques possibles. L'isolation des droits API reste hors périmètre. Aucun sandbox réseau intégral n'est prouvé; les installations locales utilisent --no-index.
- HPR et PV sont des signatures qui lèvent une exception dédiée. La vraie logique financière, le notebook, les tentatives et la remédiation sont le prochain travail. Aucun service Django, React, PostgreSQL, notebook exécuté ou assessment complet.
- Le schéma de preuve est repris sans modification. Le vérificateur de hash est un outil d'intégrité expérimental, pas un service d'autorisation ni une preuve cryptographique de provenance. Le manifest n'a pas de commit ou d'identité de release signée.
- Les sources officielles, errata et licences legacy ne sont pas qualifiés. Aucun contenu officiel ni archive historique n'est embarqué. Aucun ADR n'est accepté formellement, même si les choix ont été mis en pratique pour cette expérience.
- Le fichier ZIP est une livraison de scaffold et non un produit de finance prêt pour la production. L'approbation des préconditions SDK-001/002/004 demeure ouverte. Le ticket SDK-003 reçoit des preuves partielles; il n'est pas clôturé automatiquement. 0/203 capacités implémentées; 0/123 entrées de recette du plan clôturées; 0/73 tickets clôturés; 0/7 gates approuvées.

## Prochaine action

Rejouer les tests sur macOS arm64 avec Python 3.12; examiner les ADR prioritaires; approuver les contrats pilotes. Ensuite créer `CFA_JOURNEY_SDK_VERTICAL_SLICE_001.md` et implémenter HPR/PV, tests de référence et de propriétés, puis l'intégration synthétique complète. Conserver `release_allowed=false` et `mastery_attested=false` jusqu'aux preuves et revues applicables.
