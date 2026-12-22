[CmdletBinding()]
param([string]$ProjectRoot, [switch]$SomenteConfiguracao, [switch]$Validar)
$ErrorActionPreference = 'Stop'
$skillRoot = Split-Path -Parent $PSScriptRoot
$serverRoot = Join-Path $skillRoot 'mcp-server'
if (-not $ProjectRoot) { $ProjectRoot = $skillRoot }
$ProjectRoot = [IO.Path]::GetFullPath($ProjectRoot)
$nodeCommand = Get-Command node.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
$nodeMajor = [int]((& $nodeCommand.Source --version).TrimStart('v').Split('.')[0])
if ($nodeMajor -lt 24) { throw 'Use Node.js 24 ou superior para esta preparacao.' }

function Assert-NativeSuccess([string]$Step) {
    if ($LASTEXITCODE -ne 0) { throw "$Step falhou (codigo $LASTEXITCODE)." }
}

function Find-MediaTool([string]$Name) {
    $command = Get-Command "$Name.exe" -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($command) { return $command.Source }
    $candidate = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\$Name.exe"
    if (Test-Path -LiteralPath $candidate -PathType Leaf) { return $candidate }
    throw "Instale $Name e disponibilize o executavel no PATH antes de preparar o pacote."
}

$pythonPath = Join-Path $serverRoot '.venv\Scripts\python.exe'
if (-not $SomenteConfiguracao) {
    $npmCommand = Get-Command npm.cmd -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $uvCommand = Get-Command uv.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
    $null = Find-MediaTool 'ffmpeg'
    $null = Find-MediaTool 'ffprobe'
    Push-Location -LiteralPath $serverRoot
    try {
        & $npmCommand.Source ci
        Assert-NativeSuccess 'npm ci'
        if (-not (Test-Path -LiteralPath $pythonPath -PathType Leaf)) {
            & $uvCommand.Source venv .venv --python 3.11
            Assert-NativeSuccess 'Criacao do ambiente Python'
        }
        & $uvCommand.Source pip install --python $pythonPath -r requirements-metrics.txt
        Assert-NativeSuccess 'Instalacao das dependencias Python'
    } finally { Pop-Location }
}

$entry = [ordered]@{command=$nodeCommand.Source;args=@((Join-Path $serverRoot 'launch-portable.mjs'))}
$configDir = Join-Path $ProjectRoot 'configuracao'
$null = New-Item -ItemType Directory -Path $configDir -Force
$utf8 = [Text.UTF8Encoding]::new($false)
$fragment = [ordered]@{mcpServers=[ordered]@{'ig-download-mcp-server'=$entry}}
[IO.File]::WriteAllText((Join-Path $configDir 'claude-desktop.fragment.json'), ($fragment | ConvertTo-Json -Depth 30), $utf8)
$projectConfigPath = Join-Path $ProjectRoot '.mcp.json'
if (Test-Path -LiteralPath $projectConfigPath -PathType Leaf) {
    $projectConfig = Get-Content -LiteralPath $projectConfigPath -Raw | ConvertFrom-Json
    $backup = "$projectConfigPath.bak-$([DateTime]::Now.ToString('yyyyMMdd-HHmmssfff'))"
    Copy-Item -LiteralPath $projectConfigPath -Destination $backup
} else { $projectConfig = [pscustomobject]@{} }
if (-not $projectConfig.PSObject.Properties['mcpServers']) {
    $projectConfig | Add-Member -MemberType NoteProperty -Name mcpServers -Value ([pscustomobject]@{})
}
$projectConfig.mcpServers | Add-Member -MemberType NoteProperty -Name 'ig-download-mcp-server' -Value ([pscustomobject]$entry) -Force
[IO.File]::WriteAllText($projectConfigPath, ($projectConfig | ConvertTo-Json -Depth 30), $utf8)
Write-Host 'Configuracoes geradas dentro do pacote. Nenhuma configuracao global do Claude foi alterada.'

if ($Validar) {
    if (-not (Test-Path -LiteralPath $pythonPath -PathType Leaf)) { throw 'Execute primeiro a preparacao completa para criar .venv.' }
    Push-Location -LiteralPath $serverRoot
    try {
        & $nodeCommand.Source launch-portable.mjs --diagnose
        Assert-NativeSuccess 'Diagnostico dos executaveis'
        $npmCommand = Get-Command npm.cmd -CommandType Application -ErrorAction Stop | Select-Object -First 1
        & $npmCommand.Source test
        Assert-NativeSuccess 'Testes Node'
        & $pythonPath -m unittest discover -s test -p '*_test.py'
        Assert-NativeSuccess 'Testes Python'
        & $nodeCommand.Source scripts/verify-claude-portable.mjs
        Assert-NativeSuccess 'Protocolo MCP pelo iniciador portatil'
    } finally { Pop-Location }
}
Write-Host 'Pronto. Consulte LEIA-ME-PRIMEIRO.md para conectar o cliente escolhido.'
