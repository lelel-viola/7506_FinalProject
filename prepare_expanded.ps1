param(
    [string]$Python = 'C:\anaconda\envs\mp1\python.exe',
    [string]$Archive = (Join-Path $PSScriptRoot 'CAIL2018_ALL_DATA.zip'),
    [string]$Output = (Join-Path $PSScriptRoot 'outputs\expanded'),
    [switch]$Smoke
)

# Four times the previous actual counts: 50/500/1520 -> 200/2000/6080.
$cailArguments = @(
    (Join-Path $PSScriptRoot 'prepare_cail.py'),
    '--archive', $Archive, '--archive-profile', 'large', '--dev-from-train',
    '--dev-size', '200', '--test-size', '2000', '--reference-size', '6080',
    '--scan-limit', '500000', '--candidate-limit', '10000', '--output', $Output
)
if ($Smoke) {
    $cailArguments += @('--smoke', '--candidate-limit', '500')
}
& $Python @cailArguments
exit $LASTEXITCODE
