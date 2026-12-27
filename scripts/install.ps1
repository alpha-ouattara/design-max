<#
.SYNOPSIS
  Installe le skill Design Max v2.5 globalement dans ~/.gemini/config/skills/design-max
  (et optionnellement ajoute la règle globale de déclenchement automatique + Zéro-Régression).

.EXAMPLE
  .\scripts\install.ps1
  .\scripts\install.ps1 -WithGlobalRule
#>

param(
    [switch]$WithGlobalRule
)

$ErrorActionPreference = "Stop"

$RepoRoot    = Split-Path -Parent $PSScriptRoot
$SourceSkill = Join-Path $RepoRoot "skills\design-max"
$TargetRoot  = Join-Path $HOME ".gemini\config"
$TargetSkill = Join-Path $TargetRoot "skills\design-max"

if (-not (Test-Path $SourceSkill)) {
    Write-Error "Skill introuvable dans $SourceSkill"
}

New-Item -ItemType Directory -Force -Path (Join-Path $TargetRoot "skills") | Out-Null

if (Test-Path $TargetSkill) {
    Remove-Item -Recurse -Force $TargetSkill
}

Copy-Item -Recurse -Force $SourceSkill $TargetSkill
Write-Host "[OK] Skill Design Max v2.5 installé dans : $TargetSkill" -ForegroundColor Green

if ($WithGlobalRule) {
    $GeminiRuleFile = Join-Path $TargetRoot "GEMINI.md"
    $MarkerStart = "<!-- design-max-global-rule -->"
    $MarkerEnd   = "<!-- /design-max-global-rule -->"
    $RuleBlock = @'

<!-- design-max-global-rule -->
## Design Max v2.5 (5 Règles Bloquantes, Audit Rendu Réel, Comparaison & Juge Séparé)
Pour toute demande impliquant de créer, designer, maquetter, modifier ou refondre un livrable visuel (site web, landing page, application, dashboard, composant UI, présentation PowerPoint `.pptx`, pitch deck, rapport PDF, email HTML ou animation) :
1. Lis et applique `design-max` (`SKILL.md`) : compare 2–3 directions en aperçu (`preview_directions.py`) avant de construire un nouveau projet, ou lis `design-lock.json` en premier sur un projet existant.
2. Valide avec les scripts (`audit_tokens.py`, `check_regression.py`, `audit_render.py` sur desktop + mobile ou `audit_pptx.py`) — `0` contrôle = `UNVERIFIED`, jamais `APPROVED` — puis fais critiquer les captures seules par un Juge séparé (`references/visual-judge.md`).
<!-- /design-max-global-rule -->
'@

    if (Test-Path $GeminiRuleFile) {
        $existing = Get-Content -Raw -Path $GeminiRuleFile
        $pattern = "(?s)" + [regex]::Escape($MarkerStart) + ".*?" + [regex]::Escape($MarkerEnd)
        if ($existing -match $pattern) {
            $updated = [regex]::Replace($existing, $pattern, $RuleBlock.Trim())
            Set-Content -Path $GeminiRuleFile -Value $updated -Encoding UTF8
            Write-Host "[OK] Règle globale Design Max v2.5 mise à jour dans : $GeminiRuleFile" -ForegroundColor Green
        } else {
            Add-Content -Path $GeminiRuleFile -Value $RuleBlock -Encoding UTF8
            Write-Host "[OK] Règle globale Design Max v2.5 ajoutée à : $GeminiRuleFile" -ForegroundColor Green
        }
    } else {
        Set-Content -Path $GeminiRuleFile -Value $RuleBlock.TrimStart() -Encoding UTF8
        Write-Host "[OK] Fichier de règle globale créé : $GeminiRuleFile" -ForegroundColor Green
    }
}
else {
    Write-Host "[INFO] Pour activer aussi le déclenchement systématique sur tous tes projets, relance avec : .\scripts\install.ps1 -WithGlobalRule" -ForegroundColor Cyan
}
