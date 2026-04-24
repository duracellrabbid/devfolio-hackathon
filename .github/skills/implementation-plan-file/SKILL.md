---
name: implementation-plan-file
description: 'Create a structured implementation plan file for new features, refactors, package upgrades, design changes, architecture decisions, and infrastructure work. Use when planning before coding, estimating scope, reducing delivery risk, or aligning stakeholders.'
argument-hint: 'What is being planned (feature/refactor/upgrade/design/architecture/infrastructure)?'
user-invocable: true
disable-model-invocation: false
---

# Implementation Plan File

## Outcome
Produce a complete implementation plan document that is execution-ready, reviewable, and traceable to requirements and risks.

## When To Use
- New feature implementation
- Refactoring existing code
- Package or dependency upgrades
- Product or technical design changes
- Architecture-level decisions
- Infrastructure and environment changes

## Inputs To Gather
- Goal and scope (what is in/out)
- Constraints (timeline, budget, compliance, uptime, compatibility)
- Current state (relevant files, systems, dependencies)
- Success criteria (functional and non-functional)
- Rollout and rollback expectations

If required inputs are missing, ask focused follow-up questions before writing the final plan.

## Procedure
1. Classify the work type.
2. Create a new plan file path:
   - Preferred: `docs/plans/YYYY-MM-DD-<slug>-implementation-plan.md`
   - Fallback: `implementation-plan-<slug>.md` at workspace root if `docs/plans` is not desired.
3. Use the template at [./assets/implementation-plan-template.md](./assets/implementation-plan-template.md).
4. Fill all sections with concrete, testable statements.
5. Add branch-specific sections based on work type:
   - Feature: user flows, acceptance criteria, telemetry changes.
   - Refactor: behavior parity checks, migration strategy, blast radius.
   - Upgrade: version delta, breaking changes, compatibility matrix.
   - Design: alternatives considered and rationale.
   - Architecture: ADR summary, cross-system impacts, trade-offs.
   - Infrastructure: capacity, security, IaC changes, runbooks.
6. Define phased rollout:
   - Phase plan, feature flags, canary or staged release, observability gates.
7. Define verification and completion checks:
   - Test plan, quality gates, performance/security checks, rollback drill.
8. Perform a final quality pass against the checklist below.

## Decision Rules
- If risk is high and uncertainty is high, propose spike tasks before full implementation.
- If change crosses service boundaries, require explicit interface contracts and compatibility strategy.
- If upgrade has breaking changes, require a migration/rollback section and owner sign-off.
- If infrastructure changes affect availability, require SLO impact analysis and incident playbook updates.

## Quality Checklist
A plan is complete only when all are true:
- Scope and non-goals are explicit.
- Assumptions and open questions are listed.
- Work breakdown has sequence and ownership.
- Risks include likelihood, impact, and mitigation.
- Test and validation strategy covers happy path and failure modes.
- Rollout and rollback are actionable.
- Dependencies and external approvals are identified.
- Success metrics are measurable.

## Output Contract
The generated plan file must include:
- Title and context
- Problem statement and goals
- Scope and non-goals
- Current state summary
- Proposed approach and alternatives
- Work breakdown with milestones
- Risk register
- Testing and validation strategy
- Rollout, monitoring, and rollback plan
- Timeline, owners, and decision log
- Open questions

## Example Prompts
- Create an implementation plan for adding disruption severity scoring to the API.
- Create a refactor implementation plan for splitting cost logic into isolated modules.
- Create an upgrade plan for FastAPI and Pydantic with compatibility checks.
- Create an infrastructure plan for adding staging and blue-green deployment.
