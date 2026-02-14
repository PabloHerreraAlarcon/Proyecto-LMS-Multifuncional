# Verify the file is correctly encoded now
$f = "C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_detail.html"
$bytes = [System.IO.File]::ReadAllBytes($f)
Write-Host "File size: $($bytes.Length) bytes"

# Find "Lecci" pattern (76 101 99 99 105)
for ($i = 0; $i -lt $bytes.Length - 10; $i++) {
    if ($bytes[$i] -eq 76 -and $bytes[$i+1] -eq 101 -and $bytes[$i+2] -eq 99 -and $bytes[$i+3] -eq 99 -and $bytes[$i+4] -eq 105) {
        $nextBytes = $bytes[($i+5)..($i+8)]
        Write-Host "Found 'Lecci' at byte $i, next bytes: $($nextBytes -join ' ')"
        # Correct UTF-8 for ó is: 195 179 (C3 B3)
        # Double-encoded would be: 195 131 194 179
        if ($nextBytes[0] -eq 195 -and $nextBytes[1] -eq 179) {
            Write-Host "  -> CORRECT UTF-8 encoding for ó"
        } elseif ($nextBytes[0] -eq 195 -and $nextBytes[1] -eq 131) {
            Write-Host "  -> STILL DOUBLE-ENCODED!"
        }
        break
    }
}
