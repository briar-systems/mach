[mach](README.md) / **skill**

# mach.skill

the agent skills the compiler carries: what an agent reads to use the language and the
compiler, each a Markdown file beside this module embedded into the executable, so an agent
reads the skills of the compiler it runs. `mach skill` serves them

a skill is its file and its row here: the core, and the topics an agent loads when its work
calls for one

Source: [`src/skill.mach`](../../src/skill.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Skill`](#skill) | `rec` | one skill |

| Functions | |
| :--- | :--- |
| [`topic`](#topic) | the topic named `name`, nil when there is none |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CORE` | `Skill` | `Skill{ name: "mach", when: "Using the Mach language: load before writing, reviewing or fixing any .mach source or mach.toml. Leads with the rules where C, Rust, Zig and Go habits produce wrong Mach, then the reference and std idioms.", text: ?CORE_TEXT[0], len: $length_of(CORE_TEXT), }` | the core skill, which every agent working in Mach loads first |
| `TOPICS_N` | `usize` | `1` | length of TOPICS |
| `TOPICS` | `[TOPICS_N]Skill` | `[TOPICS_N]Skill{ Skill{ name: "cli", when: "Running the mach compiler: its commands, what a build reads and writes, and its diagnostics.", text: ?CLI_TEXT[0], len: $length_of(CLI_TEXT), }, }` | the topics, in the order the index lists them |

## Types

### Skill

```mach
pub rec Skill {
    name: str;
    when: str;
    text: *u8;
    len:  usize;
}
```

one skill

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | what it is asked for by, and the name an exported skill takes after `mach-` |
| `when` | `str` | one line saying when an agent loads it, the description an exported skill carries, double-quoted there, so it holds no `"` or `\` |
| `text` | `*u8` | its Markdown, embedded |
| `len` | `usize` | bytes of text |

## Functions

### topic

```mach
pub fun topic(name: str) *Skill
```

the topic named `name`, nil when there is none

