NATS candidate37 focused audit
==============================

Copyright 2026 Qore Technologies, s.r.o.

Scope: three new patches, source registration, focused tests and documentation. This audit does not authorize publication or claim the unresolved workqueue and historical failures are fixed.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 9. Copyright 2026 on all new files
     - Pass
     - 2026 copyright in new patch headers and tests.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 13. %modern directive present
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 24. No blocking operations without cancellation support
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 34. Response/output types use private Fields
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - No threshold changes, warning filters or retry workarounds; explicit completion events and existing subject bounds address the observed paths.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - Pass
     - Server cleanup completes before reload; test callbacks use channels; subject-bound reads remain under the existing memory-store read lock.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - Pass
     - Go typed subjects, sequence numbers, errors and store values; strongly typed reference comparisons.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Dense hits retain one map lookup. Nine unchanged performance tests pass; purged-gap scans take 735-876 ns in the final measurements.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - Negative authorization, missing pull interest, absent filters, empty/closed stores, deleted bounds and nil/reused buffers are checked.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Dependency guide and machine-readable evidence state the changes, source hashes and unresolved gates.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - External Go dependency and packaging scope; no Qore/C++/QPP, provider registration, Java dependency or Qore sandbox/cancellation change.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - No authentication policy, production timing, broker exposure or dependency trust change.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - 600 pinned-account executions, 420 unknown-delivery/control executions, 138 broader store tests and 9 performance tests pass; source bundle matches all tested patches exactly.
