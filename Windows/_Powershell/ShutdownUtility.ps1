# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: PowerShell
# ☆ File Name: ShutdownTimer.ps1
# ☆ Date: 2026-12-25
# ☆
# ☆ Description: Interactive Møthership Ω shutdown timer with live progress bar,
# ☆              hover/clickable terminal buttons, and full keyboard fallback.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

[CmdletBinding()]
param(
    [double]$Minutes = -1
)

# ☆ Compile Win32 console input bridge once per session for true mouse click + hover support
if (-not ("MothershipConsole" -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class MothershipConsole
{
    private const int STD_INPUT_HANDLE = -10;
    private const uint ENABLE_PROCESSED_INPUT = 0x0001;
    private const uint ENABLE_LINE_INPUT      = 0x0002;
    private const uint ENABLE_ECHO_INPUT      = 0x0004;
    private const uint ENABLE_WINDOW_INPUT    = 0x0008;
    private const uint ENABLE_MOUSE_INPUT     = 0x0010;
    private const uint ENABLE_QUICK_EDIT_MODE = 0x0040;
    private const uint ENABLE_EXTENDED_FLAGS  = 0x0080;
    private const uint ENABLE_VT_INPUT        = 0x0200;

    private const ushort KEY_EVENT                = 0x0001;
    private const ushort MOUSE_EVENT              = 0x0002;
    private const ushort WINDOW_BUFFER_SIZE_EVENT = 0x0004;

    private const uint FROM_LEFT_1ST_BUTTON_PRESSED = 0x0001;
    private const uint MOUSE_MOVED  = 0x0001;
    private const uint DOUBLE_CLICK = 0x0002;

    private static IntPtr _hIn = IntPtr.Zero;
    private static uint _savedMode = 0;
    private static bool _hasSavedMode = false;

    [StructLayout(LayoutKind.Sequential)]
    public struct COORD
    {
        public short X;
        public short Y;
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct KEY_EVENT_RECORD
    {
        [MarshalAs(UnmanagedType.Bool)]
        public bool bKeyDown;
        public ushort wRepeatCount;
        public ushort wVirtualKeyCode;
        public ushort wVirtualScanCode;
        public char UnicodeChar;
        public uint dwControlKeyState;
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct MOUSE_EVENT_RECORD
    {
        public COORD dwMousePosition;
        public uint dwButtonState;
        public uint dwControlKeyState;
        public uint dwEventFlags;
    }

    [StructLayout(LayoutKind.Sequential)]
    public struct WINDOW_BUFFER_SIZE_RECORD
    {
        public COORD dwSize;
    }

    [StructLayout(LayoutKind.Explicit)]
    public struct INPUT_RECORD
    {
        [FieldOffset(0)] public ushort EventType;
        [FieldOffset(4)] public KEY_EVENT_RECORD KeyEvent;
        [FieldOffset(4)] public MOUSE_EVENT_RECORD MouseEvent;
        [FieldOffset(4)] public WINDOW_BUFFER_SIZE_RECORD WindowBufferSizeEvent;
    }

    public struct ConsoleEvt
    {
        public string Kind;   // "None", "Key", "Click", "Move", "Resize"
        public int X;
        public int Y;
        public char Char;
        public ushort VkCode;
    }

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern IntPtr GetStdHandle(int nStdHandle);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetConsoleMode(IntPtr hConsoleHandle, out uint lpMode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetConsoleMode(IntPtr hConsoleHandle, uint dwMode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetNumberOfConsoleInputEvents(IntPtr hConsoleInput, out uint lpcNumberOfEvents);

    [DllImport("kernel32.dll", EntryPoint = "ReadConsoleInputW", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool ReadConsoleInput(
        IntPtr hConsoleInput,
        [Out] INPUT_RECORD[] lpBuffer,
        uint nLength,
        out uint lpNumberOfEventsRead
    );

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool FlushConsoleInputBuffer(IntPtr hConsoleInput);

    public static bool EnableMouseMode()
    {
        _hIn = GetStdHandle(STD_INPUT_HANDLE);
        if (!GetConsoleMode(_hIn, out _savedMode))
        {
            _hasSavedMode = false;
            return false;
        }
        _hasSavedMode = true;

        uint newMode = (_savedMode | ENABLE_WINDOW_INPUT | ENABLE_MOUSE_INPUT | ENABLE_EXTENDED_FLAGS)
                     & ~(ENABLE_QUICK_EDIT_MODE | ENABLE_VT_INPUT | ENABLE_LINE_INPUT | ENABLE_ECHO_INPUT | ENABLE_PROCESSED_INPUT);

        if (!SetConsoleMode(_hIn, newMode))
            return false;

        FlushConsoleInputBuffer(_hIn);
        return true;
    }

    public static void RestoreMode()
    {
        if (_hasSavedMode && _hIn != IntPtr.Zero)
        {
            SetConsoleMode(_hIn, _savedMode);
            FlushConsoleInputBuffer(_hIn);
            _hasSavedMode = false;
        }
    }

    public static ConsoleEvt Poll()
    {
        var evt = new ConsoleEvt { Kind = "None" };
        if (!_hasSavedMode || _hIn == IntPtr.Zero)
            return evt;

        uint count = 0;
        if (!GetNumberOfConsoleInputEvents(_hIn, out count) || count == 0)
            return evt;

        INPUT_RECORD[] buf = new INPUT_RECORD[1];
        uint read = 0;
        if (!ReadConsoleInput(_hIn, buf, 1, out read) || read == 0)
            return evt;

        var rec = buf[0];
        if (rec.EventType == MOUSE_EVENT)
        {
            evt.X = rec.MouseEvent.dwMousePosition.X;
            evt.Y = rec.MouseEvent.dwMousePosition.Y;

            bool leftBtn = (rec.MouseEvent.dwButtonState & FROM_LEFT_1ST_BUTTON_PRESSED) != 0;
            uint flags = rec.MouseEvent.dwEventFlags;

            if (leftBtn && (flags == 0 || flags == DOUBLE_CLICK))
                evt.Kind = "Click";
            else if (flags == MOUSE_MOVED)
                evt.Kind = "Move";
        }
        else if (rec.EventType == KEY_EVENT && rec.KeyEvent.bKeyDown)
        {
            evt.Kind = "Key";
            evt.Char = rec.KeyEvent.UnicodeChar;
            evt.VkCode = rec.KeyEvent.wVirtualKeyCode;
        }
        else if (rec.EventType == WINDOW_BUFFER_SIZE_EVENT)
        {
            evt.Kind = "Resize";
        }

        return evt;
    }
}
'@
}

# ☆☆☆☆ Palette (Cozy Night Orbit) ☆☆☆☆
$esc      = [char]27
$cBorder  = "$esc[38;2;148;138;224m"   # Soft twilight lavender
$cGold    = "$esc[38;2;246;217;138m"   # Warm moon gold
$cText    = "$esc[38;2;232;230;245m"   # Starlight cream
$cMuted   = "$esc[38;2;142;138;175m"   # Dim orbit slate
$cUfo     = "$esc[38;2;168;198;240m"   # Cool silver-blue hull
$cCyan    = "$esc[38;2;116;214;224m"   # Cosmic teal progress
$cMint    = "$esc[38;2;130;215;200m"   # Soft mint (+5m / -5m)
$cLav     = "$esc[38;2;186;176;240m"   # Soft violet (Hide)
$cRose    = "$esc[38;2;244;135;162m"   # Coral-rose (Abort / <60s)
$cTrack   = "$esc[38;2;65;62;92m"      # Unfilled progress track
$cReset   = "$esc[0m"

# Hover pill styles
$cHoverAbort = "$esc[1;38;2;20;16;30;48;2;244;135;162m"
$cHoverTime  = "$esc[1;38;2;20;16;30;48;2;130;215;200m"
$cHoverHide  = "$esc[1;38;2;20;16;30;48;2;186;176;240m"

$InnerWidth = 62
$BoxHeight  = 14

function Invoke-AbortShutdown {
    $null = & shutdown /a 2>&1
    return $LASTEXITCODE
}

function Invoke-ArmShutdown {
    param([int]$Seconds)
    $null = & shutdown /s /t $Seconds 2>&1
    return $LASTEXITCODE
}

function Format-RemainingTime {
    param([double]$SecondsLeft)
    if ($SecondsLeft -lt 0) { $SecondsLeft = 0 }
    $ts = [TimeSpan]::FromSeconds([Math]::Ceiling($SecondsLeft))
    $hrs = [int][Math]::Floor($ts.TotalHours)
    return ("{0:00}:{1:00}:{2:00}" -f $hrs, $ts.Minutes, $ts.Seconds)
}

function Fit-Right {
    param([string]$Text, [int]$MaxLen)
    if ($Text.Length -gt $MaxLen) { return $Text.Substring(0, $MaxLen) }
    return $Text.PadRight($MaxLen)
}

# ☆☆☆☆ Entry Prompt (if -Minutes was not supplied) ☆☆☆☆
if ($Minutes -lt 0) {
    Write-Host ""
    Write-Host "  ${cBorder}╭──────────────────────${cGold} ✦ Møthership Ω ✦ ${cBorder}──────────────────────╮${cReset}"
    Write-Host "  ${cBorder}│${cUfo}      .---.      ${cText}Shutdown Timer Console                       ${cBorder}│${cReset}"
    Write-Host "  ${cBorder}│${cUfo}    _/_____\_    ${cMuted}Enter minutes (decimals ok) or 'c' to cancel ${cBorder}│${cReset}"
    Write-Host "  ${cBorder}╰──────────────────────────────────────────────────────────────╯${cReset}"
    Write-Host ""

    $rawInput = (Read-Host "  ${cGold}☆${cReset} Minutes until shutdown (or 'c' to cancel)").Trim()

    if ($rawInput -ieq 'c') {
        $rc = Invoke-AbortShutdown
        if ($rc -eq 0) {
            Write-Host "  ${cMint}☆${cReset} Scheduled shutdown aborted. Safe orbit, Melody ${cGold}☾${cReset}"
        }
        else {
            Write-Host "  ${cMuted}☆${cReset} No scheduled shutdown was active."
        }
        return
    }

    $parsed = 0.0
    if (-not [double]::TryParse($rawInput, [ref]$parsed) -or $parsed -lt 0) {
        Write-Host "  ${cRose}☆${cReset} Invalid input. Enter a non-negative number or 'c'."
        return
    }
    $Minutes = $parsed
}

$totalSeconds = [int][Math]::Round($Minutes * 60)
if ($totalSeconds -gt 315360000) {
    Write-Host "  ${cRose}☆${cReset} Value is too large. Keep it under 5,256,000 minutes."
    return
}

# Safety confirmation for immediate or sub-30s shutdown
if ($totalSeconds -lt 30) {
    $confirmNow = Read-Host "  ${cRose}☆${cReset} Shut down in $totalSeconds second(s)? Type 'y' to confirm"
    if ($confirmNow -ine 'y') {
        Write-Host "  ${cMuted}☆${cReset} Cancelled. No shutdown scheduled."
        return
    }
}

# Arm Windows background shutdown timer
$armCode = Invoke-ArmShutdown -Seconds $totalSeconds
if ($armCode -eq 1190) {
    $replace = Read-Host "  ${cGold}☆${cReset} A shutdown is already scheduled. Replace it? (y/n)"
    if ($replace -ine 'y') {
        Write-Host "  ${cMuted}☆${cReset} Kept existing shutdown timer."
        return
    }
    $null = Invoke-AbortShutdown
    $armCode = Invoke-ArmShutdown -Seconds $totalSeconds
}

if ($armCode -ne 0) {
    Write-Host "  ${cRose}☆${cReset} Could not schedule shutdown (shutdown.exe exit code $armCode)."
    return
}

$startTime = Get-Date
$endTime   = $startTime.AddSeconds($totalSeconds)

# Button definitions with exact 0-based X offsets matching the 66-col frame
# Line: "  │           [✦ Abort]    [+5m]    [-5m]    [☾ Hide]            │"
$buttons = @(
    @{ Id = "Abort"; Label = "[✦ Abort]"; Offset = 14; Width = 9; Normal = $cRose; Hover = $cHoverAbort },
    @{ Id = "Add5";  Label = "[+5m]";     Offset = 27; Width = 5; Normal = $cMint; Hover = $cHoverTime  },
    @{ Id = "Sub5";  Label = "[-5m]";     Offset = 36; Width = 5; Normal = $cMint; Hover = $cHoverTime  },
    @{ Id = "Hide";  Label = "[☾ Hide]";  Offset = 45; Width = 8; Normal = $cLav;  Hover = $cHoverHide  }
)

# ☆☆☆☆ Interactive Alt-Screen TUI Loop ☆☆☆☆
$origEncoding = [Console]::OutputEncoding
$mouseActive  = $false
$outcome      = "Hidden"
$statusNotice = ""
$noticeUntil  = [DateTime]::MinValue

try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    # Switch to alternate screen buffer, clear it, and hide cursor
    [Console]::Write("$esc[?1049h$esc[2J$esc[?25l")
    $mouseActive = [MothershipConsole]::EnableMouseMode()

    $hoveredId    = ""
    $lastHover    = ""
    $lastSecShown = -1
    $lastWinW     = -1
    $lastWinH     = -1
    $forceRedraw  = $true

    $leftCol = 0
    $topRow  = 0
    $btnRow  = 9

    while ($true) {
        $now = Get-Date
        $remainingSec = ($endTime - $now).TotalSeconds

        if ($remainingSec -le 0) {
            $outcome = "Expired"
            break
        }

        if ($statusNotice -and $now -gt $noticeUntil) {
            $statusNotice = ""
            $forceRedraw  = $true
        }

        # Check window dimensions and recenter if changed
        $winW = [Console]::WindowWidth
        $winH = [Console]::WindowHeight
        if ($winW -ne $lastWinW -or $winH -ne $lastWinH) {
            $lastWinW = $winW
            $lastWinH = $winH
            $leftCol  = [Math]::Max(0, [int][Math]::Floor(($winW - 66) / 2))
            $topRow   = [Math]::Max(0, [int][Math]::Floor(($winH - $BoxHeight) / 2))
            $btnRow   = $topRow + 9
            [Console]::Write("$esc[2J")
            $forceRedraw = $true
        }

        # Poll mouse + keyboard events (falls back to ReadKey if mouse API unavailable)
        $action = ""
        if ($mouseActive) {
            $evt = [MothershipConsole]::Poll()
            switch ($evt.Kind) {
                "Move" {
                    $hit = ""
                    if ($evt.Y -eq $btnRow) {
                        foreach ($b in $buttons) {
                            $x0 = $leftCol + $b.Offset
                            $x1 = $x0 + $b.Width - 1
                            if ($evt.X -ge $x0 -and $evt.X -le $x1) {
                                $hit = $b.Id
                                break
                            }
                        }
                    }
                    $hoveredId = $hit
                }
                "Click" {
                    if ($evt.Y -eq $btnRow) {
                        foreach ($b in $buttons) {
                            $x0 = $leftCol + $b.Offset
                            $x1 = $x0 + $b.Width - 1
                            if ($evt.X -ge $x0 -and $evt.X -le $x1) {
                                $action = $b.Id
                                break
                            }
                        }
                    }
                }
                "Key" {
                    $ch = [char]::ToLowerInvariant($evt.Char)
                    if ($evt.VkCode -eq 0x1B -or $evt.Char -eq [char]3 -or $ch -eq 'a' -or $ch -eq 'c') {
                        $action = "Abort"
                    }
                    elseif ($ch -eq '+' -or $ch -eq '=' -or $evt.VkCode -eq 0x26) {
                        $action = "Add5"
                    }
                    elseif ($ch -eq '-' -or $ch -eq '_' -or $evt.VkCode -eq 0x28) {
                        $action = "Sub5"
                    }
                    elseif ($ch -eq 'h' -or $ch -eq 'q' -or $evt.VkCode -eq 0x0D) {
                        $action = "Hide"
                    }
                }
                "Resize" {
                    $lastWinW = -1
                }
            }
        }
        elseif ([Console]::KeyAvailable) {
            $key = [Console]::ReadKey($true)
            $ch = [char]::ToLowerInvariant($key.KeyChar)
            if ($key.Key -eq [ConsoleKey]::Escape -or $ch -eq 'a' -or $ch -eq 'c') {
                $action = "Abort"
            }
            elseif ($ch -eq '+' -or $ch -eq '=' -or $key.Key -eq [ConsoleKey]::UpArrow) {
                $action = "Add5"
            }
            elseif ($ch -eq '-' -or $ch -eq '_' -or $key.Key -eq [ConsoleKey]::DownArrow) {
                $action = "Sub5"
            }
            elseif ($ch -eq 'h' -or $ch -eq 'q' -or $key.Key -eq [ConsoleKey]::Enter) {
                $action = "Hide"
            }
        }

        # Execute button / hotkey action
        if ($action -eq "Abort") {
            $rc = Invoke-AbortShutdown
            $outcome = if ($rc -eq 0) { "Aborted" } else { "AlreadyClear" }
            break
        }
        elseif ($action -eq "Hide") {
            $outcome = "Hidden"
            break
        }
        elseif ($action -eq "Add5") {
            $newSec = [int][Math]::Ceiling($remainingSec + 300)
            if ($newSec -le 315360000) {
                $null = Invoke-AbortShutdown
                if ((Invoke-ArmShutdown -Seconds $newSec) -eq 0) {
                    $endTime = $now.AddSeconds($newSec)
                    $totalSeconds = [Math]::Max(1, [int][Math]::Round(($endTime - $startTime).TotalSeconds))
                    $remainingSec = $newSec
                    $statusNotice = "☆ +5m added • new target $($endTime.ToString('HH:mm:ss'))"
                    $noticeUntil  = $now.AddSeconds(3.5)
                    $forceRedraw  = $true
                }
            }
            else {
                $statusNotice = "☆ Cannot exceed Windows max timer limit."
                $noticeUntil  = $now.AddSeconds(3.5)
                $forceRedraw  = $true
            }
        }
        elseif ($action -eq "Sub5") {
            $newSec = [int][Math]::Ceiling($remainingSec - 300)
            if ($newSec -lt 60) {
                $newSec = 60
                $msg = "☆ Floor clamped at 60s • use [✦ Abort] to cancel"
            }
            else {
                $msg = "☆ -5m trimmed • new target $(($now.AddSeconds($newSec)).ToString('HH:mm:ss'))"
            }
            if ($remainingSec -gt 60) {
                $null = Invoke-AbortShutdown
                if ((Invoke-ArmShutdown -Seconds $newSec) -eq 0) {
                    $endTime = $now.AddSeconds($newSec)
                    $totalSeconds = [Math]::Max(1, [int][Math]::Round(($endTime - $startTime).TotalSeconds))
                    $remainingSec = $newSec
                }
            }
            $statusNotice = $msg
            $noticeUntil  = $now.AddSeconds(3.5)
            $forceRedraw  = $true
        }

        $secShown = [int][Math]::Ceiling($remainingSec)
        if ($forceRedraw -or $secShown -ne $lastSecShown -or $hoveredId -ne $lastHover) {
            $lastSecShown = $secShown
            $lastHover    = $hoveredId
            $forceRedraw  = $false

            # Progress calculation (elapsed / total span)
            $elapsed  = [Math]::Max(0, ($now - $startTime).TotalSeconds)
            $span     = [Math]::Max(1, ($endTime - $startTime).TotalSeconds)
            $ratio    = [Math]::Min(1.0, [Math]::Max(0.0, $elapsed / $span))
            $pctStr   = ("{0:F1}%" -f ($ratio * 100.0)).PadLeft(6)

            $barWidth  = 36
            $filledLen = [int][Math]::Round($ratio * $barWidth)
            $emptyLen  = $barWidth - $filledLen

            $barColor = if ($remainingSec -le 60) { $cRose }
                        elseif ($remainingSec -le 300) { $cGold }
                        else { $cCyan }

            $filledStr = "█" * $filledLen
            $emptyStr  = "░" * $emptyLen

            $totalMinsLabel = [Math]::Round($span / 60, 1)
            $targetInfo = Fit-Right "Target  $($endTime.ToString('yyyy-MM-dd HH:mm:ss')) (${totalMinsLabel}m)" 45
            $leftInfo   = Fit-Right "Left    $(Format-RemainingTime $remainingSec) remaining" 45
            $statusInfo = Fit-Right "Status  Armed • background timer active" 45
            $greetInfo  = Fit-Right "Cozy night orbit, Melody ☾" 45

            # Assemble styled buttons line (fixed 62 inner visual columns)
            $b0 = $buttons[0]; $b0Style = if ($hoveredId -eq $b0.Id) { $b0.Hover } else { $b0.Normal }
            $b1 = $buttons[1]; $b1Style = if ($hoveredId -eq $b1.Id) { $b1.Hover } else { $b1.Normal }
            $b2 = $buttons[2]; $b2Style = if ($hoveredId -eq $b2.Id) { $b2.Hover } else { $b2.Normal }
            $b3 = $buttons[3]; $b3Style = if ($hoveredId -eq $b3.Id) { $b3.Hover } else { $b3.Normal }

            $btnLine = "           ${b0Style}$($b0.Label)${cReset}    ${b1Style}$($b1.Label)${cReset}    ${b2Style}$($b2.Label)${cReset}    ${b3Style}$($b3.Label)${cReset}            "
            $hintRaw = if ($mouseActive) {
                "    Click a button • Keys: [A/Esc] Abort [+/-] ±5m [H/Q] Hide"
            }
            else {
                "    Keys: [A/Esc] Abort  [+/-] ±5m  [H/Q] Hide (mouse off)   "
            }

            # Single-buffer frame render (flicker-free)
            $sb = [System.Text.StringBuilder]::new()
            $col = $leftCol + 1
            $r   = $topRow + 1

            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}╭────────────────${cGold} ✦ Møthership Ω • Shutdown ✦ ${cBorder}─────────────────╮${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│                                                              │${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${cUfo}      .---.      ${cText}$($greetInfo.Replace('☾', "${cGold}☾${cText}"))${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${cUfo}    _/_____\_    ${cMuted}$($statusInfo.Substring(0,8))${cMint}$($statusInfo.Substring(8))${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${cUfo}    '-(---)-'    ${cMuted}$($targetInfo.Substring(0,8))${cText}$($targetInfo.Substring(8))${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${cUfo}      /   \      ${cMuted}$($leftInfo.Substring(0,8))${barColor}$($leftInfo.Substring(8))${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│                                                              │${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${cMuted}    Progress  ${cBorder}[${barColor}${filledStr}${cTrack}${emptyStr}${cBorder}] ${barColor}${pctStr}${cReset}   ${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│                                                              │${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│${btnLine}${cBorder}│${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}│                                                              │${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cBorder}╰──────────────────────────────────────────────────────────────╯${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H${cMuted}$(Fit-Right $hintRaw 66)${cReset}"); $r++
            [void]$sb.Append("$esc[$r;${col}H  ${cGold}$(Fit-Right $statusNotice 62)${cReset}")

            [Console]::Write($sb.ToString())
        }

        Start-Sleep -Milliseconds 35
    }
}
finally {
    if ($mouseActive) { [MothershipConsole]::RestoreMode() }
    [Console]::Write("$esc[?25h$esc[?1049l")
    [Console]::OutputEncoding = $origEncoding
}

# ☆☆☆☆ Clean Exit Status on Main Shell Screen ☆☆☆☆
switch ($outcome) {
    "Aborted" {
        Write-Host "  ${cMint}☆${cReset} Shutdown aborted by Melody. Cozy night orbit resumed ${cGold}☾${cReset}"
    }
    "AlreadyClear" {
        Write-Host "  ${cMuted}☆${cReset} Timer closed (no pending Windows shutdown was active)."
    }
    "Hidden" {
        $leftFmt = Format-RemainingTime ($endTime - (Get-Date)).TotalSeconds
        Write-Host "  ${cLav}☾${cReset} HUD hidden • shutdown still armed for ${cGold}$($endTime.ToString('HH:mm:ss'))${cReset} ($leftFmt left). Run ${cRose}shutdown /a${cReset} to cancel."
    }
    "Expired" {
        Write-Host "  ${cGold}✦${cReset} Timer reached zero — initiating shutdown."
    }
}