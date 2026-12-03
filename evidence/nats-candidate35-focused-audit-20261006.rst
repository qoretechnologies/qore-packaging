NATS latency and OCSP fixture audit
===================================

Copyright 2026 Qore Technologies, s.r.o.

Scope: test-only dependency patch and packaging registration; preceding MQTT production changes retain separate candidate34 qualification.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New patch and evidence use 2026 copyright.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 13. %modern directive present
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 24. No blocking operations without cancellation support
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 34. Response/output types use private Fields
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - Fixes readiness, wrong metric subject/stale response and brittle error matching at their causes; production untouched.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - Pass
     - Server/connection/subscription cleanup retained; buffered responder error channel avoids blocking callback during failed test; timers stopped on exit.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - Ordered per-account route marker follows service subscription; logger installed before routes cache trace flags. sync.Once makes duplicate notifications safe. Race detector passes.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - Pass
     - Typed callback/logger/channel APIs; exact certificate identity asserted.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Removes arbitrary duplicate-response sleep; uses protocol and logger completion events with bounded failure deadlines.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - 360 repeated cases cover local/routed requests, duplicate replies, positive/negative OCSP behavior and observer scope.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Spec changelog and evidence explain all fixture corrections and remaining full-matrix gates.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - Go dependency test fixtures only; no Qore/C++ public API, providers, Java bindings or production sandbox/cancellation changes.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - No production transport/security changes; OCSP cannot pass on an arbitrary client error because exact server revocation/rejection events are required.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - All focused tests pass with -race on three distributions; packaging unit tests pass. Full matrix still required.
