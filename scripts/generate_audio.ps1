param(
  [string]$ManifestPath = "$PSScriptRoot\audio_manifest.json"
)

Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = 0

$maleVoice = ($synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Gender -eq 'Male' } | Select-Object -First 1).VoiceInfo.Name
$femaleVoice = ($synth.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Gender -eq 'Female' } | Select-Object -First 1).VoiceInfo.Name
if (-not $maleVoice) { $maleVoice = $synth.Voice.Name }
if (-not $femaleVoice) { $femaleVoice = $synth.Voice.Name }

$items = Get-Content -Raw -Path $ManifestPath | ConvertFrom-Json
$count = 0

foreach ($item in $items) {
  $dir = Split-Path -Parent $item.path
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

  $pb = New-Object System.Speech.Synthesis.PromptBuilder
  $first = $true
  foreach ($seg in $item.segments) {
    if (-not $first) {
      $pb.AppendBreak([TimeSpan]::FromMilliseconds(450))
    }
    $first = $false
    $voiceName = if ($seg.gender -eq 'male') { $maleVoice } else { $femaleVoice }
    $pb.StartVoice($voiceName)
    $pb.AppendText($seg.text)
    $pb.EndVoice()
  }

  $synth.SetOutputToWaveFile($item.path)
  $synth.Speak($pb)
  $synth.SetOutputToNull()
  $count++
}

$synth.Dispose()
Write-Output "Generated $count WAV audio files."
