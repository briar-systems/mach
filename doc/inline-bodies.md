# Inline bodies across modules

offers: the bodies a module's normal object offers the inliners of the modules that import it (design 2.7)

a module's offer is mirl's text of its functions another module's inliner may expand (mirl.opt.offer). its unit's
run makes it from the lowered module, on the thread that lowered it, right after lowering and before the compile
reads or changes the module (`make`). the offer is a pure function of the lowered module, so it does not depend on
which thread lowered it. a restored module offers what its object's record carries, which its lowering made when
the object was built, read on the owner before any unit.

offers pass between the units of a pass through its hand-over (`Handover`), the unit runner's ordered event for
them (compile/passes, run_units): each module is handed over exactly once, by its unit's run as soon as the offer is
made, empty when its lowering or its offer failed, or on the owner, as its entry holds it, when the pass begins or
when its unit begins without running. a unit reads the offers of the modules its lowered code refers to, which an
instance's code, lowered in the unit that reaches it, extends past the modules the unit imports, its own module's
where it is a test object, which declares what its normal object defines, and of every module an offer it chose a
piece of refers to in turn, since a chosen body declares the functions of those modules and their bodies are in their
offers. an offer so carries the modules its module's lowered code refers to (storage.Offer). a unit follows them
sixteen steps on from its own code (`STEPS_MOST`), so a chain of n modules costs each unit a fixed count of bodies and
not up to n of them. a function past the last step stays a call, and the unit defining it expands what it calls. only
an offer that holds an `inline("always")` function is read however far on its module lies, so each call of one is
expanded. a generic instance whose template states it does not count, since no offer holds one and each unit compiles
its own copy. a unit's
prepare reads no offer, and its run, once lowered, waits until each of them is handed over (`chosen`), never for an
import's compile, so each offer it reads is the one its import's source makes whatever the thread count. the pieces
chosen are the least set closed under those rules, which no order of reading changes, so the binary does not depend on
timing. every module code refers to is one the unit imports, directly or not, so its unit runs first. the unit's
completion on the owner, in unit order, then moves the offer its run made onto the module's entry (storage.Offer),
whose bytes stay where the importers read them. the compile binds, in that order, the pieces of each offer chosen on
the module as lowered that fit it as it stands (`attach`), reading the text of no other piece, before anything else
reads the module, so `--emit ir` prints the module as it is compiled, offers included.

a generic instance two or more modules of an image reach is shared (compile/ownership): the first of them in the
build's order owns it, its object defines it and every other refers to it, so its body is offered like a function's,
under a size limit of its own (mirl.opt.inline, `offered`). a unit that refers to one reads its owner's offer, which
its code names as it does a module whose function it calls, and the owner is always an earlier unit. an instance one
module reaches, one whose template states `inline("always")`, and every instance of an archive's members or of objects
for a later link, is a copy of each object that names it and in no offer.

which offered bodies a module binds is mirl's rule (mirl.opt.offer, `choose` and `bind`), and follows from what
the link calls. an offered function is a strong definition other objects see or a shared instance, never weak,
replaceable, a copy nor exported. an instance that is not shared is a merged copy, or weak on a target with no merged
definitions, and the copy constant-time code calls is local to its object, and none is offered. a body naming a merged
copy carries the instance whole, which the importer compiles as its own copy, and one naming a shared instance
declares it, as it does a function another object defines. so the link binds every other object's reference to the name to
that one definition, or refuses a second definition of it, and a mach reference is tied to its definition by its
symbol name at every step (lowering declares a callee by its link name, the link resolves by name). a body is bound
only for a function the module declares and does not define, which the link would have bound to the offering
import's definition whichever module the source named it through. a piece is not bound where the module defines a
name the piece's text states, the function it gives a body for or a symbol that body names: the module's own
references to that name never reach the link, so binding would reach the module's definition where linking reaches
the offerer's. nor is a piece bound that states another signature for a function than the module's declaration of
its name: the module's `ext fun` is then wrong about the definition, which mach trusts and does not check, and its
calls go through its own declaration as they do where no offer is bound. a piece left out keeps none of its
neighbours out. a function under an explicit `#[symbol]` is offered like any other, since its name is no less the
one strong definition the link keeps; only such a name can meet another module's, so a program that does not reuse a
name across modules loses no offer by this. a malformed offer, one mirl's bind refuses, is a defect.

an object's record lists every module whose offer its unit read while it chose, those nothing was chosen from among
them, each under its offer's key (compile/cache, `bound_stand`): the configuration, the module's source without its
tests, comments and layout, and the surfaces and templates of its imports, with where all of it stands in a build with
debug information. an offer is made of the module's lowered code before its own unit binds any, so it follows from
those, and the choice follows from the offers read and the unit alone. beside that key stands the digest of the shared
instances the offering module asks for, which module owns each and what each is made from (`owners_stand`), since an
instance moves to another owner by an edit the offering module may never see. a body edited in any module an object's unit
chose from, imported directly or not, so rebuilds the object, and one in a module it did not reach does not. an artifact
taken whole is one mirl module, whose inliner reads every body already, and makes none.
