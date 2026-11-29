param(
    [Parameter(Mandatory)][string]$Managed,
    [string]$Ogg = (Join-Path $PSScriptRoot 'FMVFioAbertura.ogg'),
    [string]$Saida = (Join-Path $PSScriptRoot 'FMVFioAbertura.akb.bytes')
)

$ErrorActionPreference = 'Stop'
$managedPath = (Resolve-Path -LiteralPath $Managed).ProviderPath
$oggPath = (Resolve-Path -LiteralPath $Ogg).ProviderPath
$saidaPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Saida)

[void][Reflection.Assembly]::LoadFrom((Join-Path $managedPath 'UnityEngine.dll'))
[void][Reflection.Assembly]::LoadFrom((Join-Path $managedPath 'Memoria.Prime.dll'))
$assembly = [Reflection.Assembly]::LoadFrom((Join-Path $managedPath 'Assembly-CSharp.dll'))
$soundType = $assembly.GetType('SoundProfile', $true)
$movieType = $assembly.GetType('SoundProfileType', $true)
$loader = $assembly.GetType('SoundLoaderResources', $true)
$wrap = $loader.GetMethod('ReadAkbDataFromOgg', [Reflection.BindingFlags]'Public,Static')
if ($null -eq $wrap) {
    throw 'Esta instalação do Memoria não expõe ReadAkbDataFromOgg.'
}

$sound = [Activator]::CreateInstance($soundType)
$sound.SoundProfileType = [Enum]::Parse($movieType, 'MovieAudio')
$bytes = [IO.File]::ReadAllBytes($oggPath)
$parameters = [object[]]::new(2)
$parameters[0] = $sound
$parameters[1] = $bytes
[byte[]]$movieAudio = $wrap.Invoke($null, $parameters)

$headerLength = 304
if ($movieAudio.Length -lt $headerLength + $bytes.Length -or
    $movieAudio.Length % 16 -ne 0 -or
    [Text.Encoding]::ASCII.GetString($movieAudio, 0, 4) -ne 'AKB2' -or
    [Text.Encoding]::ASCII.GetString($movieAudio, $headerLength, 4) -ne 'OggS') {
    throw 'O encapsulador do Memoria devolveu um arquivo AKB inesperado.'
}

[IO.File]::WriteAllBytes($saidaPath, $movieAudio)
Write-Output "$saidaPath gravado pelo encapsulador nativo do Memoria ($($movieAudio.Length) bytes)."
