# One-line installer for Windows PowerShell 5.1+.
#   Vietnamese:  irm https://raw.githubusercontent.com/luonglb/claude-ai-search-seo-skill/main/install.ps1 | iex
#   English:     $env:SEO_LANG="en"; irm https://raw.githubusercontent.com/luonglb/claude-ai-search-seo-skill/main/install.ps1 | iex
# Installs the skill for Claude Code (~\.claude\skills) and, if Codex is present, for Codex (~\.codex\skills).
# Run it again to update. It only writes inside those two skill folders and ~\.seo-geo-audit\repo.
$ErrorActionPreference = "Stop"
$H = if ($env:SEO_INSTALL_HOME) { $env:SEO_INSTALL_HOME } else { $HOME }
$lang = if ($env:SEO_LANG -eq "en") { "en" } else { "vi" }
$repoUrl = if ($env:SEO_REPO) { $env:SEO_REPO } else { "https://github.com/luonglb/claude-ai-search-seo-skill.git" }
$cache = Join-Path $H ".seo-geo-audit\repo"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Can git / git is required: winget install Git.Git" -ForegroundColor Red; return
}
$py = $null
foreach ($c in @("python", "py")) {
    $cmd = Get-Command $c -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $py = $c; break }
}
if (-not $py) {
    Write-Host "Can Python 3 / Python 3 is required: winget install Python.Python.3.13" -ForegroundColor Yellow
}

if (Test-Path (Join-Path $cache ".git")) {
    git -C $cache pull --quiet --ff-only
} else {
    New-Item -ItemType Directory -Force (Split-Path $cache) | Out-Null
    git clone --quiet --depth 1 $repoUrl $cache
}

$src = if ($lang -eq "en") { Join-Path $cache "en" } else { $cache }
$name = if ($lang -eq "en") { "ai-search-seo-en" } else { "ai-search-seo" }
$roots = @(Join-Path $H ".claude\skills")
if (Test-Path (Join-Path $H ".codex")) { $roots += Join-Path $H ".codex\skills" }

foreach ($root in $roots) {
    $dst = Join-Path $root $name
    New-Item -ItemType Directory -Force $dst | Out-Null
    foreach ($f in @("SKILL.md", "checklist.md", "reference.md", "data-sources.md")) {
        Copy-Item (Join-Path $src $f) (Join-Path $dst $f) -Force
    }
    New-Item -ItemType Directory -Force (Join-Path $dst "scripts") | Out-Null
    Copy-Item (Join-Path $cache "scripts\*.py") (Join-Path $dst "scripts") -Force
    Write-Host "OK  $dst" -ForegroundColor Green
}

if ($py) { & $py -X utf8 -c "import sys; assert sys.version_info >= (3, 9)" ; if ($LASTEXITCODE -eq 0) { Write-Host "OK  Python" -ForegroundColor Green } }
if ($lang -eq "en") {
    Write-Host "`nDone. Open Claude Code or Codex and say: run an SEO GEO audit for https://your-site.com"
} else {
    Write-Host "`nXong. Mo Claude Code hoac Codex va noi: audit SEO GEO cho https://web-cua-ban.com"
}
