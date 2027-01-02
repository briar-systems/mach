# installs the mach release binary.
#
# MACH_VERSION      version to install; defaults to the latest release. an exact version
#                   (1.2.3 or v1.2.3) installs that release. a range in mach.toml's
#                   grammar (^7, ~7.11, >=7.2, <8, clauses joined by `,`) installs the
#                   newest published release satisfying it, with the same rules as a
#                   dependency range: a pre-release only when a clause names one of the
#                   same version
# GITHUB_TOKEN      optional; sent when listing releases for a range, which lifts the
#                   GitHub API's unauthenticated rate limit (shared by CI runners)
# MACH_TARGET       target archive override (e.g. x86_64-windows)
# MACH_INSTALL_DIR  install directory; set to skip the prompt; defaults to $env:LOCALAPPDATA\mach\bin
# MACH_MODIFY_PATH  1 adds the install directory to the user's PATH without asking, 0
#                   leaves PATH alone without asking
# MACH_BASE_URL     release base url override (for testing)
#
# the archive is verified against the release's SHA256SUMS before it is
# extracted; a mismatch or a missing entry installs nothing

$ErrorActionPreference = 'Stop'

# windows powershell 5.1 can start with a SecurityProtocol set that excludes
# TLS 1.2, and github refuses anything older; or it in rather than overwrite
if ($PSVersionTable.PSVersion.Major -lt 6) {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
}

# the output of a request, tried again up to five times after an answer that may pass, as a 503.
# a missing file fails at once
function Invoke-Retried([scriptblock]$request) {
    for ($try = 0; ; $try++) {
        try {
            return & $request
        } catch {
            # a method's exception wraps the one that holds the response
            $answer = $_.Exception.GetBaseException().Response
            if ($try -ge 5 -or -not $answer -or [int]$answer.StatusCode -notin 408, 429, 500, 502, 503, 504) { throw }
        }
        Start-Sleep -Seconds ([math]::Pow(2, $try))
    }
}

