# Install, upgrade and repair

## Preview one checkout

Start in the trusted 1.6.1.5 distribution with PowerShell 7, Python 3.12+ and Git. Run this block once per checkout. Pick one case from 1-7 below, set its options and use the preview and apply blocks on this page. Case 8 is a separate coordination check.

~~~powershell
$dist = (Get-Location).Path
$release = Join-Path $dist 'release.json'
python -B verify_release.py
if ($LASTEXITCODE) { throw 'Check the distribution' }
$root = (Resolve-Path -LiteralPath (Read-Host 'Git root') -ErrorAction Stop).Path
git -C $root status --short --branch
if ($LASTEXITCODE) { throw 'Check the repository path' }
git -C $root remote
$base = @('--target', $root, '--manual')
~~~

### Preview and inspect

Use a clean, named branch with a first commit. Protect private state before changes. Confirm the fetch and push destinations locally. For automation replace `--manual` with `--codex` and the reviewed absolute executable path. Keep the same options throughout.

~~~powershell
$plan = python -B install.py preview @options | ConvertFrom-Json
if ($LASTEXITCODE -or !$plan.token) { throw 'Resolve the preview stop' }
$plan | ConvertTo-Json -Depth 12
~~~

### Apply only the reviewed proposal

Check the repository, exact ID, targets, changes and warnings. If history needs review, follow case 6 first. Keep the token private. Stop on any error.

~~~powershell
python -B install.py apply @options --confirm $plan.token
if ($LASTEXITCODE) { throw 'Inspect the journal before retrying' }
git -C $root status --short
Push-Location -LiteralPath $root -ErrorAction Stop
try {
    python -B Tools/BH/bh.py preflight --release $release
    if ($LASTEXITCODE) { throw 'Review preflight' }
} finally { Pop-Location }
~~~

> Run case 8 for coordinated work. Review the diff and ignore rules before committing. Never stage .bh/install, .bh/runtime, .bh/local.json or .bh/scratch.

## Set up a framework or game

### 1. Install in a new BHF repository

Start with a new checkout of a registered framework repository. For a new owner, first approve its framework row in the foundation registry, distribute matching snapshots and verify the Git remote. Use a reviewed master from BHF-Core when the target carries a mirror or has no local copy.

~~~powershell
$master = Read-Host 'Absolute path to the approved registry JSON'
$options = $base + @('--registry', $master,
    '--platform', 'native', '--platform', 'web')
~~~

Run the preview and apply blocks on page 98. For BH-Studio/BHF-GamePlay the expected project is BHF-GamePlay. The local registry path is Registry/BH-Framework-Registry.json. Check that both names and the registered role agree. Leave planned modules out of the adopted catalog.

### 2. Install in an existing game

Choose an existing Git project with game source and no harness. Review any AGENTS.md, tool directories or previous automation before proceeding. For a native-only game use this option set.

~~~powershell
$options = $base + @('--platform', 'native')
~~~

Preview before applying. Confirm the ID derived from the remote and review any collisions. If the game belongs to a shared registry, include the approved path before preview.

~~~powershell
$master = Read-Host 'Absolute path to the approved registry JSON'
$options += @('--registry', $master)
~~~

After applying, inspect the project settings, inventory and changes. Confirm existing source and game-specific settings are intact. Reopen Codex at the project root. For a checkout with an existing harness use case 5.

> The installer reads Git configuration locally. Check the actual GitHub repository and intended branch separately. A successful preview cannot authorize publication or establish that a model is available.

## Configure browser or external work

### 3. Install ER-LoM for native and browser use

Use this recipe only when authorized to install into the game. Select the ER-LoM checkout in the setup block. Verify its remote points to BH-Studio/ER-LoM and the foundation snapshot identifies it as a game.

~~~powershell
$master = Read-Host 'Absolute path to the approved registry JSON'
$options = $base + @('--registry', $master,
    '--platform', 'native', '--platform', 'web')
~~~

Preview, check for ER-LoM with both targets, then apply the reviewed change. If both already exist, prefer case 5 for routine upgrades. Use case 7 for an intentional target change. Run preflight with the release and master as in case 8. Keep K13 at version 1.0.0.

