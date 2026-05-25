# Spec: Foundation Readiness

## Objective

Make the repository ready for agentic engineering implementation sessions by adding the missing contract directory, first contracts, backend/frontend project skeletons, and local verification gates.

## Acceptance Criteria

- `spec-driven-dev/contracts/` exists with Session 0 and Session 1 readiness contracts.
- Backend FastAPI skeleton imports and exposes `/health`.
- Backend has minimal auth and unified error handling infrastructure.
- Frontend Vite + React + Ant Design skeleton builds.
- Local tests verify the readiness path.
- Git repository is initialized.

## Non-Goals

- Implementing ORM domain models.
- Implementing v2.2 business service features.
- Implementing Pipeline, RAG, or SSE.
- Creating Docker deployment files.
