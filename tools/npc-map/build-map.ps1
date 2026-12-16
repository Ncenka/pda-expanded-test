<#
  Builds src\gamedata\configs\plugins\dux_npc_portraits.ltx: for every NPC profile whose icon is a faction emblem
  (ui_inGame3_ico_*, Dux's Innemurable Characters Kit), the closest portrait of the same faction.

  Usage (from the workspace root):
    powershell -ExecutionPolicy Bypass -File mods\hd-pda-icons-overhaul\tools\npc-map\build-map.ps1
    ... -Profiles 'v33 - going even crazier','G.A.M.M.A'

  Reads only (never writes to F:\GAMMA):
    - vanilla profiles and texture lists: reference\anomaly-1.5.3\configs
    - each MO2 profile's enabled mods (modlist.txt), the file that wins for every relative path
  A portrait is used only if its texture id exists in EVERY listed profile.

  Matching per emblem model (visual), within the same model folder (= faction):
    + shared name parts (rare parts count more, IDF), + same head class (exo / mask / open),
    - rank distance, - small penalty per earlier use of the portrait (spreads faces).
  Report: reports\npc-portraits-fix-map.csv
#>
param(
    [string[]]$Profiles = @(),
    [string]$GammaRoot = 'F:\GAMMA'
)
$ErrorActionPreference = 'Stop'
$modDir = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$root   = Split-Path (Split-Path $modDir -Parent) -Parent
$vanilla = Join-Path $root 'reference\anomaly-1.5.3\configs'
$outLtx = Join-Path $modDir 'src\08 NPC portraits fix\gamedata\configs\plugins\dux_npc_portraits.ltx'
$report = Join-Path $root 'reports\npc-portraits-fix-map.csv'

if ($Profiles.Count -eq 0) {
    $sel = (Select-String -Path (Join-Path $GammaRoot 'ModOrganizer.ini') -Pattern '^selected_profile=').Line
    $active = $sel -replace '^selected_profile=(@ByteArray\()?', '' -replace '\)$', ''
    $Profiles = @($active, 'G.A.M.M.A') | Select-Object -Unique
}

function Get-WinningFiles([string]$profile, [string]$sub, [string]$filter) {
    $list = Join-Path $GammaRoot "profiles\$profile\modlist.txt"
    if (-not (Test-Path $list)) { throw "No modlist: $list" }
    $mods = @(Get-Content $list | Where-Object { $_ -like '+*' } | ForEach-Object { $_.Substring(1) })
    [array]::Reverse($mods)   # modlist.txt is highest priority first
    $win = @{}
    $base = Join-Path $vanilla $sub
    if (Test-Path $base) {
        Get-ChildItem $base -Recurse -Filter $filter | ForEach-Object { $win[$_.FullName.Substring($base.Length).ToLower()] = $_.FullName }
    }
    foreach ($m in $mods) {
        $d = Join-Path $GammaRoot "mods\$m\gamedata\configs\$sub"
        if (-not (Test-Path $d)) { continue }
        Get-ChildItem $d -Recurse -Filter $filter | Where-Object { $_.Name -notmatch 'alao' } |
            ForEach-Object { $win[$_.FullName.Substring($d.Length).ToLower()] = $_.FullName }
    }
    return $win
}

$rxChar = [regex]'(?s)<specific_character\s+id\s*=\s*"([^"]+)"[^>]*>(.*?)</specific_character>'
$rxIcon = [regex]'<icon>\s*([^<\s]+)'
$rxVis  = [regex]'<visual>\s*([^<\s]+)'
$rxTex  = [regex]'<texture\s+id\s*=\s*"([^"]+)"'
$rxRank = [regex]'sim_default_[a-z]+_(\d)'

$texSets = @()
$emb = @{}      # visual(lower, /) -> @{ folder; ranks(list); emblem }
$pool = @{}     # icon -> @{ folder; visuals(hash); ranks(list) }
foreach ($p in $Profiles) {
    $tex = New-Object 'System.Collections.Generic.HashSet[string]'
    foreach ($f in (Get-WinningFiles $p 'ui\textures_descr' '*.xml').Values) {
        foreach ($m in $rxTex.Matches([IO.File]::ReadAllText($f))) { [void]$tex.Add($m.Groups[1].Value) }
    }
    $texSets += ,$tex
    foreach ($f in (Get-WinningFiles $p 'gameplay' 'character_desc*.xml').Values) {
        foreach ($b in $rxChar.Matches([IO.File]::ReadAllText($f))) {
            $id = $b.Groups[1].Value; $x = $b.Groups[2].Value
            $i = $rxIcon.Match($x); $v = $rxVis.Match($x)
            if (-not ($i.Success -and $v.Success)) { continue }
            $icon = $i.Groups[1].Value
            $vis = $v.Groups[1].Value.ToLower().Replace('\', '/')
            $parts = $vis.Split('/')
            if ($parts.Count -lt 3) { continue }
            $folder = $parts[1]
            $r = $rxRank.Match($id); $rank = if ($r.Success) { [int]$r.Groups[1].Value } else { -1 }
            if ($icon -like 'ui_inGame3_ico_*') {
                if (-not $emb[$vis]) { $emb[$vis] = @{ folder = $folder; ranks = New-Object System.Collections.ArrayList; emblem = $icon } }
                if ($rank -ge 0) { [void]$emb[$vis].ranks.Add($rank) }
            } elseif ($id -match 'sim_default') {
                if (-not $pool[$icon]) { $pool[$icon] = @{ folder = $folder; visuals = @{}; ranks = New-Object System.Collections.ArrayList } }
                $pool[$icon].visuals[$vis] = 1
                if ($rank -ge 0) { [void]$pool[$icon].ranks.Add($rank) }
            }
        }
    }
}
# Keep portraits whose texture exists in every profile; one folder per icon (first seen).
foreach ($icon in @($pool.Keys)) {
    foreach ($t in $texSets) { if (-not $t.Contains($icon)) { $pool.Remove($icon); break } }
}

$stop = @{}
'stalker merc mercenary freedom dolg duty nebo csky monolith isg ecolog ecologist renegade greh soldier army killer new old default with and' -split ' ' | ForEach-Object { $stop[$_] = 1 }
function Get-Tokens([string]$vis) {
    $name = $vis.Split('/')[-1]
    $out = @{}
    foreach ($t in ($name -split '[_\-]')) {
        $t = $t -replace '^(stalker|merc|freedom|dolg|nebo|monolith|isg|ecolog|renegade|greh|soldier)(?=\d)', ''
        if (-not $t -or $t -match '^\d+[a-z]?$' -or $stop[$t]) { continue }
        $out[$t] = 1
    }
    return $out
}
function Get-HeadClass([string]$vis) {
    $name = $vis.Split('/')[-1]
    if ($name -match 'exo|nosorog') { return 'exo' }
    if ($name -match 'gasmask|mask|antigas|(^|_)gp\d*($|_)|respirator|seva|skat|sphere|altyn|bala') { return 'mask' }
    return 'open'
}
function Get-AvgRank($ranks) { if ($ranks.Count -eq 0) { return 2.0 }; return ($ranks | Measure-Object -Average).Average }

# Pool entries per folder with tokens and class.
$byFolder = @{}
foreach ($icon in $pool.Keys) {
    $e = $pool[$icon]
    $tok = @{}; $cls = @{}
    foreach ($v in $e.visuals.Keys) { foreach ($t in (Get-Tokens $v).Keys) { $tok[$t] = 1 }; $cls[(Get-HeadClass $v)] = 1 + [int]$cls[(Get-HeadClass $v)] }
    $mainCls = ($cls.GetEnumerator() | Sort-Object Value -Descending | Select-Object -First 1).Key
    $entry = [pscustomobject]@{ icon = $icon; tokens = $tok; cls = $mainCls; rank = (Get-AvgRank $e.ranks); uses = 0; size = $e.visuals.Count; folder = $e.folder }
    if (-not $byFolder[$e.folder]) { $byFolder[$e.folder] = New-Object System.Collections.ArrayList }
    [void]$byFolder[$e.folder].Add($entry)
}
# Factions with very few portraits also use a related faction's portraits (vanilla already gives
# their sim NPCs bandit / military faces), at a small score penalty.
$borrow = @{ stalker_renegade = @('stalker_bandit'); stalker_isg = @('stalker_soldier') }
function Get-Pool([string]$folder) {
    $out = New-Object System.Collections.ArrayList
    foreach ($f in @($folder) + @($borrow[$folder])) {
        if ($f -and $byFolder[$f]) { foreach ($c in $byFolder[$f]) { [void]$out.Add($c) } }
    }
    return ,$out
}

# IDF over all model names.
$df = @{}; $nDocs = 0
foreach ($v in @($emb.Keys) + @($pool.Values | ForEach-Object { $_.visuals.Keys })) {
    $nDocs++; foreach ($t in (Get-Tokens $v).Keys) { $df[$t] = 1 + [int]$df[$t] }
}

$rows = New-Object System.Collections.ArrayList
$map = [ordered]@{}
foreach ($vis in ($emb.Keys | Sort-Object)) {
    $e = $emb[$vis]
    $cands = Get-Pool $e.folder
    if (-not $cands) { [void]$rows.Add([pscustomobject]@{ visual = $vis; icon = ''; score = ''; shared = 'NO PORTRAITS FOR FOLDER' }); continue }
    $tok = Get-Tokens $vis; $cls = Get-HeadClass $vis; $rank = Get-AvgRank $e.ranks
    $best = $null; $bestScore = [double]::MinValue; $bestShared = ''
    foreach ($c in $cands) {
        $s = 0.0; $shared = @()
        foreach ($t in $tok.Keys) { if ($c.tokens[$t]) { $s += [math]::Log(1.0 + $nDocs / $df[$t]); $shared += $t } }
        if ($c.cls -eq $cls) { $s += 3.0 }
        $s -= 0.6 * [math]::Abs($c.rank - $rank)
        $s -= 0.25 * $c.uses
        if ($c.folder -ne $e.folder) { $s -= 1.0 }
        if ($s -gt $bestScore -or ($s -eq $bestScore -and [string]::CompareOrdinal($c.icon, $best.icon) -lt 0)) {
            $best = $c; $bestScore = $s; $bestShared = ($shared -join ' ')
        }
    }
    $best.uses++
    $map[$vis] = $best.icon
    [void]$rows.Add([pscustomobject]@{ visual = $vis; icon = $best.icon; score = [math]::Round($bestScore, 2); cls = $cls; icon_cls = $best.cls; shared = $bestShared })
}

# Fallback per emblem icon (for models added later): the most used portraits of the matching folder.
$fallback = [ordered]@{}
foreach ($grp in ($emb.Values | Group-Object { $_.emblem } | Sort-Object Name)) {
    $folder = ($grp.Group | Group-Object { $_.folder } | Sort-Object Count -Descending | Select-Object -First 1).Name
    $c = Get-Pool $folder
    if (-not $c) { continue }
    $fallback[$grp.Name] = (($c | Sort-Object @{ Expression = 'size'; Descending = $true }, icon | Select-Object -First 8).icon) -join ', '
}

$version = (Get-Content (Join-Path $modDir 'mod.json') -Raw | ConvertFrom-Json).version
$sb = New-Object System.Text.StringBuilder
[void]$sb.AppendLine("; NPC Portraits Fix $version by Expand - generated by tools\build-map.ps1, do not edit by hand")
[void]$sb.AppendLine("; profiles: $($Profiles -join ' | ')")
[void]$sb.AppendLine("; [models]: model (visual, lower case, / separators) = portrait texture id")
[void]$sb.AppendLine("; [fallback]: emblem icon = portraits picked for models missing from [models]")
[void]$sb.AppendLine('')
[void]$sb.AppendLine('[fallback]')
foreach ($k in $fallback.Keys) { [void]$sb.AppendLine("$k = $($fallback[$k])") }
[void]$sb.AppendLine('')
[void]$sb.AppendLine('[models]')
foreach ($k in $map.Keys) { [void]$sb.AppendLine("$k = $($map[$k])") }
$text = $sb.ToString() -replace "`r?`n", "`r`n"
[IO.File]::WriteAllText($outLtx, $text, (New-Object System.Text.ASCIIEncoding))

New-Item -ItemType Directory -Force (Split-Path $report) | Out-Null
$rows | Export-Csv $report -NoTypeInformation -Encoding UTF8

$used = ($map.Values | Sort-Object -Unique).Count
"profiles: $($Profiles -join ' | ')"
"emblem models: $($emb.Count)  mapped: $($map.Count)  portraits available: $($pool.Count)  portraits used: $used"
"same head class: $(@($rows | Where-Object { $_.cls -and $_.cls -eq $_.icon_cls }).Count)  with shared name parts: $(@($rows | Where-Object { $_.shared }).Count)"
"written: $outLtx"
"report:  $report"