### 4. Install outside BH-Studio

For a repository on GitHub outside the studio registry, select the target in the setup block. Use the actual remote name, such as origin, and infer the project ID from the repository.

~~~powershell
$name = Read-Host 'Reviewed remote name'
$options = $base + @('--remote', $name, '--platform', 'native')
~~~

If the team's stable project ID differs from the repository name, extend these options before preview. Use the exact approved ID. The custom ID option cannot override a registered identity. Review the preview and apply as on page 98.

~~~powershell
$id = Read-Host 'Approved custom ID'
$options += @('--project', $id, '--custom-id')
~~~

For a local, unregistered Git root with no remote, supply the approved project ID explicitly with `--project`. Verify the remote before any real exchange. Reserve `--synthetic` for disposable fixtures. Use a new directory and the supplied lab instructions on page 12.

> A real GitHub project named Orbit may keep its name. An example copied into an unrelated repository needs review, even when its syntax is valid.

## Upgrade or correct an identity

### 5. Upgrade an existing installation

Finish active work. Securely back up the checkout and private .bh state. Keep the receipt and bindings. Use page 98 and the original mode. Omit ID and target overrides.

~~~powershell
$options = $base
~~~

Supply the approved registry if needed. Preview, apply, check the ID, targets, catalog and bindings. Preview again. Expect no pending overlay changes.

Missing local receipt? For an intact, tracked 1.6.1.3, 1.6.1.4 or current overlay add `--repair` to preview and apply. Preserve edited or unrecognized overlays for a reviewed migration.

### 6. Diagnose and repair a copied Orbit ID

Check the saved project and Git remote. An incorrect ID must stop ordinary preview. Verify the registered owner. Never use a custom ID to bypass this check.

~~~powershell
Get-Content -LiteralPath (Join-Path $root '.bh/project.json')
$master = Read-Host 'Absolute path to the approved registry JSON'
$options = $base + @('--registry', $master)
python -B install.py preview @options
~~~

Supply the exact registered ID from the approved row. For a combined repair append both platform pairs before preview. The same procedure reconciles a stale local receipt after pulling a reviewed correction.

~~~powershell
$id = Read-Host 'Exact registered ID for the confirmed GitHub repository'
$options += @('--repair', '--project', $id)
# $options += @('--platform', 'native', '--platform', 'web')
~~~

Inspect prior and proposed IDs and targets in the repair preview. If history_count is positive, review archives, dependencies, milestones and closed requests. Keep the original records unchanged. If the review permits proceeding, add the exact digest and repeat preview before applying.

~~~powershell
$options += @('--ack-history', $plan.history_digest)
~~~

> Use the digest option only when required. Active plans, locks and unresolved requests need resolution first. Never delete state or rewrite evidence to bypass a stop.

## Change targets and recover safely

### 7. Add the browser to a native installation

Start with the setup block on page 98. Check the actual targets. Supply the entire desired list, including every existing target to retain. Include the approved registry when relevant.

~~~powershell
$options = $base + @('--repair',
    '--platform', 'native', '--platform', 'web')
~~~

Preview and apply, then confirm the original identity and the two project targets. To return to native only, review dependencies, active work and historical usage first. Request that final set with the following alternative options. Follow case 6 for any history review.

~~~powershell
$options = $base + @('--repair', '--platform', 'native')
~~~

### Decide what each target means

The repository declares where its work may run. Each module has its own compatibility and dependency limits. Keep native-only authoritative servers, optional Nakama integrations and engine adapters separate from browser requirements. Portable C++ and Three.js adapters can use `web`. Only `native` and `web` are accepted. Existing verified targets and registered module requirements can prevent removal.

A declared target supplies no compiler, runner or test result. Verify each claimed build, module and dependency on its actual target. Use separate evidence for browser execution and native tests. Keep unsupported or unmeasured platforms explicit.

### Reverse the last local change

Stop active work first. Inspect the last journal and its file list. Check for later edits. Use the matching token for the transaction you intend to reverse, including after an interruption.

