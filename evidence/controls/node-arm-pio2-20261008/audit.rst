V8 ARM pio2 compiler diagnostic review
======================================

Copyright 2026 Qore Technologies, s.r.o.

All 62 checks: 10 Pass, 52 N/A, 0 Fail for control implementation. Retaining the production diagnostic is pending explicit user approval; package qualification remains open.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New controls and records carry 2026 copyright; copied V8 code retains its BSD license.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 13. %modern directive present
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 24. No blocking operations without cancellation support
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 34. Response/output types use private Fields
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - No production fix, flag change, suppression or runtime workaround. The exact retained diagnostic is pending user approval.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - Pass
     - Control-owned files use unique_ptr/lambda cleanup; BTI rejection uses stack state and unwinding. Both optimized Valgrind modes free all allocations.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - Controls run single-threaded without shared mutable production state.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - Pass
     - Typed native values and exact upstream functions/enums are retained. Conversion domains and unsupported inputs are explicitly checked.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Finite boundary and mode matrices validate the relevant paths without changing production cost.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - Negative controls verify rejection and error exits; no invalid diagnostic case is silently accepted.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Evidence records source proof, test results, adapters, oracle corrections and native-ARM qualification limits.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - Fixed inputs, offline containers and structured command arguments; no credentials or external writes.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - Both modes reproduce the exact warning and pass functional and Valgrind checks with zero errors and all allocations freed. Independent oracle/encoding checks prevent self-confirming expected values.
