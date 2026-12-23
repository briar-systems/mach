[mach](README.md) / **skill**

# mach.skill

the agent skills the compiler carries: what an agent reads to use the language and the
compiler, each a Markdown file beside this module embedded into the executable, so an agent
reads the skills of the compiler it runs. `mach skill` serves them

a skill is its file and its row here: the core, and the topics an agent loads when its work
calls for one. what only some of a skill's work needs stands apart in references, each a file
of the skill's directory and a row of its table, so the skill itself stays short

Source: [`src/skill.mach`](../../src/skill.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Page`](#page) | `rec` | one page |
| [`Skill`](#skill) | `rec` | one skill |
| [`Asked`](#asked) | `tag` | what a name asked for stands for |

| Functions | |
| :--- | :--- |
| [`find`](#find) | the page asked for as `<skill>` or `<skill>/<reference>`, the core by its name `mach` |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `CORE` | `Skill` | `Skill{...}` | the core skill, which every agent working in Mach loads first |
| `TOPICS_N` | `usize` | `7` | length of TOPICS |
| `TOPICS` | `[TOPICS_N]Skill` | `[TOPICS_N]Skill{...}` | the topics, in the order the index lists them |

## Types

### Page

```mach
pub rec Page {
    name: str;
    when: str;
    text: *u8;
    len:  usize;
}
```

one page

| Field | Type | |
| :--- | :--- | :--- |
| `name` | `str` | what it is asked for by |
| `when` | `str` | one line saying when an agent loads it, double-quoted in an exported skill's frontmatter, so it holds no `"` or `\` |
| `text` | `*u8` | its Markdown, embedded |
| `len` | `usize` | bytes of text |

### Skill

```mach
pub rec Skill {
    page:       Page;
    references: Slice[Page];
}
```

one skill

| Field | Type | |
| :--- | :--- | :--- |
| `page` | `Page` | what an agent reads first. an exported topic is named `mach-` and its name |
| `references` | `Slice[Page]` | what it points to for the rest |

### Asked

```mach
pub tag Asked: u8 {
    unknown;
    unknown_reference: *Skill;
    skill:             *Skill;
    reference:         *Page;
}
```

what a name asked for stands for

| Case | Payload | |
| :--- | :--- | :--- |
| `unknown` |  | no topic |
| `unknown_reference` | `*Skill` | a reference this skill does not have |
| `skill` | `*Skill` | the skill of that name |
| `reference` | `*Page` | a page of a skill, asked for as `<skill>/<reference>` |

## Functions

### find

```mach
pub fun find(name: str) Asked
```

the page asked for as `<skill>` or `<skill>/<reference>`, the core by its name `mach`

