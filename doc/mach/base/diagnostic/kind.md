[mach](../../README.md) / [base](../README.md) / [diagnostic](README.md) / **kind**

# mach.base.diagnostic.kind

the diagnostic code registry

one closed table, and the only place a kind is declared. every diagnostic
names its row when it is raised, and each row carries a dotted key named by
the subject it concerns: the key is the diagnostic's stable code, which the
renderer prints and a profile's `allow` and a declaration's `#[expect]`
select by. a key's leading components name a family, so `vector` selects
every key under `vector.`. the table is append-only: a row is never removed
or reordered and its key never changes meaning, and a retired kind keeps its
row so its key is never reused. only a warning row can be silenced or
expected. a selection naming an error row is refused rather than read as
unknown

Source: [`src/base/diagnostic/kind.mach`](../../../../src/base/diagnostic/kind.mach)

| Type | | |
| :--- | :--- | :--- |
| [`Kind`](#kind) | `def` | a kind of diagnostic, whose number is stable and whose key a manifest and `#[expect]` name |
| [`Level`](#level) | `def` | how severe a kind is where nothing selects otherwise |
| [`Spec`](#spec) | `rec` | kind:    the row's own kind, which is its position in the table plus one key:     the dotted key the kind is printed and selected by level:   the severity every diagnostic of the kind is raised at source:  the kind is decided by the source alone, whatever the target, goal          or profile, so an `#[expect]` of it that nothing fulfils is reported retired: nothing raises the kind any more |
| [`KindSet`](#kindset) | `rec` | a set of kinds, one bit per kind the table declares |
| [`Selection`](#selection) | `rec` | what one key or family selects from the table |

| Functions | |
| :--- | :--- |
| [`at`](#at) | the row at `i` in declaration order, nil past the end |
| [`spec`](#spec-1) | the row of `k`, nil for NONE or a kind no row declares |
| [`is_error`](#is_error) | a diagnostic of kind `k` is an error: severity is the row's level, and a kind no row declares is a defect, raised as an error if at all |
| [`is_warning`](#is_warning) | a diagnostic of kind `k` is a warning |
| [`is_note`](#is_note) | a diagnostic of kind `k` is a note |
| [`live`](#live) | the kind can be raised: a row declares it and it is not retired |
| [`key_of`](#key_of) | the key of `k`, nil for NONE or a kind no row declares |
| [`named`](#named) | the kind whose key is exactly `key`, retired or not |
| [`set_make`](#set_make) | an empty set |
| [`set_add`](#set_add) | add `k` to `s` |
| [`set_has`](#set_has) | whether `k` is in the set, which a kind no row declares never is |
| [`set_union`](#set_union) | add every kind of `other` to `s` |
| [`select`](#select) | the rows `selector` covers |
| [`selection_unknown`](#selection_unknown) | the selection covers no live warning or error row |
| [`selection_is_empty`](#selection_is_empty) | the selection covers no warning row |

---

## Constants

| Name | Type | Value | |
| :--- | :--- | :--- | :--- |
| `LEVEL_WARNING` | `Level` | `0` |  |
| `NONE` | `Kind` | `0` | the zero kind names no row, and no diagnostic may be raised with it |
| `IMPORT_UNUSED` | `Kind` | `1` |  |
| `DECL_DEPRECATED` | `Kind` | `2` |  |
| `DOC_LINT` | `Kind` | `3` |  |
| `FWD_INSTANCES` | `Kind` | `4` |  |
| `TARGET_SKIPPED` | `Kind` | `6` |  |
| `SECRET_NOT_OBLIVIOUS` | `Kind` | `8` |  |
| `FLOAT_INEXACT` | `Kind` | `9` |  |
| `VECTOR_SCALARIZE` | `Kind` | `10` |  |
| `EXPECT_UNFULFILLED` | `Kind` | `11` |  |
| `ABI_TYPE_HAS_BODY` | `Kind` | `12` |  |
| `ABI_TYPE_OPAQUE` | `Kind` | `13` |  |
| `ABI_TYPE_UNAVAILABLE` | `Kind` | `14` |  |
| `ABI_TYPE_UNKNOWN` | `Kind` | `15` |  |
| `ADDRESS_COMPTIME_PARAM` | `Kind` | `16` |  |
| `ADDRESS_GENERIC_FUNCTION` | `Kind` | `17` |  |
| `ADDRESS_PACKED_MEMBER` | `Kind` | `18` |  |
| `ADDRESS_TEMPORARY` | `Kind` | `19` |  |
| `ARRAY_INFERRED_LENGTH` | `Kind` | `21` |  |
| `ARRAY_LENGTH_NOT_CONST` | `Kind` | `22` |  |
| `ARRAY_LENGTH_VALUE` | `Kind` | `23` |  |
| `ARRAY_LITERAL_LENGTH` | `Kind` | `24` |  |
| `ASM_EXTENSION` | `Kind` | `27` |  |
| `ASM_ISA_MISSING` | `Kind` | `30` |  |
| `ASM_LOCAL` | `Kind` | `32` |  |
| `ASM_OPERAND` | `Kind` | `33` |  |
| `ASM_SYNTAX` | `Kind` | `34` |  |
| `ASM_UNAVAILABLE` | `Kind` | `36` |  |
| `ASM_UNSUPPORTED` | `Kind` | `38` |  |
| `ASM_UNTERMINATED` | `Kind` | `39` |  |
| `ASSIGN_IMMUTABLE` | `Kind` | `40` |  |
| `ASSIGN_NOT_PLACE` | `Kind` | `41` |  |
| `ASSIGN_READONLY_STORAGE` | `Kind` | `42` |  |
| `BINDING_UNTYPED` | `Kind` | `43` |  |
| `BINDING_VAL_UNINITIALIZED` | `Kind` | `44` |  |
| `CALL_ARITY` | `Kind` | `45` |  |
| `CALL_C_VARIADIC_PROMOTION` | `Kind` | `46` |  |
| `CALL_NOT_CALLABLE` | `Kind` | `47` |  |
| `CALL_SPREAD` | `Kind` | `48` |  |
| `CAST_INVALID` | `Kind` | `49` |  |
| `CAST_REINTERPRET_SIZE` | `Kind` | `50` |  |
| `CAST_TAG_REPRESENTATION` | `Kind` | `51` |  |
| `CAST_VECTOR_ELEMENT` | `Kind` | `52` |  |
| `CAST_VECTOR_SHAPE` | `Kind` | `53` |  |
| `COMPILER_INTERNAL` | `Kind` | `54` |  |
| `COMPTIME_ARGUMENT_NOT_CONSTANT` | `Kind` | `55` |  |
| `COMPTIME_CASE_DESCRIPTOR` | `Kind` | `56` |  |
| `COMPTIME_CASE_NO_PAYLOAD` | `Kind` | `57` |  |
| `COMPTIME_CASE_PAYLOAD` | `Kind` | `58` |  |
| `COMPTIME_CASES_NOT_TAG` | `Kind` | `59` |  |
| `COMPTIME_CAST` | `Kind` | `60` |  |
| `COMPTIME_CAST_UNTYPED` | `Kind` | `61` |  |
| `COMPTIME_CT_MUL` | `Kind` | `62` |  |
| `COMPTIME_DESCRIPTOR_MEMBER` | `Kind` | `63` |  |
| `COMPTIME_DISCRIMINANT_OF` | `Kind` | `64` |  |
| `COMPTIME_DIVISION_BY_ZERO` | `Kind` | `65` |  |
| `COMPTIME_ERROR_DIRECTIVE` | `Kind` | `66` |  |
| `COMPTIME_EXTENSION_UNKNOWN` | `Kind` | `67` |  |
| `COMPTIME_FIELD_DESCRIPTOR` | `Kind` | `68` |  |
| `COMPTIME_FIELD_TYPE_BINDING` | `Kind` | `69` |  |
| `COMPTIME_FIELDS_NOT_RECORD` | `Kind` | `70` |  |
| `COMPTIME_FLOAT_WIDTH_MISMATCH` | `Kind` | `71` |  |
| `COMPTIME_GATE_ONLY` | `Kind` | `72` |  |
| `COMPTIME_INTRINSIC_ARITY` | `Kind` | `73` |  |
| `COMPTIME_LENGTH_OF` | `Kind` | `74` |  |
| `COMPTIME_NEEDS_INSTANCE` | `Kind` | `75` |  |
| `COMPTIME_NOT_CONSTANT` | `Kind` | `76` |  |
| `COMPTIME_NOT_EVALUABLE` | `Kind` | `77` |  |
| `COMPTIME_NOT_INTEGER` | `Kind` | `78` |  |
| `COMPTIME_OFFSET_OF` | `Kind` | `79` |  |
| `COMPTIME_OPERAND_TYPE` | `Kind` | `80` |  |
| `COMPTIME_OVERFLOW` | `Kind` | `81` |  |
| `COMPTIME_PARAM_FN_VALUE` | `Kind` | `82` |  |
| `COMPTIME_PATH_RESERVED` | `Kind` | `83` |  |
| `COMPTIME_PATH_ROOT` | `Kind` | `84` |  |
| `COMPTIME_PATH_UNAVAILABLE` | `Kind` | `85` |  |
| `COMPTIME_PATH_UNEVALUABLE` | `Kind` | `86` |  |
| `COMPTIME_PATH_UNKNOWN` | `Kind` | `87` |  |
| `COMPTIME_POINTEE_OF` | `Kind` | `88` |  |
| `COMPTIME_SHIFT_COUNT` | `Kind` | `89` |  |
| `COMPTIME_TOO_EARLY` | `Kind` | `90` |  |
| `COMPTIME_TYPE_ARGUMENT` | `Kind` | `91` |  |
| `COMPTIME_TYPE_CONSTRUCTOR` | `Kind` | `92` |  |
| `COMPTIME_TYPE_ID` | `Kind` | `93` |  |
| `COMPTIME_TYPE_NOT_VALUE` | `Kind` | `94` |  |
| `COMPTIME_TYPE_OPERAND` | `Kind` | `95` |  |
| `COMPTIME_TYPE_UNRESOLVED` | `Kind` | `96` |  |
| `COMPTIME_UNMEASURABLE` | `Kind` | `97` |  |
| `COMPTIME_USER_ERROR` | `Kind` | `98` |  |
| `CONDITION_TYPE` | `Kind` | `99` |  |
| `CONST_OUT_OF_RANGE` | `Kind` | `100` |  |
| `CONST_TUPLE_DEPENDENT` | `Kind` | `101` |  |
| `DECL_VECTOR_SPELLED_NAME` | `Kind` | `102` |  |
| `ATTRIBUTE_ALIGN` | `Kind` | `103` |  |
| `ATTRIBUTE_ARGUMENT` | `Kind` | `104` |  |
| `ATTRIBUTE_ARITY` | `Kind` | `105` |  |
| `ATTRIBUTE_CONFLICT` | `Kind` | `106` |  |
| `ATTRIBUTE_DUPLICATE` | `Kind` | `107` |  |
| `ATTRIBUTE_MISPLACED` | `Kind` | `108` |  |
| `ATTRIBUTE_REQUIRES` | `Kind` | `109` |  |
| `ATTRIBUTE_UNKNOWN` | `Kind` | `110` |  |
| `EACH_ELEMENT_TYPE` | `Kind` | `111` |  |
| `EACH_INITIALIZER` | `Kind` | `112` |  |
| `EACH_MUTABLE` | `Kind` | `113` |  |
| `EACH_SEQUENCE` | `Kind` | `114` |  |
| `EMBED_ARGUMENT` | `Kind` | `115` |  |
| `EMBED_ESCAPES_ROOT` | `Kind` | `116` |  |
| `EMBED_INITIALIZER` | `Kind` | `117` |  |
| `EMBED_NO_LOCATION` | `Kind` | `118` |  |
| `EMBED_PATH_TEMPLATE` | `Kind` | `119` |  |
| `EMBED_SIZE` | `Kind` | `120` |  |
| `EMBED_TARGET` | `Kind` | `121` |  |
| `EMBED_TYPE` | `Kind` | `122` |  |
| `EMBED_UNREADABLE` | `Kind` | `123` |  |
| `EXPECT_DUPLICATE_KEY` | `Kind` | `124` |  |
| `EXPECT_ERROR_KEY` | `Kind` | `125` |  |
| `EXPECT_UNKNOWN_KEY` | `Kind` | `126` |  |
| `EXT_DATA_INITIALIZER` | `Kind` | `127` |  |
| `EXT_VARIADIC_BODY` | `Kind` | `128` |  |
| `EXTENSION_DUPLICATE` | `Kind` | `129` |  |
| `EXTENSION_TARGET_ONLY` | `Kind` | `130` |  |
| `EXTENSION_UNKNOWN` | `Kind` | `131` |  |
| `FIELD_DUPLICATE_INIT` | `Kind` | `132` |  |
| `FIELD_MISSING_VALUE` | `Kind` | `133` |  |
| `FIELD_UNKNOWN` | `Kind` | `134` |  |
| `FIELD_VOID_RECEIVER` | `Kind` | `135` |  |
| `FIN_JUMP` | `Kind` | `136` |  |
| `FIN_RET` | `Kind` | `137` |  |
| `FWD_NOT_SYMBOL` | `Kind` | `138` |  |
| `FWD_PUB` | `Kind` | `139` |  |
| `GATE_CONST_NOT_INTEGER` | `Kind` | `140` |  |
| `GATE_CYCLE` | `Kind` | `141` |  |
| `GATE_NOT_CONSTANT` | `Kind` | `142` |  |
| `GATE_NOT_U1` | `Kind` | `143` |  |
| `GATE_RUNTIME_VALUE` | `Kind` | `144` |  |
| `GATE_TYPE_QUESTION` | `Kind` | `145` |  |
| `GENERIC_ARGUMENT` | `Kind` | `146` |  |
| `GENERIC_ARITY` | `Kind` | `147` |  |
| `GENERIC_COMPTIME_VALUE_PARAM` | `Kind` | `148` |  |
| `GENERIC_MISSING_TYPE_ARGS` | `Kind` | `150` |  |
| `GENERIC_NOT_GENERIC` | `Kind` | `151` |  |
| `GLOBAL_INIT_NOT_CONSTANT` | `Kind` | `152` |  |
| `GUARD_ASSIGN` | `Kind` | `153` |  |
| `GUARD_UNSTABLE_PLACE` | `Kind` | `154` |  |
| `HANDLE_ARGUMENTS` | `Kind` | `155` |  |
| `HANDLE_HAS_BODY` | `Kind` | `156` |  |
| `HANDLE_NOT_DEF` | `Kind` | `157` |  |
| `HANDLE_OPERAND_TYPE` | `Kind` | `160` |  |
| `HANDLE_ROLE` | `Kind` | `162` |  |
| `HANDLE_STORAGE` | `Kind` | `163` |  |
| `HANDLE_UNBOUND` | `Kind` | `164` |  |
| `HANDLE_UNKNOWN_CONSTRUCTOR` | `Kind` | `165` |  |
| `INDEX_NOT_INDEXABLE` | `Kind` | `166` |  |
| `INDEX_OUT_OF_BOUNDS` | `Kind` | `167` |  |
| `INDEX_TYPE` | `Kind` | `168` |  |
| `LAYOUT_CYCLE` | `Kind` | `169` |  |
| `LAYOUT_UNAVAILABLE` | `Kind` | `171` |  |
| `LITERAL_MALFORMED` | `Kind` | `173` |  |
| `LITERAL_OUT_OF_RANGE` | `Kind` | `174` |  |
| `LITERAL_UNTERMINATED_CHAR` | `Kind` | `175` |  |
| `LITERAL_UNTERMINATED_STRING` | `Kind` | `176` |  |
| `MODULE_ALIAS_EXPECTED` | `Kind` | `177` |  |
| `MODULE_NOT_IN_DEPS` | `Kind` | `178` |  |
| `NAKED_BODY` | `Kind` | `179` |  |
| `NAME_DUPLICATE` | `Kind` | `180` |  |
| `NAME_NOT_TYPE` | `Kind` | `181` |  |
| `NAME_NOT_VALUE` | `Kind` | `182` |  |
| `NAME_UNRESOLVED` | `Kind` | `183` |  |
| `OP_OPERAND_COUNT` | `Kind` | `184` |  |
| `OP_UNKNOWN` | `Kind` | `185` |  |
| `OPERATOR_AGGREGATE_EQUALITY` | `Kind` | `186` |  |
| `OPERATOR_OPERAND_MISMATCH` | `Kind` | `187` |  |
| `OPERATOR_OPERAND_TYPE` | `Kind` | `188` |  |
| `PACK_BODYLESS` | `Kind` | `189` |  |
| `PACK_MEMBER` | `Kind` | `190` |  |
| `PACK_SPREAD` | `Kind` | `191` |  |
| `PTR_DEREF_NON_POINTER` | `Kind` | `192` |  |
| `PTR_UNTYPED_ACCESS` | `Kind` | `193` |  |
| `RANGE_COUNT_INVALID` | `Kind` | `194` |  |
| `RANGE_COUNT_NOT_CONSTANT` | `Kind` | `195` |  |
| `RANGE_OUT_OF_BOUNDS` | `Kind` | `196` |  |
| `RET_VALUE` | `Kind` | `197` |  |
| `SECRET_ADDRESS` | `Kind` | `198` |  |
| `SECRET_BRANCH` | `Kind` | `199` |  |
| `SECRET_CAST_QUALIFIER` | `Kind` | `200` |  |
| `SECRET_INDEX` | `Kind` | `201` |  |
| `SECRET_PTR_ERASE` | `Kind` | `202` |  |
| `SECRET_STRIP_TARGET` | `Kind` | `203` |  |
| `SECRET_TAG_CASE` | `Kind` | `204` |  |
| `SECRET_TARGET_UNVERIFIABLE` | `Kind` | `205` |  |
| `SECRET_UNVERIFIABLE` | `Kind` | `206` |  |
| `SECRET_VARIABLE_LATENCY` | `Kind` | `207` |  |
| `SECRET_VARIADIC` | `Kind` | `208` |  |
| `SECRET_VARIANT_MISMATCH` | `Kind` | `209` |  |
| `SECRET_VARIANT_UNPROVABLE` | `Kind` | `210` |  |
| `SEL_NOT_A_CASE` | `Kind` | `211` |  |
| `SEL_NOT_PLACE` | `Kind` | `212` |  |
| `SEL_NOT_TAG` | `Kind` | `213` |  |
| `SHIFT_COUNT` | `Kind` | `214` |  |
| `SOURCE_CONTROL_CHAR` | `Kind` | `215` |  |
| `SOURCE_UNEXPECTED_CHAR` | `Kind` | `216` |  |
| `SPIRV_CAPABILITY` | `Kind` | `217` |  |
| `SPIRV_CONTROL_FLOW` | `Kind` | `218` |  |
| `SPIRV_INTERFACE` | `Kind` | `219` |  |
| `SPIRV_READONLY_STORE` | `Kind` | `220` |  |
| `SPIRV_RECURSION` | `Kind` | `221` |  |
| `SPIRV_RECURSIVE_TYPE` | `Kind` | `222` |  |
| `SPIRV_STAGE_SIGNATURE` | `Kind` | `223` |  |
| `SPIRV_UNSUPPORTED` | `Kind` | `224` |  |
| `SYNTAX_EXPECTED_DECL` | `Kind` | `226` |  |
| `SYNTAX_EXPECTED_EXPR` | `Kind` | `227` |  |
| `SYNTAX_EXPECTED_NAME` | `Kind` | `228` |  |
| `SYNTAX_EXPECTED_PATH` | `Kind` | `229` |  |
| `SYNTAX_EXPECTED_TOKEN` | `Kind` | `230` |  |
| `SYNTAX_EXPECTED_TYPE` | `Kind` | `231` |  |
| `SYNTAX_NESTING_DEPTH` | `Kind` | `232` |  |
| `TAG_CONSTRUCTOR_FORM` | `Kind` | `233` |  |
| `TAG_DISCRIMINATOR_NARROW` | `Kind` | `234` |  |
| `TAG_DISCRIMINATOR_TYPE` | `Kind` | `235` |  |
| `TAG_DUPLICATE_CASE` | `Kind` | `236` |  |
| `TAG_NO_CASES` | `Kind` | `237` |  |
| `TAG_NO_DISCRIMINATOR` | `Kind` | `238` |  |
| `TAG_NOT_TAG` | `Kind` | `239` |  |
| `TAG_PAYLOAD_COUNT` | `Kind` | `240` |  |
| `TAG_PAYLOAD_MISSING` | `Kind` | `241` |  |
| `TAG_PAYLOAD_NAMED` | `Kind` | `242` |  |
| `TAG_PAYLOAD_UNEXPECTED` | `Kind` | `243` |  |
| `TAG_PAYLOAD_UNGUARDED` | `Kind` | `244` |  |
| `TAG_SELECTOR_VALUE` | `Kind` | `245` |  |
| `TAG_UNKNOWN_CASE` | `Kind` | `246` |  |
| `TARGET_INT_WIDTH` | `Kind` | `247` |  |
| `TARGET_NO_FLOAT` | `Kind` | `248` |  |
| `TARGET_UNSUPPORTED_OP` | `Kind` | `249` |  |
| `TEST_DUPLICATE` | `Kind` | `251` |  |
| `TEST_STATUS_RANGE` | `Kind` | `252` |  |
| `TEST_STRING_NAME` | `Kind` | `253` |  |
| `TESTING_USE` | `Kind` | `254` |  |
| `TYPE_MISMATCH` | `Kind` | `255` |  |
| `TYPE_RECURSIVE` | `Kind` | `256` |  |
| `UNI_LITERAL_FIELDS` | `Kind` | `257` |  |
| `USE_UNRESOLVED` | `Kind` | `258` |  |
| `VARIADIC_NO_FIXED_PARAM` | `Kind` | `259` |  |
| `VECTOR_INVALID_TYPE` | `Kind` | `260` |  |
| `VECTOR_LANE_INDEX_DYNAMIC` | `Kind` | `261` |  |
| `VECTOR_LITERAL_LENGTH` | `Kind` | `262` |  |
| `VECTOR_LITERAL_NAMED` | `Kind` | `263` |  |
| `VECTOR_LITERAL_TYPE` | `Kind` | `264` |  |
| `VECTOR_OPERAND_TYPE` | `Kind` | `265` |  |
| `VECTOR_OPERATOR_UNSUPPORTED` | `Kind` | `266` |  |
| `VECTOR_PACKED_FIELD` | `Kind` | `267` |  |
| `VECTOR_RANGE_WIDTH` | `Kind` | `268` |  |
| `VECTOR_SCALARIZE_REFUSED` | `Kind` | `269` |  |
| `VECTOR_SHIFT_COUNT` | `Kind` | `270` |  |
| `VISIBILITY_NOT_EXPORTED` | `Kind` | `272` |  |
| `ALLOW_DUPLICATE_KEY` | `Kind` | `273` |  |
| `ALLOW_ERROR_KEY` | `Kind` | `274` |  |
| `ALLOW_UNKNOWN_KEY` | `Kind` | `275` |  |
| `ARTIFACT_BLOCKED` | `Kind` | `276` |  |
| `ARTIFACT_KIND_UNSUPPORTED` | `Kind` | `277` |  |
| `ARTIFACT_NO_OUTPUT` | `Kind` | `278` |  |
| `ARTIFACT_NONE_DECLARED` | `Kind` | `279` |  |
| `ARTIFACT_NOT_BUILT` | `Kind` | `280` |  |
| `ARTIFACT_NOT_EXECUTABLE` | `Kind` | `281` |  |
| `ARTIFACT_NOT_RUNNABLE` | `Kind` | `282` |  |
| `ARTIFACT_REQUIREMENT_UNREACHABLE` | `Kind` | `283` |  |
| `ARTIFACT_RESOURCE_EMPTY` | `Kind` | `284` |  |
| `ARTIFACT_RESOURCE_UNREADABLE` | `Kind` | `285` |  |
| `CATALOG_MALFORMED` | `Kind` | `286` |  |
| `CATALOG_UNSUPPORTED` | `Kind` | `287` |  |
| `CLEAN_PATH_INVALID` | `Kind` | `288` |  |
| `CLI_FLAG_CONFLICT` | `Kind` | `289` |  |
| `CLI_FLAG_INAPPLICABLE` | `Kind` | `290` |  |
| `CLI_FLAG_REMOVED` | `Kind` | `291` |  |
| `CLI_FLAG_REPEATED` | `Kind` | `292` |  |
| `CLI_FLAG_UNKNOWN` | `Kind` | `293` |  |
| `CLI_FLAG_VALUE` | `Kind` | `294` |  |
| `CLI_OPERAND` | `Kind` | `295` |  |
| `CLI_OUTPUT_PATH` | `Kind` | `296` |  |
| `CLI_UNKNOWN_ACTION` | `Kind` | `297` |  |
| `CLI_UNKNOWN_COMMAND` | `Kind` | `298` |  |
| `DEP_ADD` | `Kind` | `299` |  |
| `DEP_ALREADY_DECLARED` | `Kind` | `300` |  |
| `DEP_CONFLICT` | `Kind` | `301` |  |
| `DEP_CYCLE` | `Kind` | `302` |  |
| `DEP_DESTINATION_EXISTS` | `Kind` | `303` |  |
| `DEP_FETCH` | `Kind` | `306` |  |
| `DEP_ID_MISMATCH` | `Kind` | `308` |  |
| `DEP_LIMIT` | `Kind` | `311` |  |
| `DEP_NESTED` | `Kind` | `313` |  |
| `DEP_NO_PROJECT_ID` | `Kind` | `314` |  |
| `DEP_NO_RELEASE` | `Kind` | `315` |  |
| `DEP_NO_SOURCE` | `Kind` | `317` |  |
| `DEP_NOT_DECLARED` | `Kind` | `318` |  |
| `DEP_NOT_DIRECTORY` | `Kind` | `319` |  |
| `DEP_NOT_IN_CLOSURE` | `Kind` | `321` |  |
| `DEP_OFFLINE` | `Kind` | `323` |  |
| `DEP_PATH_EMPTY` | `Kind` | `324` |  |
| `DEP_PATH_ESCAPE` | `Kind` | `325` |  |
| `DEP_PATH_SAME` | `Kind` | `326` |  |
| `DEP_REF_INVALID` | `Kind` | `327` |  |
| `DEP_REF_MISMATCH` | `Kind` | `328` |  |
| `DEP_RELEASE_SELECTOR` | `Kind` | `330` |  |
| `DEP_REPOSITORY_METADATA` | `Kind` | `331` |  |
| `DEP_SHADOWS_PROJECT` | `Kind` | `332` |  |
| `DEP_SOURCE_COUNT` | `Kind` | `334` |  |
| `DEP_STILL_REQUIRED` | `Kind` | `335` |  |
| `DEP_SYMLINK` | `Kind` | `336` |  |
| `DEP_UNPINNED` | `Kind` | `338` |  |
| `DEP_UNREALIZED` | `Kind` | `339` |  |
| `DEP_UNREPRODUCIBLE` | `Kind` | `340` |  |
| `DEP_UNSATISFIABLE` | `Kind` | `341` |  |
| `DEP_VERSION_UNMET` | `Kind` | `343` |  |
| `EDITOR_NO_BUFFER` | `Kind` | `344` |  |
| `EDITOR_TARGET_SELECTION` | `Kind` | `345` |  |
| `ENV_NAME_COMPARE` | `Kind` | `346` |  |
| `ENV_READ` | `Kind` | `347` |  |
| `EXTENSION_INVALID_NAME` | `Kind` | `348` |  |
| `EXTENSION_TOO_MANY` | `Kind` | `349` |  |
| `FS_CLOSE` | `Kind` | `350` |  |
| `FS_CREATE` | `Kind` | `351` |  |
| `FS_CURRENT_DIR` | `Kind` | `352` |  |
| `FS_IO` | `Kind` | `353` |  |
| `FS_OPEN` | `Kind` | `354` |  |
| `FS_READ` | `Kind` | `355` |  |
| `FS_REMOVE` | `Kind` | `356` |  |
| `FS_STAT` | `Kind` | `357` |  |
| `FS_TEMP` | `Kind` | `358` |  |
| `FS_WRITE` | `Kind` | `359` |  |
| `GLOB_INACCESSIBLE` | `Kind` | `363` |  |
| `GLOB_NO_MATCH` | `Kind` | `364` |  |
| `GLOB_SHAPE` | `Kind` | `365` |  |
| `GLOB_SPECIAL_ENTRY` | `Kind` | `366` |  |
| `GLOB_SYMLINK` | `Kind` | `367` |  |
| `LINK_IMPORT_LIBRARY` | `Kind` | `368` |  |
| `LINK_INPUT_FORMAT` | `Kind` | `369` |  |
| `LINK_INPUT_INVALID` | `Kind` | `370` |  |
| `LINK_INPUT_NOT_FOUND` | `Kind` | `371` |  |
| `LINK_INPUT_UNREADABLE` | `Kind` | `372` |  |
| `LINK_LOADER_NAME_CONFLICT` | `Kind` | `373` |  |
| `LINK_LOCAL_MISSING` | `Kind` | `374` |  |
| `LINK_STATIC_CLAIMS_SYMBOLS` | `Kind` | `377` |  |
| `LINK_SYMBOL_CLAIM_CONFLICT` | `Kind` | `378` |  |
| `LINK_UNKNOWN_TABLE` | `Kind` | `379` |  |
| `MACH_VERSION_UNACCEPTED` | `Kind` | `381` |  |
| `MANIFEST_DUPLICATE_ENTRY` | `Kind` | `383` |  |
| `MANIFEST_INVALID_NAME` | `Kind` | `384` |  |
| `MANIFEST_INVALID_VALUE` | `Kind` | `385` |  |
| `MANIFEST_KEY_CONFLICT` | `Kind` | `386` |  |
| `MANIFEST_MISSING_REQUIRED` | `Kind` | `387` |  |
| `MANIFEST_NUL_BYTE` | `Kind` | `388` |  |
| `MANIFEST_PATH` | `Kind` | `389` |  |
| `MANIFEST_REMOVED_KEY` | `Kind` | `390` |  |
| `MANIFEST_TOO_MANY_ENTRIES` | `Kind` | `391` |  |
| `MANIFEST_UNKNOWN_KEY` | `Kind` | `392` |  |
| `MANIFEST_VALUE_TYPE` | `Kind` | `394` |  |
| `NEED_CYCLE` | `Kind` | `395` |  |
| `NEED_FORM` | `Kind` | `396` |  |
| `NEED_NO_MATCH` | `Kind` | `397` |  |
| `NEED_SELF` | `Kind` | `398` |  |
| `OUTPUT_AMBIGUOUS` | `Kind` | `399` |  |
| `OUTPUT_COLLISION` | `Kind` | `400` |  |
| `OUTPUT_PATH_INVALID` | `Kind` | `401` |  |
| `OUTPUT_WRITE` | `Kind` | `402` |  |
| `PATH_CREATE` | `Kind` | `403` |  |
| `PATH_ENTRY_TYPE` | `Kind` | `404` |  |
| `PATH_INACCESSIBLE` | `Kind` | `405` |  |
| `PATH_NOT_CANONICAL` | `Kind` | `406` |  |
| `PATH_SYMLINK` | `Kind` | `407` |  |
| `PROCESS_NAME_EMPTY` | `Kind` | `408` |  |
| `PROCESS_NO_STATUS` | `Kind` | `409` |  |
| `PROCESS_NOT_EXECUTABLE` | `Kind` | `410` |  |
| `PROCESS_NOT_FOUND` | `Kind` | `411` |  |
| `PROCESS_PATH_ENV` | `Kind` | `412` |  |
| `PROCESS_SPAWN` | `Kind` | `413` |  |
| `PROCESS_TIMEOUT` | `Kind` | `414` |  |
| `PROCESS_WAIT` | `Kind` | `415` |  |
| `PROJECT_EMPTY` | `Kind` | `416` |  |
| `PROJECT_FILE_EXISTS` | `Kind` | `417` |  |
| `PROJECT_FILE_KIND` | `Kind` | `418` |  |
| `PROJECT_INVALID_ID` | `Kind` | `419` |  |
| `PROJECT_MANIFEST_NAME` | `Kind` | `420` |  |
| `PROJECT_NO_MANIFEST` | `Kind` | `421` |  |
| `PROJECT_PATH_INVALID` | `Kind` | `422` |  |
| `SELECTION_AMBIGUOUS` | `Kind` | `423` |  |
| `SELECTION_DUPLICATE_DEFAULT` | `Kind` | `424` |  |
| `SELECTION_UNKNOWN` | `Kind` | `425` |  |
| `SELECTION_UNSUPPORTED_TARGET` | `Kind` | `426` |  |
| `SOURCE_DEPENDENCY_TREE` | `Kind` | `427` |  |
| `SOURCE_LOAD` | `Kind` | `428` |  |
| `SOURCE_NESTING_DEPTH` | `Kind` | `429` |  |
| `SOURCE_NOT_REGULAR` | `Kind` | `430` |  |
| `SOURCE_NUL_BYTE` | `Kind` | `431` |  |
| `STEP_ARGV_EMPTY` | `Kind` | `432` |  |
| `STEP_CACHE_RECORD` | `Kind` | `433` |  |
| `STEP_ENVIRONMENT` | `Kind` | `434` |  |
| `STEP_EXECUTABLE_NOT_FOUND` | `Kind` | `435` |  |
| `STEP_EXIT` | `Kind` | `436` |  |
| `STEP_OUTPUT_COLLISION` | `Kind` | `437` |  |
| `STEP_OUTPUT_DUPLICATE` | `Kind` | `438` |  |
| `STEP_OUTPUT_MISSING` | `Kind` | `439` |  |
| `STEP_OUTPUT_RESERVED` | `Kind` | `440` |  |
| `STEP_OUTPUT_UNDECLARED` | `Kind` | `441` |  |
| `STEP_OUTPUT_UNVERIFIABLE` | `Kind` | `442` |  |
| `STEP_PATH_OUTSIDE` | `Kind` | `443` |  |
| `STEP_PUBLISH` | `Kind` | `444` |  |
| `STEP_SIGNAL` | `Kind` | `445` |  |
| `STEP_SNAPSHOT` | `Kind` | `446` |  |
| `STEP_SPAWN` | `Kind` | `447` |  |
| `STEP_STAGING` | `Kind` | `448` |  |
| `STEP_TIMEOUT` | `Kind` | `449` |  |
| `STEP_TOO_MANY_PATHS` | `Kind` | `450` |  |
| `STEP_WAIT` | `Kind` | `451` |  |
| `TARGET_INVALID` | `Kind` | `452` |  |
| `TARGET_NO_ARTIFACTS` | `Kind` | `453` |  |
| `TARGET_NOT_RUNNABLE` | `Kind` | `455` |  |
| `TARGET_OUTPUT_UNSUPPORTED` | `Kind` | `456` |  |
| `TARGET_RESERVED_NAME` | `Kind` | `457` |  |
| `TARGET_STACK_SIZE` | `Kind` | `458` |  |
| `TARGET_UNSUPPORTED` | `Kind` | `459` |  |
| `TEMPLATE_AMBIGUOUS_ARTIFACT` | `Kind` | `460` |  |
| `TEMPLATE_ARTIFACT_NOT_REQUIRED` | `Kind` | `461` |  |
| `TEMPLATE_UNAVAILABLE` | `Kind` | `463` |  |
| `TEMPLATE_UNKNOWN_VARIABLE` | `Kind` | `464` |  |
| `TEMPLATE_UNTERMINATED` | `Kind` | `465` |  |
| `TEST_NONE_DECLARED` | `Kind` | `466` |  |
| `TOML_MALFORMED` | `Kind` | `467` |  |
| `VERSION_INVALID` | `Kind` | `470` |  |
| `VERSION_INVALID_RANGE` | `Kind` | `471` |  |
| `LINK_NO_EXPORTS` | `Kind` | `480` |  |
| `LINK_SECTION_UNSUPPORTED` | `Kind` | `484` |  |
| `RESOURCE_ICON_MALFORMED` | `Kind` | `491` |  |
| `RESOURCE_METADATA_INVALID` | `Kind` | `492` |  |
| `RESOURCE_SIZE_LIMIT` | `Kind` | `493` |  |
| `NAME_BUILTIN_TYPE` | `Kind` | `495` |  |
| `ATTRIBUTE_NOT_CONSTANT` | `Kind` | `496` |  |
| `SELECTION_NO_HOST_TARGET` | `Kind` | `497` |  |
| `READ_WRITEONLY_STORAGE` | `Kind` | `499` |  |
| `SPIRV_WRITEONLY_LOAD` | `Kind` | `500` |  |
| `OP_SIGNATURE` | `Kind` | `501` |  |
| `OP_OPERAND_NOT_CONSTANT` | `Kind` | `502` |  |
| `OP_OPERAND_VALUE` | `Kind` | `503` |  |
| `OP_RESULT_FLOW` | `Kind` | `504` |  |
| `GENERIC_GROWING_CYCLE` | `Kind` | `505` |  |
| `DEF_NO_TYPE` | `Kind` | `506` |  |
| `TARGET_RETIRED_SPELLING` | `Kind` | `507` |  |
| `SECRET_TARGET_UNENFORCEABLE` | `Kind` | `508` |  |
| `TARGET_BASELINE_REQUIRED` | `Kind` | `509` |  |
| `COMPTIME_CAST_RANGE` | `Kind` | `510` |  |
| `COMPTIME_NAN_UNSPECIFIED` | `Kind` | `511` |  |
| `ADDRESS_THREAD_LOCAL` | `Kind` | `512` |  |
| `ATTRIBUTE_RENAMED` | `Kind` | `513` |  |
| `READOUT_CLOCK_REFUSED` | `Kind` | `514` | mirl's stage clock refused a read, so a -vv stage row it would have timed is short |
| `LINK_REPORT` | `Kind` | `515` | what a finished link reports of its inputs, as the traits it dropped |
| `CONDITION_U8` | `Kind` | `516` |  |
| `U1_AS_U8` | `Kind` | `517` |  |
| `ASM_HEAD` | `Kind` | `518` |  |
| `ASM_HEAD_RENAMED` | `Kind` | `519` |  |
| `SECRET_TARGET_UNGUARANTEED` | `Kind` | `520` | a hard constant-time function on a target that does not guarantee the timing its code needs |
| `DEP_NOTE` | `Kind` | `521` | a note a dependency command writes as it works |
| `DEP_EFFECT` | `Kind` | `522` | a change a dependency command made before it failed, written after the failure |
| `PROJECT_CREATED` | `Kind` | `523` | `mach init` made the project |
| `DEP_REALIZED` | `Kind` | `524` | `mach init` realized a dependency it declared |
| `DEP_DECLARED` | `Kind` | `525` | `mach init` declared a dependency without realizing it |
| `MEMORY_REFUSED` | `Kind` | `526` | the allocator refused storage the command needed |
| `SECRET_CALL_UNTRUSTED` | `Kind` | `527` | a constant-time function passing what holds a secret to a callee whose declaration does not make it constant time |
| `NAME_RESERVED` | `Kind` | `528` | a symbol the source defines under a name the compiler delivers a symbol of its own under, as a helper's |
| `SECRET_COMPTIME` | `Kind` | `529` | a value whose type holds a secret, read where a compile-time value is asked for |
| `JUMP_NO_LOOP` | `Kind` | `530` | a `brk` or `cnt` with no enclosing loop to leave or continue |
| `DEF_CYCLE` | `Kind` | `531` | a type alias whose definition names itself, directly or through other aliases |
| `EXT_FUN_BODY` | `Kind` | `532` | a body on an ext fun, which declares a foreign import |
| `FUN_BODYLESS` | `Kind` | `533` | a fun with no body that is neither ext nor intrinsic |
| `EXT_GENERIC` | `Kind` | `534` | an ext fun with type or comptime parameters, whose instances no foreign library exports |
| `PACK_NOT_LAST` | `Kind` | `535` | a parameter written after a variadic pack parameter |
| `EXT_SIGNATURE` | `Kind` | `537` | an `ext fun` and a definition, or two `ext fun`s, of one symbol in one module that state different signatures |
| `NAME_CLASH` | `Kind` | `538` | a module's reference to another module's declaration under a symbol the module defines itself |
| `NORETURN_RETURNS` | `Kind` | `539` | a `#[noreturn]` function whose body may return, or one that states a result |
| `RET_MISSING` | `Kind` | `540` | a function with a result type whose body can reach its end without a `ret` |
| `TEST_FAILED` | `Kind` | `541` | a test that failed when it ran: it exited nonzero, was stopped by a signal, timed out or could not be run |
| `ARTIFACT_ENTRYLESS_BIN` | `Kind` | `542` | a bin whose link leaves its system's optional entry absent, so it is a module of its exports, which `kind = "module"` states |
| `FWD_EXT` | `Kind` | `543` | `ext` before `fwd`, which re-exports a Mach declaration and imports nothing foreign |
| `USE_PUB` | `Kind` | `544` | `pub` before `use` |
| `USE_EXT` | `Kind` | `545` | `ext` before `use`, which imports a module and nothing foreign |
| `TEST_PUB` | `Kind` | `546` | `pub` before `test` |
| `TEST_EXT` | `Kind` | `547` | `ext` before `test`, which has a body and imports nothing |
| `DEF_EXT` | `Kind` | `548` | `ext` before `def`, which names a type, where `ext` declares foreign functions and data |
| `REC_EXT` | `Kind` | `549` | `ext` before `rec`, which declares a type, where `ext` declares foreign functions and data |
| `UNI_EXT` | `Kind` | `550` | `ext` before `uni`, which declares a type, where `ext` declares foreign functions and data |
| `TAG_EXT` | `Kind` | `551` | `ext` before `tag`, which declares a type, where `ext` declares foreign functions and data |
| `PACK_COMPTIME` | `Kind` | `552` | a `$` on a variadic pack parameter, which is already unrolled at compile time |
| `RUNTIME_ARRAY_PLACE` | `Kind` | `553` | a run-time array `[]T` spelled anywhere but as the last field of a record |
| `RUNTIME_ARRAY_VALUE` | `Kind` | `554` | a value of a type holding a run-time array, which has no size: a local, a parameter, a result, a literal, an assignment, an array element, a nested field or `$size_of` |
| `RUNTIME_ARRAY_TARGET` | `Kind` | `555` | a run-time array used on a target with no gpu storage buffer to hold one |
| `RUNTIME_ARRAY_BINDING` | `Kind` | `556` | a module binding of a type holding a run-time array that is not bound as gpu storage |
| `MANIFEST_MANUAL_EDIT` | `Kind` | `557` | a manifest edit mach cannot make in place, as of a table written inline or by dotted keys |
| `MANIFEST_KEY_ABSENT` | `Kind` | `558` | a manifest key or entry an edit or a read names, which the manifest does not write |
| `MANIFEST_REFERENCED` | `Kind` | `559` | an entry a removal names, which other entries of the manifest still name |
| `MANIFEST_EDITED` | `Kind` | `560` | what an edit of a manifest did to it, or would do under a dry run |
| `MANIFEST_NOTE` | `Kind` | `561` | what an edit of a manifest did beyond what it was asked, as a reference it rewrote |
| `MANIFEST_RACED` | `Kind` | `562` | a manifest that changed on disk while an edit of it was made, which the edit leaves as it is |
| `PROJECT_EDIT_UNAVAILABLE` | `Kind` | `563` | `mach project edit` where no terminal ui can be drawn and the environment names no editor |
| `PROJECT_EDITOR` | `Kind` | `564` | the editor `mach project edit` opens the manifest in, which could not run or did not exit 0 |
| `PROJECT_EDIT_DISCARDED` | `Kind` | `565` | a manifest edit made in an editor, refused by the check and discarded at the person's word |
| `PROJECT_TERMINAL` | `Kind` | `566` | the terminal `mach project edit` draws on, lost while it ran |
| `CONVENTION_BOUNDARY` | `Kind` | `567` | a function type in the signature of a platform-convention function or function type that is not platform convention itself |
| `CONVENTION_WEAK` | `Kind` | `568` | a definition replacing a visible `#[weak]` default under another convention |
| `CONVENTION_ADDRESS` | `Kind` | `569` | a cast between a function type mach's convention calls and an address or an integer, a place such a value may meet code of the platform's convention |
| `EXT_TYPE` | `Kind` | `570` | an `ext fun` parameter or result of a type with no C meaning: a tag, an integer wider than the target's C convention states, or an array by value |
| `MIGRATE_NOTE` | `Kind` | `571` | what `mach migrate` found and left for the person: a dependency it did not migrate, or the `ext fun` declarations it read as written |
| `VECTOR_REQUIRED` | `Kind` | `572` | a function that requires its loops vectorized holds one the optimizer left scalar |
| `PURE_EFFECT` | `Kind` | `573` | a function given to a `#[pure]` function type whose body reads or writes memory past its frame, as mirl's effects inference finds it |
| `FIN_EACH` | `Kind` | `574` | a `fin` directly in a `$each` body, whose copies are no blocks and so have no exit for it to run at |
| `COMPTIME_PARAMETER_TYPE` | `Kind` | `575` | an argument to a comptime parameter of a type no comptime parameter holds, as a record or an array |
| `INLINE_UNEXPANDED` | `Kind` | `576` | a call of an `inline("always")` function the inliner could not expand, which stays a call |
| `COUNT` | `usize` | `576` |  |

## Types

### Kind

```mach
pub def Kind: u16
```

a kind of diagnostic, whose number is stable and whose key a manifest and `#[expect]` name

### Level

```mach
pub def Level: u8
```

how severe a kind is where nothing selects otherwise

### Spec

```mach
pub rec Spec {
    kind:    Kind;
    key:     str;
    level:   Level;
    source:  bool;
    retired: bool;
}
```

kind:    the row's own kind, which is its position in the table plus one
key:     the dotted key the kind is printed and selected by
level:   the severity every diagnostic of the kind is raised at
source:  the kind is decided by the source alone, whatever the target, goal
         or profile, so an `#[expect]` of it that nothing fulfils is reported
retired: nothing raises the kind any more. the row stays so its key is
         never given to another kind

### KindSet

```mach
pub rec KindSet {
    words: [SET_WORDS]u64;
}
```

a set of kinds, one bit per kind the table declares

| Field | Type | |
| :--- | :--- | :--- |
| `words` | `[SET_WORDS]u64` | the bits, kind k at bit k % 64 of word k / 64 |

### Selection

```mach
pub rec Selection {
    warnings: KindSet;
    errors:   usize;
    source:   bool;
}
```

what one key or family selects from the table

warnings: the warning rows it covers
errors:   how many error rows it covers
source:   a covered warning row is decided by the source alone

## Functions

### at

```mach
pub fun at(i: usize) *Spec
```

the row at `i` in declaration order, nil past the end

### spec

```mach
pub fun spec(k: Kind) *Spec
```

the row of `k`, nil for NONE or a kind no row declares

### is_error

```mach
pub fun is_error(k: Kind) bool
```

a diagnostic of kind `k` is an error: severity is the row's level, and a kind
no row declares is a defect, raised as an error if at all

### is_warning

```mach
pub fun is_warning(k: Kind) bool
```

a diagnostic of kind `k` is a warning

### is_note

```mach
pub fun is_note(k: Kind) bool
```

a diagnostic of kind `k` is a note

### live

```mach
pub fun live(k: Kind) bool
```

the kind can be raised: a row declares it and it is not retired

### key_of

```mach
pub fun key_of(k: Kind) str
```

the key of `k`, nil for NONE or a kind no row declares

### named

```mach
pub fun named(key: str) opt[Kind]
```

the kind whose key is exactly `key`, retired or not

### set_make

```mach
pub fun set_make() KindSet
```

an empty set

### set_add

```mach
pub fun set_add(s: *KindSet, k: Kind)
```

add `k` to `s`. a kind no row declares is never a member

### set_has

```mach
pub fun set_has(s: *KindSet, k: Kind) bool
```

whether `k` is in the set, which a kind no row declares never is

### set_union

```mach
pub fun set_union(s: *KindSet, other: *KindSet)
```

add every kind of `other` to `s`

### select

```mach
pub fun select(selector: str) Selection
```

the rows `selector` covers. nothing at all when it is unknown

### selection_unknown

```mach
pub fun selection_unknown(s: *Selection) bool
```

the selection covers no live warning or error row

### selection_is_empty

```mach
pub fun selection_is_empty(s: *Selection) bool
```

the selection covers no warning row

