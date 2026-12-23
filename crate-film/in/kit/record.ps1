param([string]$Name, [int]$Seconds, [uint32]$StudioPid, [long]$Hwnd, [int]$X = 286, [int]$Y = 216, [int]$W = 1920, [int]$H = 1080)
Set-Location $PSScriptRoot
Add-Type -Path .\FilmTools.dll
$ff = 'C:\Program Files\Lian-Li\L-Connect 3\x64\ffmpeg.exe'
$window = [IntPtr]$Hwnd
# Topmost without moving or sizing, only while filming.
[void][Win]::SetWindowPos($window, [IntPtr](-1), 0, 0, 0, 0, 0x13)
Start-Sleep 1
$sound = Start-ThreadJob { param($dll, $p, $s, $out) Add-Type -Path $dll; [ProcessSound]::Record($p, $s, $out) } -ArgumentList "$PSScriptRoot\FilmTools.dll", $StudioPid, $Seconds, "$PSScriptRoot\$Name.wav"
$start = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
"$start" | Set-Content "$Name.start"
& $ff -y -hide_banner -loglevel info -nostats -f lavfi -i "ddagrab=output_idx=0:framerate=60:video_size=${W}x${H}:offset_x=${X}:offset_y=${Y}:draw_mouse=0" -t $Seconds -c:v h264_nvenc -preset p5 -rc constqp -qp 14 "$Name.mkv" 2>&1 | ForEach-Object { "$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()) $_" } | Set-Content "$Name.log"
[void][Win]::SetWindowPos($window, [IntPtr](-2), 0, 0, 0, 0, 0x13)
"sound: " + (Receive-Job $sound -Wait)
Get-Content "$Name.log" | Select-Object -Last 14
Get-Item "$Name.mkv", "$Name.wav" -ErrorAction SilentlyContinue | Select-Object Name, Length
