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
| `CORE` | `Skill` | `Skill{...}` | the core skill, which every agent working in Mach loads first |
| `TOPICS_N` | `usize` | `7` | length of TOPICS |
| `TOPICS` | `[TOPICS_N]Skill` | `[TOPICS_N]Skill{...}` | the topics, in the order the index lists them |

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

