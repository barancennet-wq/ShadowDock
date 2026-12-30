# ShadowDock

**Windows infrastructure diagnostics and administration, with review before change.**

ShadowDock brings common endpoint, directory, networking, storage, and application-stack workflows into one Windows PowerShell desktop interface. The project is intended for administrators working on systems they are authorized to support.

> Development snapshot. A source publication is being prepared; this repository does not yet contain a redistributable installer or a platform-accepted release. Do not use this preview on production systems.

## Project status

| Area | Development scope |
| --- | --- |
| Endpoint operations | Process, service, event, file and local-account inventory; guarded actions where implemented |
| Directory | AD identity, group, OU, replication, DNS, GPO and PKI evidence; independent target verification |
| Server roles | IIS, SQL, Citrix and infrastructure diagnostics |
| Networking and storage | Selected-device observations and bounded local evidence |
| Evidence and safety | Reviewable summaries; explicit scope; separate authorization for changes |

Features in development are not a claim of runtime availability, complete coverage, or security certification. Windows PowerShell 5.1/WPF and representative lab acceptance are still pending. Offline source checks cannot replace them.

## Design

```mermaid
flowchart LR
    UI[Windows desktop interface] --> Selection[Explicit target and scope]
    Selection --> Review[Read-only observation and preview]
    Review --> Evidence[Bounded local evidence]
    Review --> Approval[Separate action approval]
    Approval --> Provider[Supported provider interface]
    Provider --> Verification[Same-target readback]
```

The intended default is observation. Configuration changes require separate authorization; a preview is not permission. Distributable evidence should omit client data, credentials and raw machine identifiers.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). We welcome focused issue reports and small, reviewable changes backed by synthetic fixtures. A proposed source release must pass the privacy, license/provenance and build review described in [release-policy.md](release-policy.md).

**Maintainer:** Baran Cennet. Original files in this documentation preview are available under the [Apache-2.0 license](LICENSE). No affiliation with third-party product vendors is implied. Third-party software, modules and protocols retain their own terms; they are not included unless redistribution rights are clear.

### Deutsch

ShadowDock ist ein Windows-Werkzeug für Infrastrukturdiagnose und kontrollierte Administration. Die Veröffentlichung des Quellcodes wird vorbereitet. Noch keine Windows-Abnahme; nur für ausdrücklich autorisierte Systeme.

### Türkçe

ShadowDock, Windows altyapı teşhisi ve kontrollü yönetim için geliştirilen bir araçtır. Açık kaynak yayını hazırlanıyor; Windows kabulü henüz yapılmadı. Yalnızca açıkça yetkilendirilmiş sistemlerde kullanılmalıdır.
