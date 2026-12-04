# Applies the Lima cursor scheme (and optionally changes the pointer size).
#   .\apply-lima.ps1              -> re-apply at the current size
#   .\apply-lima.ps1 -Size 96     -> change the size (32 = default, 64, 96, 128 ...) and re-apply
# Use THIS script to change the size: the Windows Accessibility slider resets the
# pointers to the default set every time you move it.
param([int]$Size = 0)

$k = 'HKCU:\Control Panel\Cursors'
$scheme = (Get-ItemProperty 'HKCU:\Control Panel\Cursors\Schemes').'Lima'
if (-not $scheme) { Write-Error 'The Lima scheme is not installed (run install.inf first).'; exit 1 }

if ($Size -gt 0) {
    Set-ItemProperty $k -Name CursorBaseSize -Value $Size -Type DWord
}

$vals  = $scheme -split ','
$names = 'Arrow','Help','AppStarting','Wait','Crosshair','IBeam','NWPen','No','SizeNS','SizeWE','SizeNWSE','SizeNESW','SizeAll','UpArrow','Hand','Pin','Person'
for ($i = 0; $i -lt $names.Count; $i++) {
    Set-ItemProperty $k -Name $names[$i] -Value $vals[$i] -Type ExpandString
}
Set-ItemProperty $k -Name '(default)' -Value 'Lima'
Set-ItemProperty $k -Name 'Scheme Source' -Value 1 -Type DWord

Add-Type -Namespace Lima -Name Native -MemberDefinition '[System.Runtime.InteropServices.DllImport("user32.dll", SetLastError=true)] public static extern bool SystemParametersInfo(uint a, uint b, IntPtr c, uint d);'
[void][Lima.Native]::SystemParametersInfo(0x57, 0, [IntPtr]::Zero, 0)   # SPI_SETCURSORS: reload pointers
$current = (Get-ItemProperty $k).CursorBaseSize
Write-Host "Lima applied. Pointer size: $current px."
