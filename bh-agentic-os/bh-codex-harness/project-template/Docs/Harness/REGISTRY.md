# Framework module registry

Before adding shared code, look for the capability in the current checkout and the studio's approved registry snapshot. Keep the snapshot in private, versioned storage that both coordinators can read. Give both coordinators the same revision. The studio owns that file. The local `.bh/modules.json` still controls the ownership of files in each worktree.

## Connect an installation

Use one repository row per checkout. Supply the approved snapshot to the studio installer with `--registry` when it is outside the checkout. For a new framework, approve and reconcile its row before setup. Check the full owner/name, then use the row's exact ID, including capitalization. A copied sample project ID can route a request to the wrong owner. Follow the [preflight procedure](OPERATIONS.md#check-the-installed-repository) after install, upgrade or repair.

A repository declares eligible execution targets. Each released module declares only the targets it supports. Verify a consumer's required target across the entire dependency chain and test its pinned build. A planned capability has no released API, revision, compatibility promise or usable pin.

## Look up a capability

From an installed checkout, point the commands at the snapshot. These examples use synthetic project IDs and a local path in PowerShell.

~~~powershell
$registry = 'D:\Studio\Coordination\registry.json'
python -B Tools/BH/bh.py registry check $registry
python -B Tools/BH/bh.py registry search $registry 'orbit sampling'
python -B Tools/BH/bh.py registry impact $registry Orbit
~~~

- **Check** validates the snapshot. Verify the named repositories, commits, API files and actual game dependencies separately. The registry reader never clones repositories, executes fields or updates a dependency.
- **Search** ranks module IDs and capability labels in the shared registry and the local catalog. Each result gives its source and the best match for that module. An exact result ignores case. An approximate result can be a substring or a similar spelling. Inspect the public contract, callers and ownership before choosing reuse, configuration, extension or creation. A missing match can mean a missing entry or different terminology.
- **Impact** lists direct and indirect dependents and the games pinned to any of those modules or the module itself. A consumer row marked `direct: false` uses a dependent module. Its `status` compares **that module's** pin with its current version and commit. A difference in either field produces `drift`. Check historical dependencies separately when an older version has a different graph. An empty result covers only the consumers recorded here.

For example, if Pilot uses Orbit 1.0.0 and the studio approves Orbit 1.1.0, update the Orbit entry while retaining Pilot's actual pin. Impact should show drift. After the game accepts and commits the tested update, record Pilot's new pin in a subsequent snapshot. Keep the old snapshot to reproduce the previous build. Follow [Framework Module Requests and handoffs](COORDINATION.md) for owner changes and integration evidence.

## Create a snapshot

Start with the repositories that participate. Use empty arrays for `modules` and `pins` until there are approved revisions and actual consumers. The sample below uses a fictional commit. Replace it with the complete Git commit ID from the relevant framework repository.

~~~json
{
  "version": "1.0.0",
  "repositories": [
    {"id": "Pilot", "role": "game", "repository": "Example/Pilot"},
    {"id": "BHF-Orbit", "role": "framework", "repository": "Example/BHF-Orbit"}
  ],
  "modules": [
    {
      "id": "Orbit",
      "owner": "BHF-Orbit",
      "path": "Orbit",
      "layer": "module",
      "capabilities": ["orbit sampling"],
      "version": "1.0.0",
      "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "api": "Orbit/README.md",
      "depends": [],
      "targets": ["native"]
    }
  ],
  "pins": [
    {
      "consumer": "Pilot",
      "module": "Orbit",
      "version": "1.0.0",
      "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  ]
}
~~~

## Contract 1.0.0

Use a regular UTF-8 JSON file up to 1 MiB. Supply exactly the fields shown. Duplicate keys and extra fields fail validation. Project and module IDs each start with an ASCII letter and allow up to 64 ASCII letters, digits, underscores or hyphens. Use the exact registered spelling for references. Case-only duplicates are invalid.

| Collection | What to record |
| --- | --- |
| `repositories` | Register 1 to 256 projects. Match each `id` to its configured `.bh/project.json` project. Record the role and a unique `owner/name` repository identifier. Omit credentials, URLs, local paths and the `.git` suffix. |
| `modules` | Register up to 512 current modules. The owner must be a framework repository. Supply one portable repository-relative root and an API file path inside it, both relative to the repository. Module roots in a repository cannot overlap each other or harness control paths. |
| `pins` | Record up to 4,096 direct game dependencies, once per game and module. Each pin identifies the actual consumed framework version and commit. Keep the game build's own lock or manifest under game control. |

For each framework module, use layer `framework` for a foundation and `module` for an optional reusable capability. List up to 64 module IDs in `depends`. Foundations can depend only on other foundations. Modules can depend on either shared layer. Dependencies must resolve without cycles. Register 1 to 64 unique capability labels and up to 64 declared targets per module. Keep labels and target names printable and trimmed, at most 128 characters each. Each capability has one owner across the snapshot. Declared targets still require verification on actual builds.

Use three decimal version components, each up to nine digits without leading zeros, and a full 40-character lowercase hexadecimal Git commit. Branch names, tags, abbreviated commits and all-zero IDs fail validation. Treat a changed commit at the same version as a discrepancy to investigate. Confirm approval, migration and rollback before adopting a change.

## Planned modules in 1.1.0

Use `"version": "1.1.0"` and add a required top-level `planned` array. All other fields retain their 1.0.0 meaning. A 1.0.0 snapshot has no such field. Use 1.6.1.3 or newer on both sides for the new format. Each planned row has exactly the five fields below. This fictional row could accompany the earlier Orbit example.

~~~json
{"id":"Clock","owner":"BHF-Orbit","path":"Time/Clock","layer":"module","capabilities":["integer tick"]}
~~~

Up to 512 plans may reserve names, locations and search labels. IDs and capabilities are unique across both collections. Roots may not overlap within an owner. A plan has no API, target, dependency, version or commit. It cannot be pinned, used in a dependency graph or queried for impact. Inspect `source` in search and classify results. A `planned` result has `available: false`. Start a scoped [creation request](COORDINATION.md#requests-for-planned-work) if needed. The ability to find a registered implementation is separate from target qualification or adoption.

## Review an owner and compare snapshots

~~~powershell
$master = Read-Host 'Approved foundation snapshot path'
$mirror = Read-Host 'Owner snapshot path'
python -B Tools/BH/bh.py registry compare $master $mirror
python -B Tools/BH/bh.py registry owner $master BHF-Orbit
~~~

Supply one or more mirror files after the master. Each file must validate. Comparison uses the same canonical JSON digest as the handoff. Whitespace and object key order can differ. Array order matters. A mismatch stops the command. Compare against the latest reviewed foundation revision and reconcile differences before opening a new exchange. For an open request always use the original snapshot. Owner output separates registered modules from plans. Both commands read only the named files.

Use `Registry/BH-Framework-Registry.json` in the foundation repository as the studio master. Publish matching copies at that path in the participating framework repositories. Review changes once in the master, copy the approved file in each owner checkout, then compare again. Keep the actual catalog, repository names and consumer pins private. The installed `.bh/modules.json` remains a separate local file.
