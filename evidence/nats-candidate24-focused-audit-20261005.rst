NATS candidate 24 focused audit
===============================

Copyright 2026 Qore Technologies, s.r.o.

Scope: the eight patch groups added to candidate23, yielding 69 patches total. All 62 checklist items reviewed. This is a focused review, not complete broker qualification; the full three-target RPM matrix is still running.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New patch headers carry copyright 2026 and Apache-2.0; upstream file copyrights are preserved.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 13. %modern directive present
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 24. No blocking operations without cancellation support
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 34. Response/output types use private Fields
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - Root causes are recorded for all 14 failure families. No disabled tests, blanket retries, suppressed diagnostics or widened production timeouts. Original compaction completion bound and separate five-millisecond expiry check remain.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - Raft, account and sublist observer channels are installed/read/cleared under their existing locks. Notifications are nonblocking and coalescing, with nil observers in normal operation. Combined and focused race runs pass.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - Pass
     - Go channels, uint64 indices, typed request structures and explicit net.Conn wrappers preserve strong types. Native C++ runtime code is unchanged.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Unobserved production paths add a nil check. Observers wait on completion channels; no new polling loop or sleep. Buffered CONNECT bytes are retained by slice ownership and consumed once.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - Async publish and DeleteMsg errors are checked. CONNECT malformed/truncated/407 paths close the connection; short/large payloads and absent/extra Content-Length are covered. Deferred timer cleanup survives test assertions.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Each patch explains the corrected behavior. Progress and qualification records name roots, failed controls, valid negative controls and remaining full-matrix/installed gates.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - No corresponding Qore/C++ module, QPP class, DataProvider registration or new Qore test exists in these Go broker patch groups.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - No credentials or external service dependency added. Proxy payload bytes survive HTTP parsing without suppressing TLS hostname checks. Missing/restored route-name tests preserve exact certificate validation.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - 42 verified focused records: combined tests yield 360 reported race-enabled results per distribution; omitted compaction, discarded tunnel bytes and retained queue recipients fail negative controls. All prepared Go files match the qualified combined source or unchanged candidate23 byte for byte; lockfiles unchanged and all 69 patches apply with zero fuzz.
