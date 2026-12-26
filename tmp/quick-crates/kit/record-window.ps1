# Like record.ps1, but films one window by its handle. It works while other windows cover it, so nothing has to be moved to
# the front, and no other window can get into the picture. Needs ffmpeg 8 or newer (gfxcapture).
# X and Y: the corner of the 3D view, counted from the corner of the window.
param([string]$Name, [int]$Seconds, [uint32]$StudioPid, [long]$Hwnd, [int]$X = 145, [int]$Y = 196, [int]$W = 1920, [int]$H = 1080, [float]$Gain = 1)
Set-Location $PSScriptRoot
Add-Type -Path .\FilmTools.dll
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Idle { [StructLayout(LayoutKind.Sequential)] struct L { public uint s; public uint t; }
[DllImport("user32.dll")] static extern bool GetLastInputInfo(ref L l);
public static double Sec() { L l = new L(); l.s = 8; GetLastInputInfo(ref l); return unchecked((uint)Environment.TickCount - l.t) / 1000.0; } }
'@
$ff = 'D:\hermes\data\tools\ffmpeg-9.0.1-win32-x64\bin\ffmpeg.exe'
"idle before: $([Idle]::Sec()) s"
$sound = Start-ThreadJob { param($dll, $p, $s, $out, $g) Add-Type -Path $dll; $at = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds(); "at $at " + [ProcessSound]::Record($p, $s, $out, $g) } -ArgumentList "$PSScriptRoot\FilmTools.dll", $StudioPid, $Seconds, "$PSScriptRoot\$Name.wav", $Gain
$start = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
& $ff -y -hide_banner -loglevel info -nostats -f lavfi -i "gfxcapture=hwnd=${Hwnd}:capture_cursor=0:max_framerate=60" -t $Seconds -vf "hwdownload,format=bgra,crop=${W}:${H}:${X}:${Y},format=yuv420p" -c:v h264_nvenc -preset p5 -rc constqp -qp 14 "$Name.mkv" 2>&1 | ForEach-Object { "$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) $_" } | Set-Content "$Name.log"
$idle = [Idle]::Sec()
"idle after: $idle s, somebody used the PC during the take: $($idle -lt $Seconds)"
"ffmpeg started at $start, sound " + (Receive-Job $sound -Wait)
Get-Content "$Name.log" | Select-Object -Last 8
Get-Item "$Name.mkv", "$Name.wav" -ErrorAction SilentlyContinue | ForEach-Object { "$($_.Name) $($_.Length)" }