~~~powershell
$journal = Join-Path $root '.bh/install/last.json'
Get-Content -LiteralPath $journal -ErrorAction Stop
$token = Read-Host 'Reviewed transaction token'
python -B install.py rollback --target $root --confirm $token
if ($LASTEXITCODE) { throw 'Check conflicts and backup integrity' }
git -C $root status --short
~~~

> Check ignore rules again after rollback. Backups are private. For an already shared change, review a separate Git revert and reconcile each checkout. A local journal cannot undo remote commits.

## Check both sides of a request

### 8. Validate cross-repository coordination

Use a single approved registry and trusted release. Check one provider and one game independently in their own checkouts. The example expects BHF-World to own AsteroidFields. It creates no request, dependency pin or milestone.

~~~powershell
$release = (Resolve-Path -LiteralPath .\release.json).Path
$master = Read-Host 'Absolute path to the foundation registry JSON'
$owner = Read-Host 'Absolute path to BHF-World'
$game = Read-Host 'Absolute path to the game'
$mirror = Join-Path $owner 'Registry/BH-Framework-Registry.json'
function Invoke-BHCheck {
    python -B Tools/BH/bh.py @args
    if ($LASTEXITCODE) { throw 'Review the diagnostic before continuing' }
}
foreach ($repo in @($owner, $game)) {
    Push-Location -LiteralPath $repo -ErrorAction Stop
    try {
        Invoke-BHCheck preflight --registry $master --release $release
        Invoke-BHCheck inventory
        Invoke-BHCheck registry check $master
        Invoke-BHCheck registry compare $master $mirror
        Invoke-BHCheck registry owner $master BHF-World
        Invoke-BHCheck registry search $master 'asteroid field generation'
        Invoke-BHCheck registry impact $master AsteroidFields
    } finally { Pop-Location }
}
~~~

### Interpret the result

Check each release, identity and registry. The requester must share at least one requested target. The provider must declare all requested targets before receipt. Compare the local catalog, API and physical source at the registered revision. Inspect game pins and all transitive targets independently. Reconcile mismatches before a handoff. Planned rows reserve work and cannot satisfy a dependency.

For a complete synthetic request and delivery test, return to the distribution and run the command below. Expect matching provider and consumer revisions despite the later faulty test revision. Use pages 91-97 for the real handoff procedure.

~~~powershell
python -B examples/coordination/run.py
~~~

> A synthetic round trip tests the workflow. It cannot verify a real consumer build, accept a module or establish permission to modify either repository.

## Resolve an installation stop

### Git origin or project is ambiguous

Compare the selected root, named branch and remote with the approved owner/name. A folder label is weak evidence. Inspect credential-free URLs locally. GitHub HTTPS, git@github.com and ssh://git@github.com forms are supported. Select a named remote with `--remote` when necessary. Resolve contradictory URLs before retrying.

Registered IDs are case-sensitive. Use a letter first, then letters, numbers, underscores or hyphens, up to 64 ASCII characters total. Confirm deliberate custom IDs outside the registry. Never leave the Unconfigured seed in an installation.

### A registry or module disagrees

Reconcile the approved master and local mirror with their owners. Preserve the snapshot already used by a request. Compare the actual repository, catalog and dependency pins. A planned row cannot substitute for an implementation or a validated claim. Avoid changing a pin merely to clear the diagnostic.

### The preview changed or apply stopped

Recheck the checkout and options. A stale token requires a fresh preview and review. An interrupted transaction requires the journal and rollback procedure on page 102. Preserve nonmatching files and backups. Resolve locks with the coordinator that owns them. Never overwrite local edits or manufacture a receipt.

### Run a noninteractive installation

Use the same preview and apply commands with concrete argument values and paths provided by your job. Store the reviewed token privately between steps. Stop on nonzero exit, warnings requiring review, unexpected identity or targets, and missing approval. Pass identical options to both commands. PowerShell can also forward the same arguments through Install-BH.ps1.

~~~powershell
pwsh -NoProfile -File .\Install-BH.ps1 preview @options
~~~

> For Linux use Python 3.12+ and the same installer arguments, quoting paths for the shell. Use PowerShell 7 for the worked command blocks. The Windows workstation provisioning script is specific to Windows.
