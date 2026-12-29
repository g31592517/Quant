# One Strategy Tester pass of the tester-only program. Sends nothing to a server. Needs the terminal closed.
param([string]$Symbol='XAUUSD',[string]$From='2023.01.01',[string]$To='2025.12.31')
$t="$env:APPDATA\MetaTrader 5"
if(Get-Process terminal64,metatester64 -ea 0 | Where-Object { $_.Path -like "$t\*" }){ 'terminal in use: nothing done'; exit 1 }
$ini="[Tester]`r`nExpert=HQTE\HQTE_A2_Parity`r`nSymbol=$Symbol`r`nPeriod=H1`r`nModel=1`r`nExecutionMode=0`r`nForwardMode=0`r`nVisual=0`r`nOptimization=0`r`nFromDate=$From`r`nToDate=$To`r`nDeposit=100000`r`nCurrency=USD`r`nLeverage=400`r`nUseLocal=1`r`nUseRemote=0`r`nUseCloud=0`r`nShutdownTerminal=1`r`nReplaceReport=1`r`n"
$f="$env:TEMP\hqte_parity.ini"; [IO.File]::WriteAllText($f,$ini)
$p=Start-Process "$t\terminal64.exe" -ArgumentList '/profile:Euro',"/config:`"$f`"" -PassThru
if(-not $p.WaitForExit(150000)){ "still running, PID $($p.Id)"; exit 2 }
$out="$env:APPDATA\MetaQuotes\Terminal\Common\Files\HQTE_parity.csv"
if(Test-Path $out){ New-Item -ItemType Directory -Force data\parity | Out-Null; Copy-Item $out "data\parity\${Symbol}.csv" -Force; "deals: $((Get-Content $out).Count - 1)" } else { 'no result file' }
