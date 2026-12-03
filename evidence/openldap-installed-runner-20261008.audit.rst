Installed OpenLDAP qualification runner audit
=============================================

Copyright 2026 Qore Technologies, s.r.o.

Scope: tools/qualify-installed.py, tests/test_installed_openldap.py, .gitlab-ci.yml, qualification/openldap-{fedora,leap,el10}-aarch64.json and docs/source-and-build-workflow.rst. All 255 unit tests and six local installed runtime/SDK phases pass without warning/error output. Each phase includes seven deterministic fixture cleanup tests and 86 LDAP cases/501 assertions. All 50 native RPM signatures verify. Native execution and the separately investigated Leap distribution-account bootstrap diagnostic remain acceptance gates.

.. list-table:: Complete audit-changes checklist
   :header-rows: 1

   * - Check
     - Status
     - Evidence

   * - 1. Entry exists in doxygen/lang/120_modules.dox.tmpl (for modules in the Qore repo; N/A for external module repos)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 2. Entry exists in doxygen/lang/900_release_notes.dox.tmpl (for modules in the Qore repo; external modules have release notes in their .qm)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 3. qore_user_module() or qore_external_user_module() call in CMakeLists.txt
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 4. Module added to QMOD list in CMakeLists.txt
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 5. .qm file has @section <lowercasemodname>intro as first doc section — must be all lowercase (e.g., avrodataproviderintro, not AvroDataProviderintro)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 6. %modern in .qm file — no redundant %new-style, %require-types, %strict-args, %enable-all-warnings
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 7. No parse directives (%requires, %modern, %new-style) in separated .qc files (check OUTSIDE of @code blocks only)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 8. No %include usage (deprecated for modules)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 9. Copyright 2026 on all new files
     - Pass
     - New tests, manifests and documentation carry 2026 copyright.

   * - 10. Directory layout: .qm inside qlib/<ModuleName>/ directory (not at qlib/<ModuleName>.qm for multi-file modules)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 11. No second .qm for the same module at qlib/<ModuleName>.qm
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 12. ns=Qore::XX matches the QoreNamespace constructor path
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 13. %modern directive present
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 14. Executable permission set (chmod +x)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 15. Uses %prepend-module-path  before %requires for in-repo modules (Qore and Qore modules only; not Qorus)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 16. External module dependencies use %try-module — except modules delivered with the project itself (Qore ex: DataProvider, ConnectionProvider, QUnit, etc.) which use hard %requires
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 17. No filesystem operations (fopen, open, creat, unlink, remove, rename, mkdir, rmdir, stat, chmod) without sandbox checks
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 18. No network operations (connect, bind, socket, getaddrinfo, gethostbyname) without sandbox checks
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 19. If filesystem/network ops exist, verify QoreSandboxManagerHelper usage
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 20. No File::, Dir::, Socket::, HTTPClient:: usage without justification
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 21. All for/while loops that could iterate >100 times have qore_check_cancel() checks
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 22. Uses qore_check_cancel() (NOT deprecated qore_check_io_interrupt())
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 23. Check frequency: every 100 iterations for tight loops, every 10 for expensive iterations
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 24. No blocking operations without cancellation support
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 25. Every action has display_name, short_desc (plain text, <80 chars), desc (markdown)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 26. Every action has options populated via getActionOptionFromFields() — without this, the action shows an empty, unusable form
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 27. Every action has output_type set to a typed data type constant (e.g., MyResponseDataType) — not omitted
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 28. DPAT_API actions: provider has "supports_request": True and implements doRequestImpl()
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 29. DPAT_FIND actions: every option exists in SearchOptions, getRecordTypeImpl() returns *hash<string, AbstractDataField>
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 30. Scheme-based apps (with "scheme" in registerApp): actions use "path" and do NOT use "cls" — having both scheme and cls causes a runtime error
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 31. Single-key hash slices use trailing comma: Fields{"key",} (without trailing comma, Fields{"key"} returns the value, not a hash)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 32. Typed data type classes exist for request and response types — inherit HashDataType, have const Fields hash, call addQoreFields(Fields) in constructor, export public constant at bottom (e.g., public const MyDataType = new MyDataType();)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 33. Request/input types use public Fields (enables ClassName::Fields in action registration)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 34. Response/output types use private Fields
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 35. Each field in data types has display_name, type, and desc (markdown-formatted)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 36. Input fields have example_value where useful (string fields, endpoint URIs, SQL queries, etc.)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 37. Fields with finite allowed values use allowed_values with AllowedValueInfo containing both value and display_name (Title Case, human-readable) — never bare values, never described only in text
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 38. Password/secret fields have "sensitive": True
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 39. groups uses AppGroup enum values from qlib/DataProvider/AppGroup.qc
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 40. App logo stored as separate file, loaded at module level in Priv namespace
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 41. App desc uses markdown: bullet list of capabilities, links to project website, business-language explanation of value
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 42. display_name is user-friendly ("Apache Avro" not "avro")
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 43. short_desc is plain text, under 80 chars, single sentence — no markdown
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 44. desc uses markdown: backticks for code/field refs ( field_name ,  True ,  pdf ), \n\n for paragraphs, -  bullet lists for enumerations, bold for caveats
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 45. Descriptions use plain business language relating to common challenges — not just technical "what" but "why" and "when to use"
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 46. No bare True/False/NOTHING — must be backtick-wrapped in desc
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 47. No bare field/option names in prose — must use backticks
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 48. Long descriptions (>500 chars) use bold section headers and bullet lists
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 49. Factory registration in Qore repo: every factory name registered in qlib/DataProvider/DataProvider.qc → FactoryMap (without this, module loads but doesn't appear in Qorus apps)
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 50. getRecordTypeImpl() signature: must be private *hash<string, AbstractDataField> getRecordTypeImpl(*hash<auto> search_options) — NOT returning *AbstractDataProviderType
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 51. Dependency JARs committed (for JNI modules): JAR files in qlib/*/jar/ may be gitignored — use git add -f to ensure they're tracked, otherwise CI compilation fails
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 52. JAR install rules in CMakeLists.txt for all dependency JARs
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 53. No workarounds: No TODOs, FIXMEs, stubs, or partially-implemented features
     - Pass
     - Uses the existing qualified private directory fixture and approved DIGEST-MD5 backport; no new workaround, suppression or production code change.

   * - 54. Exception safety: C++ uses ReferenceHolder for Qore allocations, std::unique_ptr for C++ allocations, *xsink checked after every fallible operation
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 55. Thread safety: All mutable shared state protected by std::lock_guard<std::mutex> or documented as immutable-after-construction
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 56. Type safety: Strongly-typed code<return(args)> instead of untyped code; static_cast instead of C casts; typed hashdecls for results; enums where appropriate
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 57. Performance: No O(n²) where O(n) is possible; no unnecessary copies; coordinate descent uses incremental residuals not full matrix multiply
     - Pass
     - Five pinned fixture files and the existing full LDAP suite run twice; native inputs are downloaded and checked once per job.

   * - 58. Error handling: All inputs validated (dimensions, empty data, unfitted models); C++ I/O handles EAGAIN/EINTR if applicable
     - Pass
     - Rejects missing fixture files, unsafe pins and missing/wrong-phase Leap backport before installation. Existing fixture tests verify startup EOF/deadline, large output draining, failure cleanup and forced termination.

   * - 59. Documentation: Doxygen @param, @return, @throw on all public methods; @par Example with realistic business scenarios; @note for important caveats
     - Pass
     - Documents opt-in native jobs, unprivileged SASL/StartTLS fixture, complete CLI and compiler coverage, and separate fixture dependencies.

   * - 60. QPP flags: [flags=CONSTANT] on methods that never throw; [flags=RET_VALUE_ONLY] on methods that throw but have no side effects
     - N/A
     - No new C++, Qore module, QPP class, DataProvider, native I/O operation, shared mutable state, JAR or engine loop. The existing source-pinned LDAP fixture retains its tested process/resource lifetime management.

   * - 61. Security: No user-controlled format strings; no buffer overflows; bounds checking on array indices; no credentials in code
     - Pass
     - Pinned HTTPS fixtures and RPMs; 50 native signatures verified with OBS key. Existing runner imports the pinned key before installation and invokes tests as an unprivileged user. No real directory credentials or external directory services used.

   * - 62. Correctness: Algorithms verified against reference implementations; edge cases tested (empty data, single sample, all-zero features)
     - Pass
     - 255 unit methods pass. Six local phases each pass 86 LDAP cases/501 assertions and seven fixture methods, with no warning/error output. All six OBS builds pass the same86cases; actual native installed execution remains required.
