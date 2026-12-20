# Windows OCR (ekrandan yazi okuma) dil paketleri: Ingilizce, Turkce, Ibranice
$caps = Get-WindowsCapability -Online | Where-Object Name -like 'Language.OCR*'
foreach ($l in 'en-US', 'tr-TR', 'he-IL') {
    $c = $caps | Where-Object Name -like "Language.OCR~~~$l*" | Select-Object -First 1
    if (-not $c) { Write-Host "$l : bulunamadi" -f Yellow; continue }
    if ($c.State -eq 'Installed') { Write-Host "$l : zaten hazir" -f Green; continue }
    Write-Host "$l : ekleniyor (internetten iner, 1-2 dk)..." -f Cyan
    try { Add-WindowsCapability -Online -Name $c.Name | Out-Null; Write-Host "$l : tamam" -f Green }
    catch { Write-Host "$l : eklenemedi - $_" -f Red }
}
Write-Host ""
Read-Host "Bitti. Enter ile kapat"
