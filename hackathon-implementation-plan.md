# Crew Disruption Management Agent Implementation Plan (Hackathon + Streamlit)

## 1. Context
- Requestor: Hackathon project team
- Date: 2026-04-24
- Work type: Feature + Architecture (rapid implementation)
- Source of truth: CLAUDE.md + current team directions in workspace

## 2. Problem Statement
- Deliver an end-to-end disruption management prototype quickly for demo use.
- Keep backend tools modular while adding a usable frontend for planners.
- Use existing mock files to drive schedule and assigned crew logic.

Why now:
- Hackathon delivery requires a visible, interactive planner UI in addition to backend tool implementation.

## 3. Goals And Success Criteria
- Goal 1: Implement backend tool flow with modular tool files.
- Goal 2: Use these active mock data sources for Tool 1 and Tool 2:
  - `data/Crew Schedule SIN-BKK 1 week updated.json`
  - `data/Standby Crew SIN.json`
- Goal 3: Add Streamlit frontend for rapid demo interaction.
- Goal 4: Keep implementation lightweight (manual validation over mandatory test suite).
- Goal 5: Deliver a polished disruption dashboard UX suitable for live demo review.

Measurable outcomes:
- Planner can input a flight number in Streamlit and view schedule + assigned crew context.
- Backend can return schedule + assigned crew context via FastAPI for disruption input.
- Project can run with one cross-platform command using a launcher script.
- Frontend and backend structures are clearly separated and easy to extend.
- Dashboard presents analysis in a clear operator workflow: context -> compliance -> candidates -> options -> recommendation.

## 4. Scope
### In Scope
- FastAPI backend scaffold and tool modules.
- Streamlit frontend scaffold for disruption input and output display.
- Integration-ready project structure for backend + frontend.
- Manual smoke-check validation flows.
- Dashboard cleanup pass (layout, hierarchy, readability, and demo-flow ergonomics).

### Out Of Scope
- Mandatory automated test suite in this hackathon phase.
- Production-grade deployment, auth, and full observability.
- Real-time integrations outside mock data.

## 5. Current State Summary
- Backend scaffolding exists (`main.py`, `tools/`, `models/`, `utils/`, `agent/`).
- Data sources for Tool 1/2 are already present in `data/`.
- `frontend/` now includes `streamlit_app.py` and frontend run notes.
- Existing implementation plan needed consolidation and frontend inclusion.

Technical constraints:
- Fast implementation speed prioritized.
- Local run on Python virtual environment.
- Minimal dependencies preferred.

## 6. Proposed Approach
High-level approach:
1. Keep modular backend tools and current API scaffold.
2. Add Streamlit app in `frontend/` for planner workflow.
3. Add lightweight backend API client logic inside Streamlit app.
4. Standardize run instructions for local demo with a cross-platform launcher script.

Key design decisions:
- Streamlit chosen for speed and simple UX iteration.
- Frontend reads backend output and renders sections for schedule/crew/options.
- Keep deterministic fallback messaging in backend during phased implementation.

Data/API/schema impacts:
- Tool 1: `get_flight_schedule(flight_no)` sourced from weekly schedule file.
- Tool 2: `get_assigned_crew(flight_no)` sourced from weekly schedule + standby file.
- Frontend payload schema mirrors `DisruptionEvent` model.
- API endpoints now exposed for Milestone 2:
  - `GET /flights/{flight_no}`
  - `GET /assigned-crew/{flight_no}`
  - `POST /disruption/analyze` (returns disruption input + revised schedule + assigned crew)

## 7. Alternatives Considered
- Option A: Keep only backend API with no UI.
  - Rejected: weaker hackathon demo value.
- Option B: Build custom HTML/JS frontend.
  - Rejected: slower iteration and more boilerplate.
- Option C (selected): Streamlit frontend + FastAPI backend.
  - Selected for speed, clarity, and lower implementation overhead.

## 8. Work Breakdown And Milestones
1. Milestone 1: Backend scaffold baseline
- Models, utilities, tool stubs, API health/disruption endpoint.

2. Milestone 2: Tool 1 and Tool 2 data wiring
- Implement schedule and assigned crew retrieval from selected mock JSON files.
- Add normalized supporting mock data for upcoming Tool 3-6 implementation (`flights.json`, `rosters.json`, `standby_crew.json`, `constraints.json`, `cost_rules.json`).
- Status: Completed.

3. Milestone 3: Streamlit frontend scaffold (new)
- Create Streamlit app layout with disruption form.
- Add API call helper and response rendering sections.
- Status: Completed.

4. Milestone 4: Core decision tools and UI display
- Implement remaining tools and show option/cost output in frontend.
- Status: Completed.

5. Milestone 5: End-to-end demo polish
- Improve frontend flow, error messaging, and scenario walkthrough.
- Redesign Streamlit output as a proper disruption operations dashboard:
  - Top summary band (flight, delay, status, key risk)
  - Compliance overview (high/medium/low counts + crew-level detail)
  - Standby candidate section grouped by role
  - Reassignment options comparison section with cost/risk/delay side-by-side
  - Suggested best option card with rationale
- Add visual guardrails for demo:
  - Clear empty/error/loading states
  - Consistent labels and units (minutes, SGD)
  - Deterministic ordering of options and records
- Acceptance criteria:
  - A reviewer can understand recommended action within 30 seconds
  - All Milestone 4 data appears in dashboard without raw-only JSON dependence
  - Dashboard remains usable on common laptop resolutions
- Status: Completed.

## 9. Dependencies
Internal:
- Python 3.11+
- FastAPI, Pydantic
- Streamlit

