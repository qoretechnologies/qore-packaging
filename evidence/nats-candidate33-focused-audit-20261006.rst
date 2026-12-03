NATS trace-response dispatch completion audit
=============================================

Copyright 2026 Qore Technologies, s.r.o.

Scope: candidate33 production tracing fix and four new regressions only. Earlier NATS changes and remaining full-build gates retain their separate status. Evidence: nats-candidate33-qualification-20261006.json.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New patch and controls carry 2026 copyright.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 13. %modern directive present
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 24. No blocking operations without cancellation support
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 34. Response/output types use private Fields
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - A deterministic ordering regression fails on the previous source. Cleanup now requires dispatch completion and every response; no retry or timeout change.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - Pass
     - No C++ changes. Go-managed state is cleared only after completion; malformed/duplicate responses preserve invariants.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - dispatchComplete and response/import trees use the existing siMu. Race-detector tests cover 30000 concurrent completion handoffs on all three distributions.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - Pass
     - Boolean dispatch completion and typed response structures; no unsafe casts or untyped callbacks.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - One mutex/check at dispatch completion; existing response traversal and cleanup complexity retained.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - Missing/malformed headers, duplicates, nested out-of-order responses and JetStream dual readiness are tested.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Patch documents the lifetime ordering. Evidence records baseline failure, source verification, 1638 passing focused/full tracing tests and remaining gates.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - Go response-lifetime change; no Qore/QPP/C++ module, DataProvider, sandbox, Java binding or Qore test change.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - Existing reply mappings and account boundaries retained. client.go restores the original trace destination before sendEvent, so clearing remote import mappings does not affect the origin trace.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - Four deterministic regressions, 100 repetitions of the affected integration case per target, all 46 tracing tests per target, and fuzz-zero verification of all 86 patches pass.
