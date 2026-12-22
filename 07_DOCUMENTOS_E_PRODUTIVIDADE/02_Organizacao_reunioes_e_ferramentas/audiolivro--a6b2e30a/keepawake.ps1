# Mantém o notebook acordado (na tomada) enquanto o audiolivro é gerado e restaura a configuração original ao final.
$root = Split-Path -Parent $PSScriptRoot
$bk  = Join-Path $root "power_backup.json"
$log = Join-Path $root "power_restore.log"

function Get-Idx($sub, $set) {
    $o = (powercfg /query SCHEME_CURRENT $sub $set) -join "`n"
    $m = [regex]::Matches($o, '0x[0-9a-fA-F]+')
    return [int]$m[$m.Count - 2].Value      # penúltimo valor = índice CA (tomada); o último é CC (bateria)
}
function Job {
    Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
        Where-Object { $_.CommandLine -match 'run\.py' -and $_.CommandLine -match '\bresto\b' }
}

if (-not (Test-Path $bk)) {   # nunca sobrescreve o backup dos valores originais
    @{ standby = Get-Idx SUB_SLEEP STANDBYIDLE; hibernate = Get-Idx SUB_SLEEP HIBERNATEIDLE; lid = Get-Idx SUB_BUTTONS LIDACTION } |
        ConvertTo-Json | Set-Content $bk -Encoding utf8
}
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP STANDBYIDLE 0
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP HIBERNATEIDLE 0
powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0
powercfg /setactive SCHEME_CURRENT
"$(Get-Date -Format s) aplicado: sem suspensão na tomada" | Add-Content $log

while (Job) { Start-Sleep -Seconds 20 }

$o = Get-Content $bk -Raw | ConvertFrom-Json
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP STANDBYIDLE $o.standby
powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP HIBERNATEIDLE $o.hibernate
powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION $o.lid
powercfg /setactive SCHEME_CURRENT
Remove-Item $bk -Force
"$(Get-Date -Format s) restaurado: suspensão $($o.standby)s, hibernação $($o.hibernate)s, tampa $($o.lid)" | Add-Content $log
