[mach](../README.md) / **lower**

# mach.lower

lowering of checked modules into one mirl module

a unit lowers the top-level declarations of each of its modules, one module for a target that
compiles each apart and every module of the artifact for one that compiles it whole, then every
instance and class copy their code reaches, directly or through other instances, that no other
object of the build defines for it, and each instance it defines for the others. `verify_module`
holds the result to mirl's verifier, and a refusal there is the lowering's own fault, never the
source's.

The directory's root module is [`mach.lower`](../lower.md).

| Module | |
| :--- | :--- |
| [`alias`](alias.md) | what evaluating an expression can name, write or read, and which places a write through a pointer could reach |
| [`builder`](builder.md) | the emission layer over mirl's builder: each operation lowering asks for, made at the cursor in the function being built |
| [`constnode`](constnode.md) | a published constant value laid out as the constant bytes of its type: a record's fields at their offsets, a tag's case code and payload, an array's or a vector's elements at the element stride, a string leaf as a pointer to its bytes, and an address as a relocation against the symbol it points into |
| [`context`](context.md) | the state of one lowering, and the questions about it that every lowering walk asks |
| [`debug`](debug.md) | the debug information of the object being built: the types its records name, described once each and keyed alike in every module, the scopes of source blocks, and the functions, locals and globals the source declares |
| [`decl`](decl.md) | the lowering of declarations: functions, instances, class copies and globals |
| [`entry`](entry.md) | the entries of functions under the other calling convention, made where a function is named across the convention line, and lowered once the module's own declarations are |
| [`evaluate`](evaluate.md) | what comptime evaluation asks of a lowering: the capabilities a context is given, which read the module in scope and lay types out as the object being built does |
| [`expr`](expr.md) | the lowering of expressions into mirl values, places and branches |
| [`handle`](handle.md) | the mirl handle a source handle type is, held to the parts, word ties and texel numbers the target's handle catalog states for its kind |
| [`intrinsic`](intrinsic.md) | an `#[intrinsic]` declaration of the selected target held to the row its calls become |
| [`irt`](irt.md) | the mirl types lowering builds: interned in the module's type table, laid out by the target's data layout and never by mach |
| [`irtype`](irtype.md) | the mirl type a value of a source type is held in, lowered once per type, and where a tag places the payload of each case |
| [`linkage`](linkage.md) | what a build declares about linkage, owned by the build's project and read by the lowering that names declarations and the linker that binds imports: each declaration's export name and library, the name each declaration links under once the lowering has named it, and the library each imported symbol is pinned to |
| [`mangle`](mangle.md) | linkage names: the symbols of declarations, tests and generic, value and pack instances |
| [`naming`](naming.md) | which code may name a function or a module `val` or `var` mach lowers (mirl.ir.linkage.Naming), as its definition and every declaration of it state it alike |
| [`object`](object.md) | the functions and globals of the object being built: its definitions, its declarations of what others define, their alignment and thread model, and its anonymous constants |
| [`operation`](operation.md) | an `#[intrinsic("mirl", "ir", name, options...)]` declaration held to its operation's row |
| [`placement`](placement.md) | placement: a module global `#[at(offset)]` places, as its object carries it to the link |
| [`queue`](queue.md) | the class copies and instances the object's code asks to have lowered into it after its own declarations |
| [`secrecy`](secrecy.md) | the secrecy lowering states, and holds a declaration to |
| [`setup`](setup.md) | making the `LowerContext` of a unit's requests, moving it from one module to the next and releasing it |
| [`shader`](shader.md) | a shader declaration's `gpu.` attributes as the mirl attributes of the target family that reads them |
| [`signature`](signature.md) | the mirl signature of a function: from its source type, a C-variadic call of it or a pack instance of it, each parameter and result with the extension and convention the source states |
| [`slot`](slot.md) | the stack slots the walk makes for locals and temporaries, each stating the bytes its source type lays out as public |
| [`stmt`](stmt.md) | the lowering of statements, with `asm` blocks and the comptime `$if` and `$each` among them |
| [`storage`](storage.md) | storage choices for one expression, never inherited by its children |
| [`symbol`](symbol.md) | what the object means by each symbol: its linkage and naming, the one function or global that holds it, and the refusal of a symbol that would mean two things |
| [`testrunner`](testrunner.md) | the tests a build collects and the dispatcher that runs one of them by index |
| [`trust`](trust.md) | what a caller may trust of a function from its declaration alone, and the promises a declaration of one states to mirl |
| [`value`](value.md) | a value lowering holds: a mirl value of the function being built, or a constant, a function or a global the builder makes a value of where an instruction uses it |
| [`written`](written.md) | the language's own spellings of target instructions, which decide the `intrinsic` calls it refuses |

