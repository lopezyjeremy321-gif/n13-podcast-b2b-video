# Sintetiza cada línea con una voz local de Windows (SAPI). Entrada: JSON con [{texto, voz, salida}]. Sin red, sin claves.
param([Parameter(Mandatory = $true)][string]$Lista)
Add-Type -AssemblyName System.Speech
$items = Get-Content -Raw -Encoding UTF8 $Lista | ConvertFrom-Json
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(22050, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($it in $items) {
    $s.SelectVoice($it.voz)
    $s.Rate = 0
    $s.SetOutputToWaveFile($it.salida, $fmt)
    $s.Speak($it.texto)
    $s.SetOutputToNull()
}
$s.Dispose()
