[mach](../../README.md) / [package](../README.md) / [git](README.md) / **credential**

# mach.package.git.credential

credential: what every place an https git source's authorization is kept agrees on. each
place is one Finder, and the table that asks them in order is credential.finders

Source: [`src/package/git/credential.mach`](../../../../src/package/git/credential.mach)

Uses types from [`mach.base.fail`](../../base/fail.md).

| Type | | |
| :--- | :--- | :--- |
| [`Target`](#target) | `rec` | the source a credential is found for |
| [`Credential`](#credential) | `rec` |  |
| [`Finder`](#finder) | `rec` | one place credentials are kept |

| Functions | |
| :--- | :--- |
| [`host_of`](#host_of), [`authority_of`](#authority_of) | |
| [`target`](#target-1) | the target of an https `url`, false for a url of another scheme or a host too long to hold |
| [`basic`](#basic) | writes `Basic` and the base64 of `user:secret` into `out`, with TOKEN_USER for an empty user |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `VALUE_BYTES` | `usize` | `4096` | the longest authorization value, the one mach-git carries |
| `HOST_BYTES` | `usize` | `256` | the longest host, port included, a credential is found for |
| `PAIR_BYTES` | `usize` | `2048` | the longest user and secret pair a basic value is made of |
| `TOKEN_USER` | `str` | `"x-access-token"` | the user a token alone is sent as, which github, gitlab and gitea accept |

## Types

### Target

```mach
pub rec Target {
    host:      [HOST_BYTES]u8;
    authority: [HOST_BYTES]u8;
}
```

the source a credential is found for

| Field | Type | |
| :--- | :--- | :--- |
| `host` | `[HOST_BYTES]u8` | its host, lowercased, nul-terminated |
| `authority` | `[HOST_BYTES]u8` | its host and the port when the url names one, lowercased, nul-terminated |

### Credential

```mach
pub rec Credential {
    value: [VALUE_BYTES]u8;
    len:   usize;
    from:  usize;
}
```

| Field | Type | |
| :--- | :--- | :--- |
| `value` | `[VALUE_BYTES]u8` | the whole authorization value, such as `Basic <base64>` |
| `len` | `usize` | its length, zero when none was found |
| `from` | `usize` | the finder that found it |

### Finder

```mach
pub rec Finder {
    find:  fun(*std.allocator.Allocator, *Target, *Credential) err[mach.base.fail.Fail];
    where: fun(*std.allocator.Allocator, *Target, *std.io.writer.Writer);
}
```

one place credentials are kept

| Field | Type | |
| :--- | :--- | :--- |
| `find` | `fun(*std.allocator.Allocator, *Target, *Credential) err[mach.base.fail.Fail]` | writes the credential for a target, left empty when this place has none. a place that is there but cannot be read, or is unsafe to read, is a failure, never an absence |
| `where` | `fun(*std.allocator.Allocator, *Target, *std.io.writer.Writer)` | names the place for a target in a refusal, or writes nothing where this host keeps no such place |

## Functions

### host_of

```mach
pub fun host_of(t: *Target) str
```

### authority_of

```mach
pub fun authority_of(t: *Target) str
```

### target

```mach
pub fun target(url: str, t: *Target) bool
```

the target of an https `url`, false for a url of another scheme or a host too long to hold

### basic

```mach
pub fun basic(out: *Credential, user: *u8, user_len: usize, secret: *u8, secret_len: usize) bool
```

writes `Basic` and the base64 of `user:secret` into `out`, with TOKEN_USER for an empty user.
false when the pair is longer than PAIR_BYTES

