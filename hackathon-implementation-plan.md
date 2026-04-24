# Crew Disruption Management Agent Implementation Plan

## 1. Context
- Requestor: Hackathon project team
- Date: 2026-04-24
- Work type: Feature + Architecture (new system build)
- Related docs/issues: CLAUDE.md (source of truth for this plan)

## 2. Problem Statement
- Airline crew planners need a fast, consistent way to resolve disruption events (delay/cancellation) for SQ-series flights.
- Manual handling is slow, error-prone, and can miss regulatory constraints (duty time, rest, qualification, visa, base/location).
- A modular tool-based system is needed to: ingest disruption input, analyze crew legality, propose feasible swaps/delay options, estimate operational cost, and produce a planner-readable report.

Why now:
- Hackathon delivery requires an end-to-end demonstrable solution with realistic constraints, mock data, and clear API behavior.

## 3. Goals And Success Criteria
- Goal 1: Implement 6 independent tools exactly as specified in CLAUDE.md.
- Goal 2: Expose all required API endpoints with stable request/response contracts.
- Goal 3: Produce deterministic, regulator-aware reassignment options and cost breakdowns.
- Goal 4: Generate a clear final planner report from tool outputs.

Measurable outcomes:
- `POST /disruption/analyze` completes full flow for valid input (example: SQ123 delay +3h).
- Each tool has passing pytest coverage under `tests/test_tool*.py`.
- Tool outputs include required fields and schema consistency (including zero-valued cost components).
- Validation identifies HIGH/MEDIUM/LOW risk according to rules in CLAUDE.md.
- Reassignment generator excludes infeasible options and includes only compliant/feasible options.

## 4. Scope
### In Scope
- FastAPI app with all listed endpoints.
- Python 3.11 implementation using Pydantic v2 models.
- JSON-backed mock data loading from `data/`.
- Six tools:
  - Tool 1 `get_flight_info`
  - Tool 2 `get_crew_roster`
  - Tool 3 `get_available_crew`
  - Tool 4 `validate_constraints`
  - Tool 5 `calculate_cost`
  - Tool 6 `generate_reassignment_options`
- End-to-end disruption analysis orchestration.
- LLM-based final output generation (Anthropic model in CLAUDE.md).
- Test suite for tool behavior and edge cases.

### Out Of Scope
- Natural language disruption parsing.
- Real-time roster integration.
- Multi-flight cascading disruptions.
- Crew preference/seniority bidding.
- Union-rule variations.
- Live airport slot/feed integration.

## 5. Current State Summary
Relevant systems/files/services:
- Current workspace currently contains spec and mock JSON-like files.
- CLAUDE.md defines target architecture, data conventions, API endpoints, tool behavior, and project layout.

Technical constraints:
- Times are HH:MM local strings; internal logic should use minutes-from-midnight for comparisons.
- Aircraft/visa/base/location constraints must be enforced exactly per rules.
- Cost currency fixed to SGD.
- Hackathon scope with static/mock data.

Known pain points:
- Time calculations around midnight can be error-prone if not normalized.
- Inconsistent field naming across data files can break tools.
- Missing fallback behavior for infeasible staffing can produce unclear planner guidance.

## 6. Proposed Approach
High-level approach:
1. Establish project skeleton and models.
2. Implement tools independently with strict I/O contracts.
3. Build orchestrator for `/disruption/analyze`.
4. Add deterministic option generation and costing.
5. Add report generator and API responses.
6. Add tests and validate all paths.

Key design/technical decisions:
- Keep each tool pure and independently testable.
- Normalize time to integer minutes for all validations and availability checks.
- Use explicit custom errors (e.g., `FlightNotFoundError`) mapped to API-level HTTP errors.
- Preserve all cost keys in responses even when values are zero.
- Exclude infeasible options from final output as required.

Data/API/schema impacts:
- Create Pydantic models in `models/disruption.py`, `models/crew.py`, `models/option.py`.
- Add API contracts for each endpoint listed in CLAUDE.md.
- Implement data adapters for:
  - `data/flights.json`
  - `data/rosters.json`
  - `data/standby_crew.json`

## 7. Alternatives Considered
- Option A: Monolithic single-function analyzer.
  - Rejected: violates explicit 6-tool separation; poor testability.
- Option B: Build all rules in API layer with minimal tool modules.
  - Rejected: mixes orchestration and domain logic, harder to validate.
- Option C (selected): Modular tool architecture + orchestrator.
  - Selected because it matches spec exactly, improves isolation, testing, and demo clarity.

## 8. Work Breakdown And Milestones
1. Milestone 1: Foundation and data contracts
- Create folder structure and boilerplate files.
- Define Pydantic models.
- Implement shared utilities (time parsing, country extraction, safe JSON loading).
- Acceptance gate: models validate sample payloads from CLAUDE.md.

