# Run by the user, any time. Copies the forward record from the server to data\record and checks it with the original test code. Changes nothing on the server.
param([Parameter(Mandatory)][string]$SshHost)
Set-Location (Join-Path $PSScriptRoot '..\..')
if (Test-Path data\record_new) { Remove-Item -Recurse -Force data\record_new }
scp -q -r "${SshHost}:/home/hqte/record" data\record_new
if ($LASTEXITCODE -ne 0 -or -not (Test-Path data\record_new\STATUS.md)) { 'The record could not be fetched; the last copy stays in data\record.'; exit 1 }
if (Test-Path data\record) { Remove-Item -Recurse -Force data\record }
Rename-Item data\record_new record
Get-Content data\record\STATUS.md
$env:PYTHONPATH = '.'
.venv\Scripts\python.exe -m scripts.record_check record data\record