External:
- Anthropic API key only if LLM report mode is enabled

## 10. Risk Register
| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Frontend-backend schema mismatch | Medium | High | Keep shared request shape from `DisruptionEvent` and stable response keys |
| Manual validation misses issues | Medium | Medium | Run a fixed smoke-check checklist before demo |
| Ambiguity in schedule semantics | Medium | Medium | Document assumptions in Tool 1/2 outputs and UI labels |
| UI latency/confusion in demo | Low | Medium | Keep UI minimal with clear sections and loading states |
| Dashboard information overload | Medium | Medium | Use progressive disclosure (summary first, details expandable) |

## 11. Validation Strategy (Hackathon)
- No mandatory pytest requirement in this phase.
- Use manual smoke tests:
  - Backend `/health` and `/disruption/analyze` checks.
  - Streamlit form submission and output rendering checks.
- Keep code modular so tests can be added post-hackathon.
- Milestone 5 review checks:
  - Visual checklist against dashboard acceptance criteria
  - Demo walkthrough dry run with a timed 30-second comprehension check
  - Error-state check (invalid flight, backend unavailable)

## 12. Rollout And Rollback
Rollout strategy:
1. Run `python run_dev.py` to start backend and frontend together.
2. Validate sample disruption scenario in UI.

Rollback strategy:
- If frontend blocks demo, use backend API-only fallback.
- Keep deterministic backend responses to avoid runtime LLM dependency issues.

## 13. Timeline And Ownership
Suggested timeline:
- Day 1-2: Backend tool/data wiring
- Day 2-3: Streamlit frontend scaffold and integration
- Day 4: Remaining tools integration
- Day 5: Demo polish and rehearsals

Owners:
- Backend owner: TBD
- Frontend (Streamlit) owner: TBD
- Integration/demo owner: TBD

## 14. Updated Project Structure

```text
crew-disruption-agent/
├── CLAUDE.md
├── hackathon-implementation-plan.md
├── requirements.txt
├── main.py
├── run_dev.py
├── check_crew_eligibility.json
├── Cost_calculation.json
│
├── agent/
│   └── output_generator.py
│
├── tools/
│   ├── tool1_flight_schedule.py
│   ├── tool2_assigned_crew.py
│   ├── tool3_crew_available.py
│   ├── tool4_validate_constraints.py
│   ├── tool5_cost_calculator.py
│   └── tool6_reassignment_generator.py
│
├── models/
│   ├── disruption.py
│   ├── crew.py
│   └── option.py
│
├── utils/
│   ├── data_loader.py
│   ├── route_utils.py
│   └── time_utils.py
│
├── data/
│   ├── Crew Schedule SIN-BKK 1 week updated.json
│   ├── Standby Crew SIN.json
│   ├── flights.json
│   ├── rosters.json
│   ├── standby_crew.json
│   ├── constraints.json
│   ├── cost_rules.json
│   ├── airport_slots.json
│   └── flight_role_requirements.json
│
└── frontend/
    ├── api_client.py
    ├── streamlit_app.py
    └── README.md
```

## 15. Open Questions
- Should Streamlit call backend endpoints only, or directly call tool functions for demo mode?
- Should LLM report generation be toggleable in the Streamlit UI?
- Should we include a built-in scenario selector (e.g., TR624 delay presets) in frontend?

## 16. Decision Log
- [2026-04-24] Decision: Use `Crew Schedule SIN-BKK 1 week updated.json` and `Standby Crew SIN.json` as active Tool 1/2 sources. | Reason: team direction and data availability.
- [2026-04-24] Decision: Add Streamlit frontend for fast hackathon implementation. | Reason: quicker delivery and better demo UX.
- [2026-04-24] Decision: Keep tests optional for this phase. | Reason: prioritize speed and integration progress.
- [2026-04-24] Decision: Add normalized support files (`flights.json`, `rosters.json`, `standby_crew.json`, `constraints.json`, `cost_rules.json`) derived from existing mock inputs to unblock Tool 3-6. | Reason: close schema gaps for remaining milestones while preserving current Tool 1/2 source-of-truth files.
- [2026-04-24] Decision: Add `airport_slots.json` and `flight_role_requirements.json` for Option 4 feasibility and Tool 4 role-manifest validation. | Reason: avoid downstream blockers in Tool 4 and Tool 6.
- [2026-04-24] Decision: Complete Milestone 2 API wiring by exposing `GET /flights/{flight_no}`, `GET /assigned-crew/{flight_no}`, and enhanced `POST /disruption/analyze` output. | Reason: make Tool 1/2 consumable by frontend and unblock Milestone 3 UI integration.
- [2026-04-24] Decision: Complete Milestone 3 frontend scaffold with a Streamlit API client and structured planner result tabs (request/schedule/crew/analysis). | Reason: provide a demo-ready planner UI ahead of Tool 3-6 logic implementation.
- [2026-04-24] Decision: Add `run_dev.py` as a cross-platform startup script to launch backend and frontend together. | Reason: reduce startup friction and simplify demo execution.
- [2026-04-24] Decision: Complete Milestone 4 by implementing Tool 3-6 logic, exposing supporting endpoints (`/standby/available`, `/crew/validate`, `/cost/calculate`, `/options/generate`), and surfacing compliance/options/cost in Streamlit. | Reason: deliver full disruption decisioning core before final polish.
- [2026-04-24] Decision: Define Milestone 5 as a dashboard-quality pass focused on operational readability and recommendation clarity. | Reason: improve judge/reviewer comprehension and demo impact before final submission.
