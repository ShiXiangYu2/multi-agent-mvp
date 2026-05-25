# AGENTS.md

This file is the main guidance entry for coding agents working in this repository.

## Project Direction

The current product mainline is:

**中小微企业服务协同 AI SaaS**

It is an AI-assisted operations workspace for business-service companies that serve SMBs. The first customer is the internal delivery team; the external packaging is "AI 外部行政 + 财务部" for SMB clients and partners.

This is not a generic Agent Builder as an external product. Agent / Hermes / Pipeline / RAG are internal execution infrastructure.

## Current Product Scope

Current mainline documents:

- Spec / PRD: [v2.2-business-service-ai-saas.md](spec-driven-dev/specs/v2.2-business-service-ai-saas.md)
- Plan: [v2.2-business-service-ai-saas-plan.md](spec-driven-dev/plans/v2.2-business-service-ai-saas-plan.md)
- Tasks: [v2.2-business-service-ai-saas-tasks.md](spec-driven-dev/tasks/v2.2-business-service-ai-saas-tasks.md)
- Index: [INDEX.md](spec-driven-dev/INDEX.md)
- Constitution: [CONSTITUTION.md](spec-driven-dev/CONSTITUTION.md)

MVP modules:

- Customer company profile
- Service order center
- AI material checklist and pre-review
- AI business-service knowledge assistant

Priority service lines for MVP:

- 工商注册
- 代理记账报税

Other service lines should exist as configurable service catalog entries first:

- 资质许可证办理
- 知识产权与法律咨询
- 企业变更与注销

## AI Boundaries

AI can:

- Generate material checklists
- Classify, summarize, and extract customer/service information
- Identify missing, expired, or format-abnormal materials
- Draft customer follow-up messages and monthly report explanations
- Answer SOP, policy, material, and pricing questions using RAG

Human confirmation is required for:

- Tax conclusions and tax filings
- Legal opinions
- Payments, refunds, and fee commitments
- Government/platform final submissions
- External promises about approval result or processing time

MVP must not implement fully automated bookkeeping, tax filing, license submission, or legal advice.

## Spec-Driven Development

This project follows SDD:

```text
CONSTITUTION.md
  -> specs/*.md
  -> plans/*.md
  -> tasks/*.md
  -> audits/*.md
```

Rules:

- Do not modify [CONSTITUTION.md](spec-driven-dev/CONSTITUTION.md) unless the user explicitly asks and approves the change.
- Do not write implementation code without a relevant Spec, Plan, and Tasks.
- Every development session must have a `TASK_CONTRACT` under `spec-driven-dev/contracts/`.
- On session end, update [AUDIT-TRACKER.md](spec-driven-dev/audits/AUDIT-TRACKER.md) and [blockers.md](spec-driven-dev/blockers.md) if needed.
- If context is compacted, reload the current contract, [blockers.md](spec-driven-dev/blockers.md), and the relevant tasks file before continuing.

## Development Order

Recommended order:

1. Update/confirm v2.2 PRD and prototype.
2. Run Sprint 1 Foundation sessions for platform infrastructure.
3. Implement v2.2 business-service domain models.
4. Implement customer company, service catalog, service order, and material APIs.
5. Implement AI material pre-review and business-service knowledge assistant.
6. Implement internal workbench first.
7. Add customer portal, report center, reminders, and partner billing extension.

Do not prioritize external customer portal before internal workbench workflows are usable.

## Session Startup

For any implementation session:

1. Read [CONSTITUTION.md](spec-driven-dev/CONSTITUTION.md).
2. Read [blockers.md](spec-driven-dev/blockers.md).
3. Read the relevant Spec, Plan, and Tasks.
4. Create or reload the session contract from `.harness/templates/TASK_CONTRACT.template.md`.
5. Implement only the contract scope.
6. Run verification commands.
7. Update audit/blocker files before ending.

For v2.2 business work, load:

- [v2.2-business-service-ai-saas.md](spec-driven-dev/specs/v2.2-business-service-ai-saas.md)
- [v2.2-business-service-ai-saas-plan.md](spec-driven-dev/plans/v2.2-business-service-ai-saas-plan.md)
- [v2.2-business-service-ai-saas-tasks.md](spec-driven-dev/tasks/v2.2-business-service-ai-saas-tasks.md)

For foundation/platform work, load:

- [v2.0-foundation.md](spec-driven-dev/specs/v2.0-foundation.md)
- [v2.0-ui-ux-design.md](spec-driven-dev/specs/v2.0-ui-ux-design.md)
- [v2.0-foundation-plan.md](spec-driven-dev/plans/v2.0-foundation-plan.md)
- [v2.0-foundation-tasks.md](spec-driven-dev/tasks/v2.0-foundation-tasks.md)

## Architecture Baseline

```text
Frontend (React 18 + Ant Design 5)
  -> Management API (FastAPI)
  -> Runtime Orchestration (Hermes Agent, Agent Pool, Pipeline, EventBus)
  -> Storage (SQLite + Chroma + BM25)
```

Key constraints:

- REST APIs use `/api/v1/...`.
- FastAPI routes use async + Pydantic v2 + `response_model`.
- Errors use `{"error": {"code": "...", "message": "...", "detail": "..."}}`.
- SSE uses POST + `fetch + ReadableStream`.
- Pipeline includes RateLimit, InputFilter, IntentRouter, RAGRetrieval, AgentExecute, OutputFilter, CitationInject, AuditLog, Respond.
- RAG uses Chroma + BM25 + RRF.
- All key AI outputs must be auditable.

Full architecture remains in [architecture-design.md](spec-driven-dev/design/architecture-design.md).

## Coding Standards

Authoritative rules:

- [.harness/rules/工程结构.md](.harness/rules/工程结构.md)
- [.harness/rules/开发流程.md](.harness/rules/开发流程.md)
- [.harness/rules/编码规范.md](.harness/rules/编码规范.md)

Quick rules:

- All public functions need type annotations and docstrings.
- Price fields use `int` cents, not `float` or `Decimal`.
- Time fields use UTC `datetime`.
- No bare `raise Exception`.
- No `except Exception: pass`.
- No `TODO`, `FIXME`, hardcoded secrets, or `print()`.
- Controller code must not contain business logic.
- Service/domain code must not directly perform HTTP or DB operations unless the local architecture explicitly allows it.

## Frontend Standards

- React 18 + TypeScript strict + Vite.
- Ant Design 5.
- Table row height: 44px.
- Search debounce: 300ms.
- Delete uses `Modal.confirm`.
- Empty states use Ant Design `Empty` with a clear CTA.
- Loading states use Skeleton, Spin, Progress, or a task-specific AI thinking state.
- Design tokens: primary `#2563EB`, accent `#F97316`, success `#10B981`, warning `#F59E0B`, error `#DC2626`.

For new v2.2 UI, prioritize operational density and scanability over marketing-style layout.

## Historical Documents

Files under [old/](old/) are historical references only. Do not use them as the current execution mainline.

The old v2.1 finance SaaS direction has been replaced by v2.2 business-service SaaS. Finance/bookkeeping remains a core service line, not the whole product scope.
