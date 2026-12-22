param(
    [Parameter(Mandatory = $true)]
    [string]$SourcePath,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [string]$BaseName = "thumbnail-yt-short",
    [int]$Width = 1080,
    [int]$Height = 1920,
    [long]$JpegQuality = 92
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

if (-not (Test-Path -LiteralPath $SourcePath)) {
    throw "Source image not found: $SourcePath"
}
if (-not (Test-Path -LiteralPath $OutputDir)) {
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
}

$outPng = Join-Path $OutputDir ($BaseName + ".png")
$outJpg = Join-Path $OutputDir ($BaseName + ".jpg")

$src = [System.Drawing.Image]::FromFile($SourcePath)
try {
    $targetAspect = $Width / $Height
    $srcAspect = $src.Width / $src.Height

    if ($srcAspect -lt $targetAspect) {
        $cropW = $src.Width
        $cropH = [int][Math]::Round($src.Width / $targetAspect)
        $cropX = 0
        $cropY = [int][Math]::Floor(($src.Height - $cropH) / 2)
    } else {
        $cropH = $src.Height
        $cropW = [int][Math]::Round($src.Height * $targetAspect)
        $cropX = [int][Math]::Floor(($src.Width - $cropW) / 2)
        $cropY = 0
    }

    $bmp = New-Object System.Drawing.Bitmap($Width, $Height)
    try {
        $bmp.SetResolution(96, 96)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        try {
            $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
            $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
            $g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality

            $srcRect = New-Object System.Drawing.Rectangle($cropX, $cropY, $cropW, $cropH)
            $dstRect = New-Object System.Drawing.Rectangle(0, 0, $Width, $Height)
            $g.DrawImage($src, $dstRect, $srcRect, [System.Drawing.GraphicsUnit]::Pixel)
        } finally {
            $g.Dispose()
        }

        $bmp.Save($outPng, [System.Drawing.Imaging.ImageFormat]::Png)

        $jpegCodec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() |
            Where-Object { $_.MimeType -eq "image/jpeg" }
        $encParams = New-Object System.Drawing.Imaging.EncoderParameters(1)
        $encParams.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter(
            [System.Drawing.Imaging.Encoder]::Quality,
            $JpegQuality
        )
        $bmp.Save($outJpg, $jpegCodec, $encParams)
    } finally {
        $bmp.Dispose()
    }
} finally {
    $src.Dispose()
}

Get-Item -LiteralPath $outPng, $outJpg | Select-Object FullName, Length | Format-Table -AutoSize
