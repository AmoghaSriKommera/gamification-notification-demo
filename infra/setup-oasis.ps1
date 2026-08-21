$ErrorActionPreference = "Stop"

$dir = Join-Path $PSScriptRoot "oasis"

if (!(Test-Path $dir)) {
    git clone --depth 1 https://github.com/isuru89/oasis.git $dir
}

Write-Host "OASIS source is in $dir"
Write-Host ""
Write-Host "Prerequisites: Docker Desktop, Git, and JDK 11+."
Write-Host "The official OASIS quick demo builds its Docker images with build.sh."
Write-Host "If you have Git Bash installed, run:"
Write-Host "  cd $dir"
Write-Host "  sh build.sh"
Write-Host ""
Write-Host "Then open:"
Write-Host "  http://localhost:8010/api/swagger-ui/index.html?configUrl=/api/v3/api-docs/swagger-config"
