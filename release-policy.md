# Source release policy

A public source release requires confirmed rights to redistribute every included component, appropriate license notices, a reviewed set of source files, a reproducible manifest, clean Git history, and a privacy/secret screening of the real publish tree. Reference tools and vendor runtimes are documented as optional dependencies rather than silently redistributed.

The intended license for original project code is Apache-2.0, subject to the source-rights review. The original documentation included in this preview is Apache-2.0. This does not grant rights in material not included in the repository. The public release gate must remain closed while any rights or privacy question is unresolved.

## Verification boundaries

- Source parsing and synthetic fixtures do not establish Windows, AD, WPF, or provider runtime acceptance.
- No client data, private settings, credentials, actual system inventory, or raw diagnostic captures belong in the repository or its history.
- Destructive or account-changing actions require a separate, reviewed authorization mechanism; no test on a real customer system is implied.
- The first accepted candidate must carry a version, checksum, release notes, known limitations, and an independently reviewable platform test worksheet.
