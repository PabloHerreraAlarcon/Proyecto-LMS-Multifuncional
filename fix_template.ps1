# Fix the broken Django template span tag
$f = "C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_detail.html"

# Read preserving encoding
$bytes = [System.IO.File]::ReadAllBytes($f)
$text = [System.Text.Encoding]::UTF8.GetString($bytes)

# The broken pattern (multi-line span with broken template tags)
$patterns = @(
    # Pattern 1: span split across 4 lines
    '                                <span\r\n                                    class="badge {% if prev_attempt.passed %}bg-success{% else %}bg-danger{% endif %} rounded-pill">{{\r\n                                    prev_attempt.score }}% - {% if prev_attempt.passed %}Aprobado{% else %}Reprobado{%\r\n                                    endif %}</span>',
    # Pattern 2: LF only version
    '                                <span\n                                    class="badge {% if prev_attempt.passed %}bg-success{% else %}bg-danger{% endif %} rounded-pill">{{\n                                    prev_attempt.score }}% - {% if prev_attempt.passed %}Aprobado{% else %}Reprobado{%\n                                    endif %}</span>'
)

$replacement = '                                <span class="badge {% if prev_attempt.passed %}bg-success{% else %}bg-danger{% endif %} rounded-pill">{{ prev_attempt.score }}% - {% if prev_attempt.passed %}Aprobado{% else %}Reprobado{% endif %}</span>'

$fixed = $false
foreach ($pattern in $patterns) {
    if ($text.Contains($pattern)) {
        $text = $text.Replace($pattern, $replacement)
        $fixed = $true
        Write-Host "Fixed using pattern match!"
        break
    }
}

if (-not $fixed) {
    # Fallback: use regex to find and fix
    if ($text -match 'Reprobado\{%\s+endif\s+%\}') {
        Write-Host "Found broken pattern via regex, fixing..."
        $text = $text -replace '<span\s+class="badge \{% if prev_attempt\.passed %\}bg-success\{% else %\}bg-danger\{% endif %\} rounded-pill">\{\{\s+prev_attempt\.score \}\}% - \{% if prev_attempt\.passed %\}Aprobado\{% else %\}Reprobado\{%\s+endif %\}</span>', $replacement
        $fixed = $true
    }
}

if ($fixed) {
    # Save as UTF-8 without BOM (same as original)
    $utf8noBom = New-Object System.Text.UTF8Encoding $false
    [System.IO.File]::WriteAllText($f, $text, $utf8noBom)
    Write-Host "SAVED! File fixed successfully."
} else {
    Write-Host "WARNING: Pattern not found. Let me show what's around 'Aprobado':"
    $idx = $text.IndexOf("Aprobado")
    if ($idx -ge 0) {
        $start = [Math]::Max(0, $idx - 100)
        $len = [Math]::Min(250, $text.Length - $start)
        Write-Host $text.Substring($start, $len)
    }
}

# Verify
$verifyText = [System.IO.File]::ReadAllText($f)
if ($verifyText.Contains('Reprobado{% endif %}</span>')) {
    Write-Host "VERIFIED: Template tags are correct!"
} else {
    Write-Host "VERIFY FAILED: Tags still broken"
}
