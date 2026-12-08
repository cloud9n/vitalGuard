# VitalGuard Security
## Investor and Startup Overview

**Working document — December 2026**

VitalGuard Security is building an affordable, automation-first security operations platform for small and medium-sized organisations that operate Linux servers but cannot afford a large internal security team.

VitalGuard helps organisations detect suspicious activity, understand what happened, respond safely, and prove that security controls are operating. The product combines lightweight server monitoring, configurable threat detection, human-approved incident response, file-integrity monitoring, reporting, and integrations with established tools such as Wazuh, firewalld, auditd, Telegram, and systemd.

The initial product is designed for AlmaLinux and other Linux environments, with a cross-platform development and testing experience on Windows and Linux.

---

## 1. Executive summary

Small organisations are increasingly dependent on cloud-connected Linux servers, yet many still rely on manual log review, generic antivirus, or occasional external audits. Security events are missed, response is delayed, and evidence is difficult to organise when an incident occurs.

VitalGuard addresses this gap with a focused security automation engine that:

- Continuously monitors authentication activity and critical files.
- Detects patterns such as SSH brute force, root login attempts, file tampering, privileged-group changes, and security-service failures.
- Creates structured, deduplicated security incidents.
- Provides controlled response actions, including temporary IP blocking and service restart workflows.
- Requires human approval before high-impact actions by default.
- Generates operational and audit-ready reports.
- Works alongside Wazuh instead of requiring customers to replace their existing security stack.

The business opportunity is to become the practical security automation layer for organisations that need better protection than basic server administration, but do not yet need or cannot afford a full enterprise SOC platform.

---

## 2. The problem

### The security gap in smaller organisations

Many small and medium-sized organisations run important workloads on Linux servers: websites, payment systems, internal applications, databases, APIs, educational systems, and business operations platforms. Their security teams are often small, shared with IT, or outsourced.

These organisations commonly face five problems:

1. **Too many security signals** — authentication logs, file changes, service failures, firewall events, and vulnerability notifications are difficult to correlate manually.
2. **Slow incident response** — administrators may notice an attack only after a service becomes unavailable or data has been affected.
3. **Unsafe automation** — fully automatic blocking or account disabling can lock out legitimate administrators or cause an outage.
4. **Poor evidence management** — organisations may detect an event but lack a consistent incident record, timeline, evidence trail, or response history.
5. **Cost and complexity** — enterprise SIEM and SOAR products can require expensive licensing, skilled personnel, and substantial deployment effort.

### Why the problem matters

An exposed SSH service can be targeted continuously. A compromised administrator account can affect an entire environment. An unnoticed change to `/etc/passwd`, `/etc/shadow`, SSH configuration, sudo rules, or an application configuration file can indicate unauthorised access or create a new attack path.

The cost of a security incident is not limited to technical recovery. It can include downtime, lost customer trust, regulatory exposure, emergency consulting, ransom or fraud losses, and reputational damage.

VitalGuard is designed to reduce the time between suspicious activity, understanding, and safe action.

---

## 3. The solution

VitalGuard provides a focused security control plane for Linux infrastructure.

### Core workflow

```text
Collect events
     ↓
Normalise and analyse
     ↓
Apply configurable detection rules
     ↓
Create a deduplicated incident
     ↓
Preserve evidence and recommend action
     ↓
Request approval for high-impact actions
     ↓
Execute, record, notify, and report
```

The product is intentionally designed around safe automation. It can detect and recommend quickly while preserving administrator control over actions that could affect availability or access.

### Product promise

VitalGuard aims to give a small organisation:

- Earlier warning of suspicious activity.
- A clear explanation of what happened.
- A repeatable response process.
- Evidence that can be reviewed by management, auditors, customers, or insurers.
- Security automation that does not require an enterprise SOC.

---

## 4. Product features

### 4.1 Authentication and SSH monitoring

VitalGuard monitors configured authentication logs and detects:

- Repeated failed SSH authentication attempts.
- Brute-force patterns from a single source IP.
- Root login attempts.
- Attempts involving unknown users.
- Successful logins following repeated failures.
- Suspicious authentication patterns.

Detection thresholds and time windows are configurable for each environment.

