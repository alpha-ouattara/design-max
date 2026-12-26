# Contribuer à Design Max

Les contributions (nouveaux guides de référence, améliorations des auditeurs Python, nouveaux exemples ou corrections) sont les bienvenues.

## Principes directeurs

1. **Zéro dépendance externe** dans `skills/design-max/scripts/` : tous les auditeurs doivent fonctionner avec la bibliothèque standard Python 3 uniquement.
2. **Progressive Disclosure** : gardez `skills/design-max/SKILL.md` concis et placez les guides détaillés dans `skills/design-max/references/`.
3. **Zéro-Régression** : toute modification de l'exemple `examples/vespera-dashboard/` doit respecter `design-lock.json` et passer les gardiens avec `0 FAIL`.

## Vérifications obligatoires avant une Pull Request

```bash
# 1. Vérifier la syntaxe des 4 scripts Python
python -m py_compile skills/design-max/scripts/*.py

# 2. Exécuter l'audit des tokens sur la démo
python skills/design-max/scripts/audit_tokens.py examples/vespera-dashboard/design-lock.json

# 3. Vérifier l'absence de régression par rapport à la baseline
python skills/design-max/scripts/check_regression.py examples/vespera-dashboard \
  --lock examples/vespera-dashboard/design-lock.json \
  --verify examples/vespera-dashboard/.design-baseline.json
```
