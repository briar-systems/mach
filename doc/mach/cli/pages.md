[mach](../README.md) / [cli](README.md) / **pages**

# mach.cli.pages

the sections more than one command's page holds, each one record kind written one way: a
manifest's targets as `project_target` records and dependencies as `dependency` records, each
followed by an `override` record for a requirement it replaces

Source: [`src/cli/pages.mach`](../../../src/cli/pages.mach)

Uses types from [`mach.manifest.operation`](../manifest/operation.md), [`mach.package.list`](../package/list.md), [`mach.report.page`](../report/page.md).

| Functions | |
| :--- | :--- |
| [`targets`](#targets) | the manifest's targets as a section of `project_target` records, the host's marked |
| [`dependencies`](#dependencies) | declared dependencies as a section of `dependency` records, each followed by an `override` record for every requirement it replaces, which a person reads under it |

---

## Functions

### targets

```mach
pub fun targets(p: *mach.report.page.Page, targets: *Vector[mach.manifest.operation.TargetLine], empty: str)
```

the manifest's targets as a section of `project_target` records, the host's marked

| Parameter | |
| :--- | :--- |
| `p` | the page |
| `targets` | the targets |
| `empty` | what a person reads in the section's place when there are none |

### dependencies

```mach
pub fun dependencies(p: *mach.report.page.Page, rows: *Vector[mach.package.list.Row], realized: bool, empty: str)
```

declared dependencies as a section of `dependency` records, each followed by an `override`
record for every requirement it replaces, which a person reads under it

| Parameter | |
| :--- | :--- |
| `p` | the page |
| `rows` | the dependencies and their overrides, as `mach dep list` reads them |
| `realized` | the rows carry a pin and a state, which are columns; elsewhere both are null |
| `empty` | what a person reads in the section's place when there are none |

