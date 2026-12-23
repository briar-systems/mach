[mach](../../README.md) / [front](../README.md) / **sema**

# mach.front.sema

| Module | |
| :--- | :--- |
| [`abitype`](abitype.md) | `#[abi_type]` declarations: C types whose layout the target supplies, such as `va_list` |
| [`attribute`](attribute.md) | checking each attribute against its declaration: its places, arguments and rule |
| [`binding`](binding.md) | the binding a name has in one typing frame, where a `$if` arm may give it one |
| [`builtin`](builtin.md) | the built-ins a `#[gpu.builtin]` names: the spir-v built-in each stands for, whether a stage writes it, and the type the pipeline binds it at, which type checking holds a declaration to and lowering spells the built-in by |
| [`capability`](capability.md) | the comptime capabilities a sema walk publishes for each of its phases |
| [`check`](check.md) | the type rules sema holds each site to: assignments, calls, indexes, members and casts |
| [`coerce`](coerce.md) | literal coercion, and the rule for when a value of one type may be assigned to another |
| [`constant`](constant.md) | the module constants sema binds: every module `val` whose initializer evaluates at compile time, bound once in sema's own bindings, which its result publishes to lowering and to every importer |
| [`context`](context.md) | the state of one sema walk: the module typing it shares, the module it reads, the instance it types and its own walk state, with the reads and reports every check makes |
| [`convention`](convention.md) | calling conventions: what `#[convention]` may state, the function types a platform signature may name, and the functions named across the convention line |
| [`declared`](declared.md) | the types declarations and type nodes declare: resolving type nodes, typing nominals and laying them out, and the occurs and secrecy checks over them |
| [`embed`](embed.md) | the checks on `#[embed]` declarations and the file each one names |
| [`exttype`](exttype.md) | the types an `ext fun` takes and returns |
| [`fields`](fields.md) | field graphs: the field tables a set of types reaches, captured for another reader |
| [`formula`](formula.md) | the formula of an open array length: the expression a generic declares, kept as text over the types it reads, so it is the same length wherever it is spelled alike and an instance settles it with no syntax at hand |
| [`generics`](generics.md) | the instantiation of a generic the sema context names, and the checks each instance owes its type annotations |
| [`growth`](growth.md) | which of a module's templates can instantiate themselves without end |
| [`guard`](guard.md) | tag payload guards: the lexical regions in which a payload place may be used, and the cases of a place a chain of `sel` tests leaves possible |
| [`handle`](handle.md) | `#[handle]` declarations, the types a target mints, and where a handle may be held |
| [`infer`](infer.md) | typing expressions: each expression's type, the checks on its operands, and the instances its calls ask for |
| [`inferred`](inferred.md) | the lengths `[_]T` array types take from the array and string literals that fix them |
| [`instance`](instance.md) | the instances a module's sema discovers and the typing of each, which lowering reads |
| [`interface`](interface.md) | what a module publishes for the lowering of every module that imports it, in place of its syntax tree: the facts of each module-level function and binding, the deep value of each module constant, and the public surface a `fwd` re-exports |
| [`length`](length.md) | the length an open array takes at an instance: its formula worked out over the types the instance puts in it, by the operators a compile-time evaluation applies to the same expression as syntax |
| [`lint`](lint.md) | the lints over a typed module: uses of deprecated declarations, and testing declarations reached from code outside a test |
| [`literal`](literal.md) | the checks over a typed module's literals: float precision, defaulted literals and shifts |
| [`measure`](measure.md) | what an intrinsic answers of a type: its size, its alignment, the offset of a member, its element count or its identity, or why it has none, and whether it is of a shape |
| [`module`](module.md) | typing one module: its declarations and bodies, the instances they ask for, and the result it publishes, and typing one instance on its own (instance_sema) |
| [`noreturn`](noreturn.md) | the `#[noreturn]` rule: a function so marked states no result and holds no `ret` |
| [`op`](op.md) | an `#[intrinsic(owner, set, name)]` function names what a call of it becomes |
| [`product`](product.md) | what sema publishes for a module, and how one module reads another's |
| [`publish`](publish.md) | builds a module's interface once sema has typed it: every module-level function and binding as its declaration says, every module constant evaluated to its deep value, and the public surface its resolution published |
| [`recipe`](recipe.md) | type recipes: the canonical encoding behind `$type_id` and the names of anonymous types |
| [`stmt`](stmt.md) | typing statements, with the comptime `$if` and `$each` that stand among them |
| [`surface`](surface.md) | the typed surface a module publishes to its importers: each public symbol's type and bound constant, and the field recipes of the types they reach |
| [`template`](template.md) | the template part of a module's interface: what an importer's lowering reads to emit an instance of one of the module's generic, comptime-parameter or pack functions, or a copy of one of its functions taking a pointer where pointers name a storage class |
| [`typename`](typename.md) | a semantic type spelled as a program writes it, for diagnostics and debug names |
| [`unsized`](unsized.md) | run-time arrays `[]T` and the records ending in one, which have no size |
| [`variant`](variant.md) | the generic unions an annotation instantiates must have variants agreeing on secrecy under their arguments, which no check of the generic declaration can answer |