### 4.2 File-integrity monitoring

VitalGuard establishes a trusted SHA-256 baseline for important files, including:

- `/etc/passwd`
- `/etc/shadow`
- `/etc/group`
- `/etc/sudoers`
- `/etc/ssh/sshd_config`
- `/etc/hosts`
- Selected application configuration files and directories

When a file changes, the system records the previous hash, current hash, modification time, detection time, and change status. The trusted baseline is not automatically overwritten after a suspicious modification.

### 4.3 Threat detection engine

The rule-based engine supports configurable rules for:

| Detection | Example response | Default severity |
|---|---|---|
| SSH brute force | Queue temporary IP block for approval | High |
| Root login attempt | Notify administrator and investigate | High |
| Critical file tampering | Preserve evidence and notify | High |
| Privileged-group change | Require review of affected account | Critical |
| Security service failure | Queue controlled restart for approval | High |
| Suspicious listening port | Investigate unexpected exposure | Medium |

Incidents include a unique identifier, timestamp, affected host, category, severity, evidence, recommended response, and current status.

### 4.4 Controlled incident response

The response engine can support:

- Temporary firewalld IP blocks.
- Protection of private, loopback, trusted, and allowlisted addresses.
- Controlled restart of critical services.
- Administrator approval workflows.
- Auditable records of every response action.
- Error capture when a command or external service is unavailable.

The default policy is human approval. VitalGuard is not designed to silently disable a primary administrator account or overwrite a modified security file.

### 4.5 Notifications

Telegram notifications can include:

- Hostname.
- Incident ID.
- Threat category.
- Severity.
- Source IP.
- Detection time.
- Recommended action.
- Response status.

Credentials are read from environment variables. If Telegram is unavailable, monitoring continues and the event remains in local records for later delivery or review.

### 4.6 Reporting and auditability

VitalGuard can generate JSON and human-readable HTML reports covering:

- Total events.
- Events by severity.
- Failed authentication activity.
- Brute-force incidents.
- Critical-file changes.
- Privileged account changes.
- Automated response actions.
- Pending approvals.
- Security-service status.

This creates a useful operational record for management, customer assurance, security reviews, and incident investigations.

### 4.7 Wazuh integration

VitalGuard is intended to work alongside Wazuh. Wazuh can remain the central SIEM while VitalGuard provides focused automation, approval workflows, and operational reporting.

The integration boundary accepts Wazuh alert data and maps it to VitalGuard's neutral event model. The product does not assume an unverified Wazuh API version or replace Wazuh's core detection capabilities.

---

## 5. Technical architecture

### Architecture layers

```text
Collectors
  ├─ Authentication logs
  ├─ Critical-file hashes
  ├─ Wazuh alerts
  ├─ Service state
  └─ System/process signals

        ↓

Event processor and normalised event model

        ↓

Configurable threat detection engine

        ↓

Incident manager and deduplication

        ↓

Response engine ── Notifications ── Reports
        │
        └─ Firewall, account, and service responders
```

### Design principles

- **Least privilege:** run the application with only the permissions required for collection and approved response actions.
- **Safe defaults:** high-impact actions require approval.
- **No secret hardcoding:** credentials are loaded from the environment.
- **Defence in depth:** VitalGuard complements Wazuh, firewalld, auditd, and operating-system controls.
- **Explainability:** every detection includes evidence and a recommended response.
- **Idempotence:** installation and hardening workflows should be repeatable and reviewable.
- **Portability:** the Python engine is testable on Windows and Linux; Linux security integrations are enabled on Linux deployments.

### Current MVP status

The repository currently contains:

- Python core engine.
- Authentication and file-integrity collectors.
- Incident manager and deduplication.
- Approval-gated response engine.
- Firewall and service responders.
- Telegram notifier.
- Wazuh alert parser.
- JSON/HTML report generator.
- AlmaLinux-oriented Bash hardening and deployment scripts.
- Automated unit tests.

Live firewalld, auditd, Wazuh, Telegram, systemd, and root-level deployment testing must be completed in an authorised Linux lab before production release.

---

## 6. Target customers

### Primary customer segments

