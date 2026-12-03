NATS candidate 27 focused audit
===============================

Copyright 2026 Qore Technologies, s.r.o.

Scope: two new test-only NATS patches (four Go files), source registration, RPM changelog and qualification evidence. Runtime sources and all previously qualified patches remain byte-identical to candidate26. This is permission to run a candidate matrix, not commit/upload qualification.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New patches, controls and evidence state copyright 2026.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 13. %modern directive present
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 24. No blocking operations without cancellation support
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 34. Response/output types use private Fields
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - Existing route/flow acknowledgements replace unobserved completion. Real stalledWait uses Go virtual time for exact budgets; network delivery and monitoring still run with original 1s request bounds. No production workaround, warning suppression or performance-bound increase.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - Virtual-clock fixture clients are private. The bounded failure logger protects records with a mutex and releases it before reporting. Existing route notifications synchronize subscription propagation.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Logger retains at most 10000 messages. Virtual timer cases run without wall-clock sleeps. Existing integration tests retain network assertions.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - 31 positive and negative records verified. Mutants changing minimum by 1ns, exceeding remaining budget and ignoring release all fail. Missing stream interest reproduces the original batch failure on all distributions.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Evidence records exact fixes, controls and three still-unrooted failure families. Stream-creation timeout remains unchanged and has failure-only diagnostic capture.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - N/A: this scope adds Go fixture corrections and packaging metadata only; no C++, Qore, QPP, DataProvider, module or JAR changes.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - No credentials or new external network access. Focused runs are offline on isolated bridges. Every source and patch has a manifest checksum.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - 100 race repetitions of state/batch and stall controls pass per target; combined controls pass 900 reported results per distribution. All 21 packaging tests pass. Every prepared Go file matches tested combined157 or unchanged candidate26; 79 patches apply with zero fuzz.
