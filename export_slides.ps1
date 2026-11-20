$ErrorActionPreference = 'Stop'
try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $filePath = Resolve-Path "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx"
    if (Test-Path "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx") {
        $tOrig = (Get-Item "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx").LastWriteTime
        $tGuncel = (Get-Item "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx").LastWriteTime
        if ($tGuncel -gt $tOrig) {
            $filePath = Resolve-Path "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx"
        }
    }
    $pres = $ppt.Presentations.Open($filePath, 1, 0, 0)
    
    $exportDir = Join-Path (Get-Location) "slide_exports"
    if (!(Test-Path $exportDir)) {
        New-Item -ItemType Directory -Path $exportDir | Out-Null
    }
    
    for ($i = 1; $i -le $pres.Slides.Count; $i++) {
        $outFile = Join-Path $exportDir ("slide_" + $i + ".png")
        $pres.Slides.Item($i).Export($outFile, "PNG", 1920, 1080)
    }
    Write-Output "Successfully exported all $($pres.Slides.Count) slides!"
    $pres.Close()
    $ppt.Quit()
} catch {
    Write-Output ("Export Error: " + $_.Exception.Message)
}
