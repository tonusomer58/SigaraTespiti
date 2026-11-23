$ErrorActionPreference = 'Stop'
$ppt = $null
$pres = $null
try {
    $ppt = New-Object -ComObject PowerPoint.Application
    $primaryPath = (Resolve-Path "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx").Path
    $secondaryPath = Join-Path (Get-Location) "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx"

    $v1 = (Resolve-Path "presentation_assets\video_live_indoor_h264.mp4").Path
    $p1 = (Resolve-Path "presentation_assets\poster_live_indoor.jpg").Path
    $v2 = (Resolve-Path "presentation_assets\video_campus_outdoor_h264.mp4").Path
    $p2 = (Resolve-Path "presentation_assets\poster_campus_outdoor.jpg").Path

    # Inches -> Points (1 inch = 72 pt)
    $leftPt = 0.75 * 72.0
    $topPt = 1.88 * 72.0
    $widthPt = 8.45 * 72.0
    $heightPt = 4.75 * 72.0

    $pres = $ppt.Presentations.Open($primaryPath, 0, 0, 0)

    $targets = @(
        @{ SlideIdx = 21; Video = $v1; Poster = $p1 },
        @{ SlideIdx = 22; Video = $v2; Poster = $p2 }
    )

    foreach ($t in $targets) {
        $slide = $pres.Slides.Item($t.SlideIdx)
        # Remove any existing media shapes on this slide before inserting fresh native video
        for ($k = $slide.Shapes.Count; $k -ge 1; $k--) {
            if ($slide.Shapes.Item($k).Type -eq 16) {
                $slide.Shapes.Item($k).Delete()
            }
        }
        # LinkToFile = $false (0), SaveWithDocument = $true (-1)
        $sh = $slide.Shapes.AddMediaObject2($t.Video, $false, $true, $leftPt, $topPt, $widthPt, $heightPt)
        $sh.MediaFormat.SetDisplayPictureFromFile($t.Poster)
        $sh.AnimationSettings.PlaySettings.PlayOnEntry = -1
        $sh.AnimationSettings.PlaySettings.LoopUntilStopped = -1
        $sh.AnimationSettings.PlaySettings.HideWhileNotPlaying = 0
        $sh.AnimationSettings.PlaySettings.PauseAnimation = 0
        $sh.AnimationSettings.PlaySettings.StopAfterSlides = 1
        Write-Output ("Embedded native PowerPoint video on Slide " + $t.SlideIdx + ": MediaType=" + $sh.MediaType + " DurationMs=" + $sh.MediaFormat.Length + " IsEmbedded=" + $sh.MediaFormat.IsEmbedded + " PlayOnEntry=" + $sh.AnimationSettings.PlaySettings.PlayOnEntry)
    }

    $pres.Save()
    $pres.Close()
    $pres = $null
    $ppt.Quit()
    $ppt = $null

    try {
        Copy-Item -Path $primaryPath -Destination $secondaryPath -Force
        Write-Output "Synced GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx successfully."
    } catch {
        Write-Output ("WARNING: Could not overwrite GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx (file may be open): " + $_.Exception.Message)
    }
} finally {
    if ($pres -ne $null) { try { $pres.Close() } catch {} }
    if ($ppt -ne $null) { try { $ppt.Quit() } catch {} }
}