1. **Small and medium-sized businesses** operating Linux servers without a dedicated SOC.
2. **Managed service providers** that manage Linux infrastructure for multiple customers.
3. **Schools, universities, and non-profit organisations** with limited security budgets.
4. **Healthcare, professional-services, and financial-service providers** that need stronger operational evidence.
5. **Software companies and startups** that need security controls for customer assurance and compliance.
6. **Hosting and infrastructure providers** that want standardised monitoring across customer environments.

### Buyer personas

- IT manager or infrastructure manager.
- Head of security or risk manager.
- Managed service provider owner.
- CTO of a growing technology company.
- Compliance, audit, or operations manager.

### User personas

- Linux system administrator.
- DevOps engineer.
- Security analyst.
- Managed-service support engineer.
- Incident responder.

---

## 7. Value proposition

### For business owners

VitalGuard turns security monitoring into a manageable operating process without requiring a full security team.

### For IT managers

VitalGuard reduces manual log review and provides a consistent way to prioritise and document security events.

### For administrators

VitalGuard helps identify suspicious activity while preserving human control over actions that may affect production access or availability.

### For auditors and customers

VitalGuard produces structured evidence of monitoring, incidents, approvals, and response actions.

### For managed service providers

VitalGuard provides a repeatable security baseline that can be deployed and reported across multiple Linux environments.

---

## 8. Business model

VitalGuard can use a hybrid recurring-revenue model.

### 8.1 Subscription tiers

#### Starter

For small teams and individual server environments.

- Small number of monitored hosts.
- Core authentication and file-integrity monitoring.
- Basic incident records.
- Email or Telegram notifications.
- Monthly reports.

#### Business

For growing organisations.

- More monitored hosts.
- Wazuh integration.
- Approval workflows.
- Scheduled reports.
- Policy templates.
- Role-based access control.
- Priority support.

#### Managed Security / MSP

For service providers and larger customers.

- Multi-tenant management.
- Centralised fleet view.
- Customer-specific policies.
- Delegated approvals.
- API and webhook integration.
- White-label reporting.
- Service-level commitments.

### 8.2 Revenue sources

- Per-host or per-server monthly subscription.
- Annual contracts with discounted pricing.
- Managed-service provider licensing.
- Professional deployment and hardening services.
- Security assessment and configuration review.
- Premium support and incident-response retainers.
- Compliance reporting packages.

### 8.3 Pricing strategy

Pricing should be simple and tied to customer value. The initial model can use a base platform fee plus monitored-host pricing. Enterprise or MSP pricing can be negotiated based on host count, retention, support level, and deployment model.

The company should avoid pricing that makes early-stage customers choose between basic visibility and basic safety. A useful free or low-cost evaluation tier can accelerate adoption, while approval workflows, historical retention, multi-tenancy, and advanced integrations support paid conversion.

---

## 9. Go-to-market strategy

### Phase 1: Founder-led validation

- Deploy the MVP in controlled Linux labs.
- Interview system administrators and MSP operators.
- Validate the highest-value detection and reporting workflows.
- Build demonstration scenarios around SSH brute force, file tampering, and privileged-account changes.
- Recruit design partners from local businesses, technology companies, schools, and hosting providers.

### Phase 2: Pilot deployments

- Offer a limited pilot for a small number of monitored hosts.
- Measure detection usefulness, false positives, response time, and administrator trust.
- Integrate with the customer's existing Wazuh or logging environment.
- Produce before-and-after security posture reports.

### Phase 3: Channel growth

- Partner with Linux consultants and managed service providers.
- Provide deployment playbooks and repeatable onboarding.
- Build partner dashboards and multi-tenant reporting.
- Use customer case studies to support sales.

### Phase 4: Product-led expansion

- Add a self-service deployment experience.
- Offer configuration assessment before activation.
- Provide a free evaluation with limited host count.
- Expand into vulnerability, cloud, container, and compliance workflows only after the core product is reliable.

### Initial sales message

> “VitalGuard gives your team practical security monitoring and safe incident response for Linux servers, without the cost and complexity of building a full SOC.”

---

## 10. Competitive positioning

VitalGuard is positioned between basic server administration tools and complex enterprise security operations platforms.