2. Milestone 2: Core tools (1-4)
- Tool 1 flight lookup + error handling.
- Tool 2 roster retrieval keyed by flight number.
- Tool 3 standby filtering pipeline in specified order.
- Tool 4 full compliance validation with violation aggregation and risk classification.
- Acceptance gate: unit tests for happy path + rule failures pass.

3. Milestone 3: Decision tools (5-6)
- Tool 5 cost engine with all cost components.
- Tool 6 option generation (targeted, expanded, full replacement, further delay if feasible).
- Exclude infeasible options; annotate compliance status.
- Acceptance gate: deterministic options and costs for sample scenario.

4. Milestone 4: API and orchestration
- Implement endpoint layer in `main.py`.
- Implement `/disruption/analyze` orchestration sequence: tools -> options -> final report.
- Wire LLM report generation in `agent/output_generator.py`.
- Acceptance gate: API integration tests pass.

5. Milestone 5: Quality hardening and demo readiness
- Add regression tests and edge-case fixtures.
- Validate docs in `/docs` and provide runnable demo flow.
- Final bug-fix pass for data validation and error messages.
- Acceptance gate: all tests green; demo scenario output matches expected format.

## 9. Dependencies
Internal:
- Python 3.11 runtime.
- FastAPI + Pydantic v2 + pytest.
- Local mock data files.

External:
- Anthropic API key for final report generation path.

Approvals required:
- Hackathon team alignment on assumed fields where source JSON naming differs from spec.
- Approval for fallback behavior when LLM API is unavailable (recommended deterministic text fallback).

## 10. Risk Register
| Risk | Likelihood | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|
| Time parsing/overnight logic causes false legality results | Medium | High | Centralize time utilities; add boundary tests around midnight | Backend DRI |
| Standby filtering order implemented incorrectly | Medium | High | Encode filtering as explicit sequential pipeline + tests for each stage | Tool 3 owner |
| Inconsistent mock data schema vs expected keys | High | Medium | Add schema validation and adapter layer per file | Data/model owner |
| Cost miscalculation due to trigger conditions | Medium | High | Table-driven tests for each component and trigger threshold | Tool 5 owner |
| Infeasible options silently returned | Low | High | Explicit infeasibility checks + exclusion assertions in tests | Tool 6 owner |
| LLM dependency unavailable during demo | Medium | Medium | Provide non-LLM fallback formatter for planner report | API/agent owner |

## 11. Testing And Validation Strategy
Unit:
- One test module per tool validating all listed rules and edge cases.
- Time conversion utility tests (including edge values).

Integration:
- End-to-end test for `/disruption/analyze` with sample disruption event.
- Endpoint contract tests for all tool endpoints.

Performance/security/regression checks:
- Lightweight latency checks for tool chain on mock data (target: interactive response suitable for demo).
- Input validation tests for malformed payloads.
- Regression snapshots for final planner output format.

Failure mode validation:
- Unknown flight returns controlled error.
- Missing roster or standby data returns deterministic, user-safe response.
- No feasible replacements handled without crash.
- LLM/report generation failure handled with fallback report.

## 12. Rollout And Rollback
Rollout strategy:
- Phase 1: Implement tool endpoints and local validation.
- Phase 2: Enable full `/disruption/analyze` orchestration.
- Phase 3: Enable LLM-powered report generation.

Feature flags/canary:
- Use an environment flag to switch report mode: `LLM_REPORT_ENABLED=true/false`.

Monitoring/alerting:
- Log per-tool execution summary, rule violations, selected option IDs, and timing.
- Track analysis failure rates and fallback usage.

Rollback steps:
1. Disable LLM report mode via env flag.
2. Revert to deterministic report formatter.
3. If needed, temporarily disable `/disruption/analyze` while keeping individual tool endpoints active.

## 13. Timeline And Ownership
Target dates (suggested for hackathon sprint):
- Day 1: Milestone 1
- Day 2: Milestone 2
- Day 3: Milestone 3
- Day 4: Milestone 4
- Day 5: Milestone 5 + demo prep

Owners/DRI:
- Overall DRI: TBD
- Tool owners: TBD per tool (1 through 6)
- API/orchestrator owner: TBD
- Test/QA owner: TBD

Communication plan:
- Daily stand-up with milestone status.
- End-of-day test status and blocker update.
- Final review before demo.

## 14. Open Questions
- Should cancellation disruptions use a different option strategy than delays in v1, or share the same pipeline?
- How should destination country code be derived from route when route formatting varies?
- What exact required-role manifest per flight is assumed for role-match validation?
- Should we persist option decision history for audit, or only return response payload?
- Is airport-slot availability for Option 4 represented in mock data, or should it default to feasible/unavailable?

## 15. Decision Log
- [2026-04-24] Decision: Use CLAUDE.md as sole source of truth for initial implementation plan. | Reason: User instruction for current planning phase. | Owner: Planning agent
- [2026-04-24] Decision: Build modular 6-tool architecture with deterministic tests first, then LLM report integration. | Reason: Reduces integration risk and aligns with specification. | Owner: Planning agent
