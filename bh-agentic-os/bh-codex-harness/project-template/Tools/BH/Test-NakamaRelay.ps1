#requires -Version 7.2
# Exercise a pre-existing disposable Nakama instance. No server startup or remote host option.
[CmdletBinding()]
param(
    [switch]$ConfirmDisposable,
    [ValidateRange(1,65535)][int]$Port = 7350,
    [ValidateRange(2,60)][int]$Seconds = 10
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$stage = 'preconditions'
$http = $null
$peers = [Collections.Generic.List[object]]::new()
$utf = [Text.UTF8Encoding]::new($false, $true)
$base = "127.0.0.1:$Port"
$passed = $false

function Invoke-LabPost([string]$Path, [string]$Auth, [hashtable]$Body) {
    $msg = [Net.Http.HttpRequestMessage]::new([Net.Http.HttpMethod]::Post, "http://$base$Path")
    $reply = $null
    try {
        $msg.Headers.Authorization = [Net.Http.Headers.AuthenticationHeaderValue]::Parse($Auth)
        $msg.Content = [Net.Http.StringContent]::new(($Body | ConvertTo-Json -Compress -Depth 8), $utf, 'application/json')
        $reply = $http.SendAsync($msg).GetAwaiter().GetResult()
        if (-not $reply.IsSuccessStatusCode) { throw 'HTTP failure' }
        $raw = $reply.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        if ($raw) { return ($raw | ConvertFrom-Json -AsHashtable -Depth 16) }
    } finally {
        if ($null -ne $reply) { $reply.Dispose() }
        $msg.Dispose()
    }
}

function Send-LabEnvelope($Peer, [hashtable]$Body) {
    $limit = [Threading.CancellationTokenSource]::new([TimeSpan]::FromSeconds($Seconds))
    try {
        $bytes = $utf.GetBytes(($Body | ConvertTo-Json -Compress -Depth 8))
        $segment = [ArraySegment[byte]]::new($bytes)
        [void]$Peer.ws.SendAsync($segment, [Net.WebSockets.WebSocketMessageType]::Text, $true, $limit.Token).GetAwaiter().GetResult()
    } finally { $limit.Dispose() }
}

function Receive-LabEnvelope($Peer, [string]$Cid, [string]$Field) {
    $limit = [Threading.CancellationTokenSource]::new([TimeSpan]::FromSeconds($Seconds))
    try {
        for ($i = 0; $i -lt 32; $i++) {
            $buf = [byte[]]::new(65536)
            $n = 0
            do {
                if ($n -ge $buf.Length) { throw 'Oversized message' }
                $seg = [ArraySegment[byte]]::new($buf, $n, $buf.Length - $n)
                $part = $Peer.ws.ReceiveAsync($seg, $limit.Token).GetAwaiter().GetResult()
                if ($part.MessageType -ne [Net.WebSockets.WebSocketMessageType]::Text) { throw 'Expected JSON frame' }
                $n += $part.Count
            } until ($part.EndOfMessage)
            $frame = $utf.GetString($buf, 0, $n) | ConvertFrom-Json -AsHashtable -Depth 20
            if ($frame.Contains('error')) { throw 'Realtime error' }
            if ($Cid -and $frame.cid -cne $Cid) { continue }
            if ($Field -and -not $frame.Contains($Field)) { continue }
            return $frame
        }
        throw 'No matching event'
    } finally { $limit.Dispose() }
}

function Test-LabMessage($From, $To, [string]$MatchId) {
    $challenge = [Convert]::ToBase64String([guid]::NewGuid().ToByteArray())
    Send-LabEnvelope $From @{match_data_send=@{match_id=$MatchId; op_code='901'; data=$challenge; reliable=$true}}
    $message = (Receive-LabEnvelope $To '' 'match_data').match_data
    if ($message.match_id -cne $MatchId -or [string]$message.op_code -cne '901' -or
        $message.data -cne $challenge -or $message.presence.user_id -cne $From.identity.user_id -or
        $message.presence.session_id -cne $From.identity.session_id) { throw 'Wrong relay result' }
}

try {
    if (-not $ConfirmDisposable -or -not $env:BH_NAKAMA_TEST_KEY -or -not $env:BH_RESULT) {
        throw 'Disposable instance, test-only server key and fresh output required'
    }
    $path = [IO.Path]::GetFullPath($env:BH_RESULT)
    if ([IO.File]::Exists($path) -or -not [IO.Directory]::Exists([IO.Path]::GetDirectoryName($path))) {
        throw 'Result path must be fresh'
    }
    $handler = [Net.Http.HttpClientHandler]::new()
    $handler.UseProxy = $false
    $handler.AllowAutoRedirect = $false
    $http = [Net.Http.HttpClient]::new($handler)
    $http.Timeout = [TimeSpan]::FromSeconds($Seconds)
    $http.MaxResponseContentBufferSize = 65536
    $basic = 'Basic ' + [Convert]::ToBase64String($utf.GetBytes($env:BH_NAKAMA_TEST_KEY + ':'))
    foreach ($index in 1,2) {
        $stage = "custom-auth-$index"
        $id = 'bhlab' + [guid]::NewGuid().ToString('N')
        $auth = Invoke-LabPost '/v2/account/authenticate/custom?create=true' $basic @{id=$id}
        if (-not $auth.token -or -not $auth.refresh_token) { throw 'Missing session' }
        $peer = @{auth=$auth; ws=[Net.WebSockets.ClientWebSocket]::new()}
        $peers.Add($peer)
        $stage = "refresh-$index"
        $session = Invoke-LabPost '/v2/account/session/refresh' $basic @{token=$auth.refresh_token}
        if (-not $session.token -or -not $session.refresh_token) { throw 'Missing refreshed session' }
        $peer.auth = $session
        $stage = "connect-$index"
        $peer.ws.Options.Proxy = $null
        $peer.ws.Options.SetRequestHeader('Authorization', 'Bearer ' + $session.token)
        $limit = [Threading.CancellationTokenSource]::new([TimeSpan]::FromSeconds($Seconds))
        try {
            [void]$peer.ws.ConnectAsync([Uri]"ws://$base/ws?format=json&status=false", $limit.Token).GetAwaiter().GetResult()
        } finally { $limit.Dispose() }
    }
    $a, $b = $peers
    $stage = 'create'
    Send-LabEnvelope $a @{cid='1';match_create=@{}}
    $first = (Receive-LabEnvelope $a '1' 'match').match
    $mid = $first.match_id
    $a.identity = $first.self
    if (-not $mid -or $first.authoritative -or -not $a.identity.user_id -or -not $a.identity.session_id) {
        throw 'Invalid relayed match'
    }
    $stage = 'join'
    Send-LabEnvelope $b @{cid='2';match_join=@{match_id=$mid}}
    $second = (Receive-LabEnvelope $b '2' 'match').match
    $b.identity = $second.self
    if ($second.match_id -cne $mid -or $second.authoritative -or -not $b.identity.user_id -or
        -not $b.identity.session_id -or $a.identity.user_id -ceq $b.identity.user_id -or
        $a.identity.session_id -ceq $b.identity.session_id) { throw 'Two distinct peers required' }
    if (-not ($second.presences | Where-Object {
        $_.session_id -ceq $a.identity.session_id -and $_.user_id -ceq $a.identity.user_id
    })) { throw 'Missing initial presence' }
    $stage = 'exchange'
    Test-LabMessage $a $b $mid
    Test-LabMessage $b $a $mid
    $stage = 'leave'
    foreach ($peer in $b,$a) {
        Send-LabEnvelope $peer @{cid='3';match_leave=@{match_id=$mid}}
        [void](Receive-LabEnvelope $peer '3' '')
    }
    $passed = $true
} catch {
    [Console]::Error.WriteLine("Nakama relay probe stopped at $stage. Check local configuration and the disposable service.")
} finally {
    foreach ($peer in $peers) {
        $peer.ws.Dispose()
        try {
            $auth = $peer.auth
            [void](Invoke-LabPost '/v2/session/logout' ('Bearer ' + $auth.token) @{token=$auth.token;refresh_token=$auth.refresh_token})
        } catch {
            $passed = $false
            [Console]::Error.WriteLine('Test session logout failed.')
        }
    }
    if ($null -ne $http) { $http.Dispose() }
}
if (-not $passed) { exit 2 }
$evidence = @{observations=@('relay.auth-refreshed','relay.two-way','relay.leave-logout')}
$outFile = [IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
try {
    $raw = $utf.GetBytes(($evidence | ConvertTo-Json -Compress))
    $outFile.Write($raw,0,$raw.Length)
} finally { $outFile.Dispose() }