| Alternative | Strength | Gap VitalGuard addresses |
|---|---|---|
| Manual administration | Low cost and familiar | Slow, inconsistent, difficult to audit |
| Basic firewall or fail2ban setup | Useful tactical protection | Limited incident context and reporting |
| Wazuh alone | Strong SIEM and endpoint capabilities | Requires configuration, analysis, and response workflows |
| Enterprise SIEM/SOAR | Broad functionality | Cost, complexity, and specialist staffing requirements |
| Managed SOC | Access to expertise | Recurring cost and less direct control |
| VitalGuard | Focused, approval-gated Linux automation | Must continue expanding integrations and scale |

VitalGuard should not compete by claiming to replace every security product. Its strongest position is as an accessible automation and response layer for customers that need practical outcomes from their existing Linux and Wazuh investments.

---

## 11. Differentiation and defensibility

Potential sources of defensibility include:

- A specialised library of Linux security detection and response workflows.
- Safe approval patterns that reduce the risk of destructive automation.
- Deployment templates for constrained IT teams and MSPs.
- Operational data that improves detection thresholds and reduces false positives.
- Integrations with Wazuh and common Linux administration workflows.
- Customer-specific policy libraries and response playbooks.
- Multi-tenant workflows for service providers.
- Trust created through transparent evidence, audit logs, and explainable decisions.

The long-term moat should come from workflow quality, deployment simplicity, customer-specific security knowledge, and operational trust—not from obscurity or a single detection rule.

---

## 12. Product roadmap

### Phase 0 — Functional MVP

- Core event model.
- Authentication monitoring.
- File-integrity monitoring.
- Rule-based detections.
- Incident records.
- Approval-gated response engine.
- Telegram notifications.
- JSON and HTML reports.
- Initial Wazuh adapter.
- Unit tests and deployment documentation.

### Phase 1 — Production hardening

- Native journald collector.
- Native auditd event collector.
- Reliable process and listening-port monitoring.
- Privileged-account and group-change monitoring.
- Durable notification queue.
- Response-action expiry and rollback.
- Structured configuration validation.
- Role-based administrator approvals.
- Signed or tamper-evident logs.
- Integration testing on AlmaLinux 9.

### Phase 2 — Hosted operations platform

- Central management console.
- Secure agent registration.
- Multi-tenant organisation model.
- Fleet health and policy management.
- Searchable incident timeline.
- Webhook and API integrations.
- Email, Microsoft Teams, Slack, and ticketing integrations.
- Customer and auditor report sharing.

### Phase 3 — Broader security coverage

- Vulnerability and patch posture.
- Container and Kubernetes monitoring.
- Cloud identity and security events.
- Secret exposure checks.
- Configuration drift detection.
- Compliance policy packs.
- Behavioural analytics informed by customer-approved data.

---

## 13. Security, privacy, and trust model

Security products must be trustworthy themselves. VitalGuard should adopt the following controls as it moves toward production:

- Encrypt data in transit and at rest.
- Minimise collected log data and define retention periods.
- Never collect or store passwords, private keys, or bot tokens.
- Use environment-based secret management in development and a managed secret store in production.
- Separate customer tenants and access permissions.
- Record administrator approvals and response actions.
- Protect logs with restricted permissions and tamper-evident storage.
- Support customer-controlled deployment where data sovereignty is important.
- Publish responsible disclosure and vulnerability-response procedures.
- Conduct dependency, code, and infrastructure security reviews.
- Test fail-safe behaviour when a collector, notification provider, or external service is unavailable.

Potential compliance paths include controls aligned with ISO 27001, SOC 2, CIS benchmarks, and customer-specific security questionnaires. VitalGuard should not claim certification until an independent assessment is complete.

---

## 14. Business and product metrics

### Product metrics

- Mean time to detect suspicious activity.
- Mean time from detection to approved response.
- Percentage of incidents with complete evidence.
- False-positive rate by detection rule.
- Number of monitored hosts online.
- Collector health and event-processing latency.
- Notification delivery success rate.
- Percentage of response actions requiring manual intervention.

### Business metrics

