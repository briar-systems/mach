[mach](../README.md) / [base](README.md) / **user_dir**

# mach.base.user_dir

user_dir: the directories mach keeps for the user who runs it, outside any project. one rule
for every host: the config directory is XDG_CONFIG_HOME/mach, else ~/.config/mach, on linux
and macOS, and %APPDATA%\\mach on windows. each is written nul-terminated into a buffer of
PATH_BYTES, and false means the host names no such directory

Source: [`src/base/user_dir.mach`](../../../src/base/user_dir.mach)

| Functions | |
| :--- | :--- |
| [`joined`](#joined) | `base`, the separator and `leaf`, into `out` |
| [`home`](#home) | the user's home: HOME, and on windows USERPROFILE when HOME is unset, as git reads it |
| [`xdg_config`](#xdg_config) | XDG_CONFIG_HOME when it is absolute, else ~/.config, on every host, as git reads it too |
| [`config`](#config) | mach's config directory |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `PATH_BYTES` | `usize` | `4096` |  |
| `SEPARATOR` | `str` | `"\\"` where `$mach.build.sys == $mach.sys.windows`; `"/"` otherwise |  |

## Functions

### joined

```mach
pub fun joined(base: str, leaf: str, out: *u8) bool
```

`base`, the separator and `leaf`, into `out`

### home

```mach
pub fun home(out: *u8) bool
```

the user's home: HOME, and on windows USERPROFILE when HOME is unset, as git reads it

### xdg_config

```mach
pub fun xdg_config(out: *u8) bool
```

XDG_CONFIG_HOME when it is absolute, else ~/.config, on every host, as git reads it too

### config

```mach
pub fun config(out: *u8) bool
```

mach's config directory

