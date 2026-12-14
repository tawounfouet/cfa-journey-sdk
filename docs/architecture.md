# Architecture expérimentale v0.1.0

Le manifeste `contracts/package-boundaries.json` reprend exactement les sept frontières et six dépendances directes du Master Design, de l'ADR, de la roadmap et de la Testing Strategy. Les imports de code autorisés sont indépendants des 221 passerelles pédagogiques.

| Consommateur | Fournisseurs métier autorisés |
|---|---|
| financial_core | Aucun |
| cfa_level1 | financial_core |
| cfa_level2 | financial_core |
| cfa_level3 | financial_core |
| cfa_knowledge | Aucun |
| cfa_assessment | cfa_knowledge |
| cfa_learning | cfa_knowledge, cfa_assessment |

Le graphe est acyclique. Le scanner AST contrôle les imports ordinaires, y compris les exemples relatifs inter-spécialisations. Il ne prouve ni l'isolation d'imports dynamiques ni les permissions applicatives. Les packages L1, L2 et L3 n'importent pas les autres niveaux. Les trois spécialisations L3 ont des namespaces séparés, sans logique métier.

Les contrats VS001 conservent les signatures recommandées, les cinq identifiants LOS candidats et les tolérances proposées. Ils ne sont pas approuvés. `financial_core` n'a aucune dépendance runtime tierce; les autres distributions n'ont que les dépendances métier locales déclarées.

La Testing Strategy est référencée par `test-plan-index.json`. Les tests SCF sont des contrôles du scaffold, distincts des 36 tests VS001, des 48 scénarios étendus et des 39 critères ADR. Aucun résultat SCF n'est automatiquement transféré à un cas de recette métier. Aucun texte officiel du CFA, barème ou banque de questions n'est inclus.
