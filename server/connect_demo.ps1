# Run by the user. Logs the server's MT5 into the DEMO account. The password goes only through the encrypted SSH connection.
param([string]$SshHost)
if(-not $SshHost){ $SshHost = Read-Host 'SSH host name' }
$l = Read-Host 'Demo login number'; $s = Read-Host 'Broker server name'
if($s -notmatch 'demo'){ 'This is not a demo server. Nothing sent.'; exit 1 }
$OutputEncoding = New-Object Text.UTF8Encoding $false   # keeps special characters intact
$sec = Read-Host 'Demo password' -AsSecureString
$b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
try { "$l`n$([Runtime.InteropServices.Marshal]::PtrToStringBSTR($b))`n$s" | ssh $SshHost "tr -d '\r' | sed '1s/^\xEF\xBB\xBF//' | bash /home/hqte/hq.sh login" }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
