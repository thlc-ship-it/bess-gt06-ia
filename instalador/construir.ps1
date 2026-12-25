# Monta o instalador do BESS GT-06 com um comando (mesmo padrao do Simulador SEP):
#     powershell -ExecutionPolicy Bypass -File instalador\construir.ps1
#
# 1) imagens (icone e assistente)  2) executavel com PyInstaller (app_desktop.py)  3) instalador com Inno Setup 6.7+
# Resultado: instalador\saida\Instalar_BESS_GT06.exe
# Os arquivos intermediarios (centenas de MB) ficam fora do OneDrive, em %LOCALAPPDATA%\BESS_GT06_build.
# (Mensagens sem acento de proposito: o PowerShell 5.1 le scripts sem BOM como ANSI.)
param([switch]$SemExecutavel)   # -SemExecutavel reaproveita o executavel ja gerado

$ErrorActionPreference = "Stop"
$proj = Split-Path -Parent $PSScriptRoot
$obra = Join-Path $env:LOCALAPPDATA "BESS_GT06_build"
$recursos = Join-Path $obra "recursos"
$dist = Join-Path $obra "dist\BESS_GT06"
$saida = Join-Path $PSScriptRoot "saida"

$iscc = Get-ChildItem "$env:LOCALAPPDATA\Programs\Inno Setup*\ISCC.exe", "C:\Program Files*\Inno Setup*\ISCC.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $iscc) { throw "Inno Setup nao encontrado. Instale com: winget install -e --id JRSoftware.InnoSetup" }

$py = @("py -3.14", "python") | Where-Object {
    try { Invoke-Expression "$_ -c 'import PySide6, PyInstaller, matplotlib, pandas'" 2>$null; $LASTEXITCODE -eq 0 } catch { $false } } | Select-Object -First 1
if (-not $py) { throw "Nenhum Python com PySide6, PyInstaller, matplotlib e pandas. Instale com: pip install PySide6-Essentials pyinstaller matplotlib pandas" }

New-Item -ItemType Directory -Force $recursos, $saida | Out-Null

Write-Host "1/3  Imagens e recursos"
Invoke-Expression "$py `"$PSScriptRoot\gerar_imagens.py`""
if ($LASTEXITCODE -ne 0) { throw "Falha ao gerar as imagens." }
Copy-Item "$PSScriptRoot\imagens\*" $recursos -Recurse -Force
Copy-Item "$PSScriptRoot\apresentacao.txt" $recursos -Force
$artigo = Join-Path $proj "..\Artigo\Artigo_GT06_BESS_IEEE.pdf"
if (Test-Path $artigo) { Copy-Item $artigo $recursos -Force } else { throw "Artigo nao encontrado em $artigo" }

if (-not $SemExecutavel) {
    Write-Host "2/3  Executavel (PyInstaller; leva alguns minutos)"
    Push-Location $proj
    try {
        $ErrorActionPreference = "Continue"   # o PyInstaller escreve o progresso na saida de erro
        Invoke-Expression ("$py -m PyInstaller --noconfirm --clean --windowed --name BESS_GT06 --icon `"$recursos\bess_gt06.ico`" " +
            "--distpath `"$obra\dist`" --workpath `"$obra\pyi`" --specpath `"$obra`" --log-level ERROR " +
            "--add-data `"$proj\data\processed\serie_horaria.csv;data\processed`" " +
            "--add-data `"$proj\data\processed\parametros_consolidados.json;data\processed`" " +
            "--add-data `"$proj\data\processed\qlearning_tabelas.npz;data\processed`" " +
            "--add-data `"$proj\data\processed\dqn_pesos.npz;data\processed`" " +
            "--add-data `"$proj\docs\resultados\resultados.csv;docs\resultados`" " +
            "--add-data `"$proj\docs\resultados\v3\mapa_viabilidade.csv;docs\resultados\v3`" " +
            "--add-data `"$proj\docs\resultados\v3\varredura.csv;docs\resultados\v3`" " +
            "--exclude-module streamlit --exclude-module pvlib --exclude-module tkinter --exclude-module IPython " +
            "--exclude-module pytest --exclude-module scipy --exclude-module pymupdf --exclude-module fitz app_desktop.py")
        $codigo = $LASTEXITCODE
        $ErrorActionPreference = "Stop"
        if ($codigo -ne 0) { throw "Falha no PyInstaller." }
    } finally { Pop-Location }
} else {
    Write-Host "2/3  Executavel reaproveitado"
}
if (-not (Test-Path "$dist\BESS_GT06.exe")) { throw "Executavel nao encontrado em $dist." }

Write-Host "3/3  Instalador (Inno Setup)"
& $iscc.FullName "/Q" "/DRecursos=$recursos" "/DDist=$dist" "/O$saida" (Join-Path $PSScriptRoot "bess_gt06.iss")
if ($LASTEXITCODE -ne 0) { throw "Falha no Inno Setup." }
$setup = Get-Item (Join-Path $saida "Instalar_BESS_GT06.exe")
Write-Host ("Pronto: {0}  ({1:N0} MB)" -f $setup.FullName, ($setup.Length / 1MB))