$base = if ($env:MACH_BASE_URL) { $env:MACH_BASE_URL } else { 'https://github.com/briar-systems/mach/releases' }
$target = if ($env:MACH_TARGET) {
    $env:MACH_TARGET
} elseif ([System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture -eq [System.Runtime.InteropServices.Architecture]::Arm64) {
    'aarch64-windows'
} else {
    'x86_64-windows'
}

if (-not [System.Environment]::Is64BitOperatingSystem) {
    throw 'install.ps1: unsupported host; mach requires 64-bit windows'
}

# semver precedence and mach's range grammar, as src/manifest/version.mach defines them
function Compare-Pre([string]$a, [string]$b) {
    if (-not $a -and -not $b) { return 0 }
    if (-not $a) { return 1 }
    if (-not $b) { return -1 }
    $x = $a.Split('.'); $y = $b.Split('.')
    for ($i = 0; $i -lt $x.Length -and $i -lt $y.Length; $i++) {
        $nx = $x[$i] -match '^[0-9]+$'; $ny = $y[$i] -match '^[0-9]+$'
        if ($nx -and $ny) {
            $c = ([decimal]$x[$i]).CompareTo([decimal]$y[$i])
            if ($c -ne 0) { return [math]::Sign($c) }
        } elseif ($nx) { return -1 }
        elseif ($ny) { return 1 }
        else {
            $c = [string]::CompareOrdinal($x[$i], $y[$i])
            if ($c -ne 0) { return [math]::Sign($c) }
        }
    }
    return [math]::Sign($x.Length - $y.Length)
}

function Compare-Version($a, $b) {
    foreach ($k in 'Major', 'Minor', 'Patch') {
        $c = $a.$k.CompareTo($b.$k)
        if ($c -ne 0) { return [math]::Sign($c) }
    }
    return Compare-Pre $a.Pre $b.Pre
}

function New-Version([decimal]$major, [decimal]$minor, [decimal]$patch, [string]$pre) {
    [pscustomobject]@{ Major = $major; Minor = $minor; Patch = $patch; Pre = $pre }
}

function Read-Range([string]$text) {
    $fail = { param($m) throw "install.ps1: range `"$text`": $m" }
    if ($text -match '^ | $') { & $fail 'a range has leading or trailing spaces' }
    if ($text.Contains('|')) { & $fail '`||` is not allowed in a range, which is the intersection of its clauses separated by `,`' }
    if ($text -match ',\s*$') { & $fail 'a range ends with `,`' }
    $clauses = $text.Split(',')
    if ($clauses.Length -gt 16) { & $fail 'a range has more than 16 clauses' }
    $r = [pscustomobject]@{ Lower = $null; LowerInc = $false; Upper = $null; UpperInc = $false; Named = @{} }
    $setLower = { param($v, $inc)
        if ($r.Lower) { $c = Compare-Version $v $r.Lower; if ($c -lt 0 -or ($c -eq 0 -and ($inc -or -not $r.LowerInc))) { return } }
        $r.Lower = $v; $r.LowerInc = $inc }
    $setUpper = { param($v, $inc)
        if ($r.Upper) { $c = Compare-Version $v $r.Upper; if ($c -gt 0 -or ($c -eq 0 -and ($inc -or -not $r.UpperInc))) { return } }
        $r.Upper = $v; $r.UpperInc = $inc }
    for ($k = 1; $k -le $clauses.Length; $k++) {
        $c = $clauses[$k - 1].Trim(' ')
        if ($c -notmatch '^(\^|~|>=|<=|>|<|=) *(.*)$') { & $fail "clause $k starts with one of ^ ~ >= > <= < =" }
        $op = $Matches[1]; $body = $Matches[2]
        if ($body.Contains('+')) { & $fail 'build metadata is not allowed in a range' }
        $pre = ''
        $dash = $body.IndexOf('-')
        if ($dash -ge 0) { $pre = $body.Substring($dash + 1); $body = $body.Substring(0, $dash) }
        $p = $body.Split('.')
        if ($p.Length -gt 3) { & $fail "clause $k has a malformed version" }
        foreach ($n in $p) { if ($n -notmatch '^(0|[1-9][0-9]*)$') { & $fail "clause $k has a malformed version component" } }
        $parts = $p.Length
        $n = @([decimal]0, [decimal]0, [decimal]0)
        for ($i = 0; $i -lt $parts; $i++) { $n[$i] = [decimal]$p[$i] }
        if ($pre) {
            if ($parts -ne 3) { & $fail 'a pre-release needs all three version components' }
            if ($pre -notmatch '^[0-9A-Za-z-]+(\.[0-9A-Za-z-]+)*$') { & $fail "clause $k has a malformed pre-release" }
            $r.Named["$($n[0]).$($n[1]).$($n[2])"] = $true
        }
        if ($op -eq '=' -and $parts -ne 3) { & $fail '`=` needs major.minor.patch' }
        $v = New-Version $n[0] $n[1] $n[2] $pre
        switch ($op) {
            '^' {
                & $setLower $v $true
                if ($n[0] -gt 0 -or $parts -eq 1) { & $setUpper (New-Version ($n[0] + 1) 0 0 '') $false }
                elseif ($n[1] -gt 0 -or $parts -eq 2) { & $setUpper (New-Version 0 ($n[1] + 1) 0 '') $false }
                else { & $setUpper (New-Version 0 0 ($n[2] + 1) '') $false }
            }
            '~' {
                & $setLower $v $true
                if ($parts -eq 1) { & $setUpper (New-Version ($n[0] + 1) 0 0 '') $false }
                else { & $setUpper (New-Version $n[0] ($n[1] + 1) 0 '') $false }
            }
            '>=' { & $setLower $v $true }
            '>' { & $setLower $v $false }
            '<=' { & $setUpper $v $true }
            '<' { & $setUpper $v $false }
            '=' { & $setLower $v $true; & $setUpper $v $true }
        }
    }
    return $r
}

# the newest published release tag satisfying the range, or $null
function Resolve-Range([string]$text) {
    $r = Read-Range $text
    $headers = @{ 'User-Agent' = 'mach-install' }
    if ($env:GITHUB_TOKEN) { $headers['Authorization'] = "Bearer $($env:GITHUB_TOKEN)" }
    $best = $null; $bestTag = $null
    for ($page = 1; ; $page++) {
        try {
            # piping enumerates the array, which windows powershell 5.1 returns as one object
            $releases = @(Invoke-Retried { Invoke-RestMethod -Headers $headers -Uri "https://api.github.com/repos/briar-systems/mach/releases?per_page=100&page=$page" } | ForEach-Object { $_ })
        } catch {
            $hint = if ($env:GITHUB_TOKEN) { 'check that GITHUB_TOKEN is valid' } else { 'set GITHUB_TOKEN if rate limited' }
            throw "install.ps1: could not list mach releases from the GitHub API to resolve $text; $hint"
        }
        foreach ($rel in $releases) {
            if ($rel.tag_name -notmatch '^v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z.-]+))?(?:\+.*)?$') { continue }
            $v = New-Version ([decimal]$Matches[1]) ([decimal]$Matches[2]) ([decimal]$Matches[3]) ([string]$Matches[4])
            if ($v.Pre -and -not $r.Named.ContainsKey("$($v.Major).$($v.Minor).$($v.Patch)")) { continue }
            if ($r.Lower) { $c = Compare-Version $v $r.Lower; if ($c -lt 0 -or ($c -eq 0 -and -not $r.LowerInc)) { continue } }
            if ($r.Upper) { $c = Compare-Version $v $r.Upper; if ($c -gt 0 -or ($c -eq 0 -and -not $r.UpperInc)) { continue } }
            if (-not $best -or (Compare-Version $v $best) -gt 0) { $best = $v; $bestTag = $rel.tag_name }
        }
        if ($releases.Length -lt 100) { break }
    }
    return $bestTag
}

# whether a PATH value names a directory, however it spells it
function Test-PathEntry([string]$value, [string]$dir) {
    foreach ($entry in $value.Split(';')) {
        $plain = [Environment]::ExpandEnvironmentVariables($entry.Trim().Trim('"')).TrimEnd('\')
        if ($plain -and $plain -eq $dir.TrimEnd('\')) { return $true }
    }
    return $false
}

# make a directory reachable by name: offer to put it first in the user's PATH, which needs no
# administrator rights, and in this window's
function Add-UserPath([string]$dir, [bool]$ask) {
    if (Test-PathEntry $env:Path $dir) { return }
    $key = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
    try {
        # read unexpanded and written back as the kind it was, so %USERPROFILE% and the like stay as they are
        $old = [string]$key.GetValue('Path', '', [Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
        if (Test-PathEntry $old $dir) {
            # an earlier install added it, after this window was opened
            $env:Path = "$dir;$env:Path"
            return
        }
        Write-Host "`n$dir is not on your PATH."
        $answer = 'n'
        if ($env:MACH_MODIFY_PATH -eq '1') {
            $answer = 'y'
        } elseif ($ask -and $env:MACH_MODIFY_PATH -ne '0') {
            Write-Host 'this puts it first in the PATH of your user account, for this window and new ones.'
            $answer = Read-Host 'Add it to your PATH? [Y/n]'
        }
        if ($answer -notmatch '^\s*(y|yes)?\s*$') {
            Write-Host 'to run mach by name, add it under "Edit environment variables for your account".'
            return
        }
        $kind = [Microsoft.Win32.RegistryValueKind]::ExpandString
        if ($key.GetValueNames() -contains 'Path') { $kind = $key.GetValueKind('Path') }
        $new = if ($old) { "$dir;$old" } else { $dir }
        $key.SetValue('Path', $new, $kind)
    } finally {
        $key.Close()
    }
    $env:Path = "$dir;$env:Path"
    # clearing a variable that is not there changes nothing and tells running programs to read the environment again.
    # powershell hands a plain $null over as an empty string, which newer versions store
    [Environment]::SetEnvironmentVariable('MACH_PATH_CHANGED', [NullString]::Value, 'User')
    Write-Host 'added to your PATH. programs that are already open may need a restart to see it.'
}

# resolve the version to install: a range or exact version via MACH_VERSION, else the latest tag
if ($env:MACH_VERSION -and $env:MACH_VERSION -match '^[\^~<>=]') {
    $tag = Resolve-Range $env:MACH_VERSION
    if (-not $tag) { throw "install.ps1: no published mach release satisfies $($env:MACH_VERSION)" }
} elseif ($env:MACH_VERSION) {
    $tag = if ($env:MACH_VERSION.StartsWith('v')) { $env:MACH_VERSION } else { "v$($env:MACH_VERSION)" }
} else {
    # HttpWebRequest lives in System.dll, loaded in every powershell; the
    # HttpClient it replaces needed System.Net.Http, absent by default on
    # windows powershell 5.1 (#3086). a redirect status is not an error to
    # GetResponse, so the Location header comes back without an exception.
    $resp = Invoke-Retried {
        $req = [System.Net.WebRequest]::CreateHttp("$base/latest")
        $req.Method = 'HEAD'
        $req.AllowAutoRedirect = $false
        $req.GetResponse()
    }
    try {
        $loc = $resp.Headers['Location']
        if (-not $loc) { throw 'install.ps1: could not resolve the latest release tag' }
        $tag = ($loc -split '/tag/')[-1]
    } finally {
        $resp.Close()
    }
}
$version = $tag.TrimStart('v')

$art = @'
 \\\.                                _
  `\\\.         _ __ ___    __ _  ___| |__
     `\\\.  _   | '_ ` _ \  / _` |/ __| '_ \
     .///' (_)  | | | | | || (_| | (__| | | |
  .///'         |_| |_| |_| \__,_|\___|_| |_|
 ///'
'@
# the banner is the only colored output: mach magenta (0xff00ff) on a real console
$e = [char]27
# 5.1's console leaves VT processing off, so the escapes would print literally
$vt    = -not [Console]::IsOutputRedirected -and $Host.UI.SupportsVirtualTerminal
$mag   = if ($vt) { "${e}[38;2;255;0;255m" } else { '' }
$reset = if ($vt) { "${e}[0m" } else { '' }
Write-Host ''
Write-Host "$mag$art$reset"
Write-Host "  mach $version ($target)`n"

# install directory: explicit env override wins; otherwise prompt at a console,
# falling back to the default when input is redirected (e.g. CI)
$default = Join-Path $env:LOCALAPPDATA 'mach\bin'
$ask = $false
if ($env:MACH_INSTALL_DIR) {
    $dir = $env:MACH_INSTALL_DIR
} elseif (-not [Console]::IsInputRedirected) {
    $ask = $true
    $reply = Read-Host "install directory [$default]"
    $dir = if ([string]::IsNullOrWhiteSpace($reply)) { $default } else { $reply }
} else {
    $dir = $default
}

$archive = "mach-$version-$target.zip"
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) "mach-install-$([System.IO.Path]::GetRandomFileName())"
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    Write-Host "`ndownloading $archive..."
    # the progress bar makes 5.1's download an order of magnitude slower; the
    # scriptblock keeps the preference change out of the caller's session
    & {
        $ProgressPreference = 'SilentlyContinue'
        Invoke-Retried { Invoke-WebRequest -UseBasicParsing -Uri "$base/download/$tag/$archive" -OutFile (Join-Path $tmp $archive) }
        Invoke-Retried { Invoke-WebRequest -UseBasicParsing -Uri "$base/download/$tag/SHA256SUMS" -OutFile (Join-Path $tmp 'SHA256SUMS') }
    }

    Write-Host "verifying $archive..."
    $want = $null
    foreach ($line in Get-Content (Join-Path $tmp 'SHA256SUMS')) {
        $fields = $line.Trim() -split '\s+', 2
        if ($fields.Count -eq 2 -and $fields[1].TrimStart('*') -eq $archive) { $want = $fields[0].ToLowerInvariant(); break }
    }
    if (-not $want) { throw "install.ps1: SHA256SUMS for $tag has no entry for $archive" }
    $got = (Get-FileHash -Algorithm SHA256 -Path (Join-Path $tmp $archive)).Hash.ToLowerInvariant()
    if ($got -ne $want) { throw "install.ps1: checksum mismatch for ${archive}: SHA256SUMS lists $want, the download is $got" }

    Write-Host "extracting $archive..."
    Expand-Archive -Path (Join-Path $tmp $archive) -DestinationPath $tmp -Force
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    Copy-Item (Join-Path $tmp 'mach.exe') (Join-Path $dir 'mach.exe') -Force
    Write-Host "`ninstalled mach $version to $(Join-Path $dir 'mach.exe')"
    Add-UserPath (Get-Item -LiteralPath $dir).FullName $ask
} finally {
    Remove-Item -Recurse -Force $tmp
}