- Monthly recurring revenue.
- Annual recurring revenue.
- Number of paying organisations.
- Average revenue per organisation.
- Customer acquisition cost.
- Gross retention and net revenue retention.
- Trial-to-paid conversion.
- Deployment time per customer.
- Support cost per monitored host.
- MSP partner-generated revenue.

### Suggested early success targets

Before broad commercial launch, the company should demonstrate:

- Reliable operation across representative AlmaLinux environments.
- Low false-positive rates for the initial detection set.
- A repeatable deployment process.
- Clear reduction in time spent reviewing authentication and integrity events.
- At least several design partners using the product in authorised environments.
- Evidence that customers will pay for monitoring, reporting, and response workflows.

---

## 15. Funding use and investment plan

An initial pre-seed or seed round could be allocated across four priorities:

### Product and engineering

- Production-grade Linux agent and central platform.
- Reliable event queue and data storage.
- Web console and multi-tenant architecture.
- Integrations with Wazuh, ticketing, identity, and notification systems.

### Security and assurance

- Independent code and infrastructure review.
- Penetration testing in authorised environments.
- Secure development lifecycle.
- Dependency and supply-chain controls.
- Compliance readiness.

### Customer validation and sales

- Design-partner deployments.
- MSP partnerships.
- Demonstration environments.
- Technical content and case studies.
- Customer onboarding and support.

### Operations

- Cloud infrastructure and observability.
- Documentation and training.
- Legal, privacy, insurance, and company administration.

The amount raised should be tied to measurable milestones: production readiness, number of design partners, paying customers, monitored hosts, retention, and validated willingness to pay.

---

## 16. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| False positives create alert fatigue | Customers ignore important events | Tune rules, provide evidence, measure false positives, and add suppression policies |
| Automatic response causes an outage | Loss of access or availability | Human approval by default, allowlists, validation, rollback, and narrow permissions |
| Customers already use Wazuh or another SIEM | Difficult buying decision | Integrate with existing tools and focus on response and operations |
| Linux environment diversity | Deployment friction | Supported-platform matrix, health checks, adapters, and tested playbooks |
| Sensitive security data | Privacy and trust concerns | Data minimisation, encryption, retention controls, and customer-controlled deployment |
| Large vendors enter the segment | Pricing and distribution pressure | Focus on underserved SMB/MSP workflows and deployment simplicity |
| Limited security staffing at customers | Slow onboarding | Managed deployment, templates, partners, and guided setup |
| Incomplete production integrations | Product reliability risk | Maintain a clear tested-versus-planned feature matrix and staged releases |

---

## 17. Team requirements

A strong early team should combine:

- Linux and infrastructure security expertise.
- Python/backend engineering.
- Detection engineering and incident response.
- Product design for administrator workflows.
- B2B sales or managed-service partnerships.
- Compliance and customer assurance experience.

If the founding team is small, early hiring or advisory support should prioritise production security engineering and customer discovery.

---

## 18. Investor diligence checklist

Investors evaluating VitalGuard should request evidence for:

- Working demonstrations in an authorised Linux lab.
- Test results and coverage.
- Deployment time and failure recovery.
- Detection precision and false-positive measurements.
- Customer interviews and design-partner commitments.
- Pricing experiments and willingness-to-pay evidence.
- Security architecture and data-flow diagrams.
- Dependency and supply-chain review.
- Roadmap assumptions and hiring plan.
- Competitive win/loss analysis.

The company should be transparent about what is implemented, what is integrated, and what remains a roadmap item. In cybersecurity, credibility is a product feature.

---

## 19. Closing investment thesis

VitalGuard is addressing a practical and persistent problem: organisations need stronger Linux security operations, but many cannot justify or operate a large enterprise SOC platform.

The opportunity is to make security monitoring and incident response more accessible, understandable, and safe. By combining focused Linux detection, approval-gated automation, evidence preservation, and integration with existing tools, VitalGuard can become a trusted operational layer for small businesses, technology companies, and managed service providers.

The next value-creation step is not to claim universal coverage. It is to validate the product in real authorised Linux environments, prove measurable time savings and incident-response improvements, establish repeatable deployment, and convert design partners into recurring customers.

**VitalGuard's vision:** make effective security operations practical for every organisation that depends on Linux infrastructure.
