# CLAUDE.md — Crew Disruption Management Agent

## Project Overview

An agentic AI system that assists airline crew planners in resolving flight disruptions (delays, cancellations) by identifying impacted crew, checking regulatory compliance, finding available replacements, generating reassignment options, and producing a clear report with cost impact.

**Hackathon scope:** Singapore Airlines SQ-series flights, mock data, rule-based compliance engine.

---

## Input

The agent receives a structured disruption event directly — no natural language parsing required.

```json
{
  "flight_no": "SQ123",
  "delay_hours": 3,
  "disruption_type": "delay"
}
```

---

## Tools

The system is built around **6 independent tools**. Each tool has a single responsibility and can be called standalone or in any combination.

```
┌──────────────────────────────┐
│  Tool 1: Flight Info          │  get_flight_info(flight_no)
├──────────────────────────────┤
│  Tool 2: Crew Roster          │  get_crew_roster(flight_no)
├──────────────────────────────┤
│  Tool 3: Crew Available       │  get_available_crew(role, aircraft, time)
│         for Flight            │
├──────────────────────────────┤
│  Tool 4: Validate             │  validate_constraints(crew, flight)
│         Constraints           │
├──────────────────────────────┤
│  Tool 5: Cost Calculator      │  calculate_cost(option)
├──────────────────────────────┤
│  Tool 6: Reassignment         │  generate_reassignment_options(violations,
│         Generator             │    standbys, costs)
└──────────────────────────────┘
        │
        ▼
Final Agent Output (LLM)   →  Planner report
```

---

## Tool Specifications

---

### Tool 1 — Flight Info

**Function:** `get_flight_info(flight_no: str) -> dict`

**Purpose:** Fetches scheduled and revised flight details for a given disruption.

**Input:**
```python
get_flight_info("SQ123")
```

**Output:**
```json
{
  "flight_no": "SQ123",
  "route": "SIN-BKK",
  "origin": "SIN",
  "destination": "BKK",
  "original_departure": "14:00",
  "new_departure": "17:00",
  "original_arrival": "15:30",
  "new_arrival": "18:30",
  "flight_duration_minutes": 90,
  "aircraft": "B787",
  "pax_count": 250
}
```

**Implementation notes:**
- Backed by `data/flights.json`
- All times are `HH:MM` strings in local airport time
- `aircraft` uses ICAO type codes matching crew qualification records (`B787`, `B777`, `A350`, `A320`)
- `pax_count` is used by Tool 5 for passenger delay compensation
- Raise `FlightNotFoundError` if `flight_no` is not in mock data

---

### Tool 2 — Crew Roster

**Function:** `get_crew_roster(flight_no: str) -> list[dict]`

**Purpose:** Returns the full list of crew currently assigned to the flight.

**Input:**
```python
get_crew_roster("SQ123")
```

**Output:**
```json
[
  {
    "crew_id": "C001",
    "name": "Capt. Ahmad Riza",
    "role": "Captain",
    "duty_start": "08:00",
    "max_duty_end": "18:00",
    "last_rest_end": "22:00",
    "qualified_aircraft": ["B787", "B777"],
    "base": "SIN",
    "current_location": "SIN",
    "visa": ["TH", "MY", "ID"]
  },
  {
    "crew_id": "C002",
    "name": "FO Sarah Lim",
    "role": "First Officer",
    "duty_start": "08:00",
    "max_duty_end": "18:00",
    "last_rest_end": "22:30",
    "qualified_aircraft": ["B787"],
    "base": "SIN",
    "current_location": "SIN",
    "visa": ["TH", "MY"]
  },
  {
    "crew_id": "C003",
    "name": "Priya Nair",
    "role": "Cabin Crew",
    "duty_start": "09:00",
    "max_duty_end": "20:00",
    "last_rest_end": "23:00",
    "qualified_aircraft": ["B787", "A350"],
    "base": "SIN",
    "current_location": "SIN",
    "visa": ["TH", "MY", "ID", "AU"]
  }
]
```

**Implementation notes:**
- Backed by `data/rosters.json`, keyed by `flight_no`
- `max_duty_end` is the hard regulatory cutoff, not a preference
- `last_rest_end` is when the crew's previous duty ended — used by Tool 4 to calculate rest compliance

---

### Tool 3 — Crew Available for Flight

**Function:** `get_available_crew(role: str, aircraft: str, available_by: str) -> list[dict]`

**Purpose:** Finds standby crew who are qualified, rested, and available in time for the revised departure.

**Input:**
```python
get_available_crew(role="Captain", aircraft="B787", available_by="17:00")
```

**Output:**
```json
[
  {
    "crew_id": "S101",
    "name": "Capt. David Tan",
    "role": "Captain",
    "available_from": "15:30",
    "qualified_aircraft": ["B787", "B777"],
    "base": "SIN",
    "current_location": "SIN",
    "visa": ["TH", "MY", "ID"],
    "cost": 900,
    "standby_type": "HOME_STANDBY"
  },
  {
    "crew_id": "S102",
    "name": "Capt. Mei Ling",
    "role": "Captain",
    "available_from": "16:00",
    "qualified_aircraft": ["B787"],
    "base": "SIN",
    "current_location": "SIN",
    "visa": ["TH", "MY"],
    "cost": 850,
    "standby_type": "AIRPORT_STANDBY"
  }
]
```

**Filtering logic (applied in order):**
1. Role must match exactly
2. `qualified_aircraft` must include the flight's aircraft type
3. `available_from` must be ≤ `available_by - 30 minutes` (mandatory reporting buffer)
4. Must have valid visa for destination country
5. Must be located at or near departure airport
6. Sort: `available_from` ascending, then `cost` ascending
7. Return top 3 candidates per role

**Implementation notes:**
- Backed by `data/standby_crew.json`
- Call once per role that needs a replacement
- `standby_type`: `AIRPORT_STANDBY` (faster, higher cost) vs `HOME_STANDBY` (needs travel buffer)

---

### Tool 4 — Validate Constraints

**Function:** `validate_constraints(crew: list[dict], flight: dict) -> list[dict]`

**Purpose:** Checks every assigned crew member against regulatory hard rules and returns per-crew eligibility with violations.

**Input:**
```python
validate_constraints(crew=roster_output, flight=flight_info_output)
```

**Rules checked (in order):**

| # | Rule | Check Logic |
|---|------|-------------|
| 1 | **Max duty time** | `new_departure + flight_duration > max_duty_end` → VIOLATION |
| 2 | **Minimum rest** | Hours since `last_rest_end` < 10h at departure time → VIOLATION |
| 3 | **Role match** | Crew role must match required role on flight manifest |
| 4 | **Aircraft qualification** | `qualified_aircraft` must include flight `aircraft` |
| 5 | **Route / visa** | Destination country must be in crew `visa` list |
| 6 | **Base / location** | `current_location` must match flight `origin` |

**Output:**
```json
[
  {
    "crew_id": "C001",
    "name": "Capt. Ahmad Riza",
    "role": "Captain",
    "eligible": false,
    "violations": ["Exceeds max duty time by 1h 20m"],
    "risk_level": "HIGH",
    "duty_buffer_minutes": -80
  },
  {
    "crew_id": "C002",
    "name": "FO Sarah Lim",
    "role": "First Officer",
    "eligible": false,
    "violations": ["Exceeds max duty time by 1h 20m"],
    "risk_level": "HIGH",
    "duty_buffer_minutes": -80
  },
  {
    "crew_id": "C003",
    "name": "Priya Nair",
    "role": "Cabin Crew",
    "eligible": true,
    "violations": [],
    "risk_level": "LOW",
    "duty_buffer_minutes": 90
  }
]
```

**Risk levels:**
- `HIGH` — Hard violation; crew cannot operate. Replacement mandatory.
- `MEDIUM` — Within limits but < 30 min duty buffer remaining. Flag for awareness.
- `LOW` — Fully compliant with comfortable margin.

**Implementation notes:**
- All time comparisons done in minutes-from-midnight integers to avoid string parsing bugs
- Collect all violations per crew member, do not stop at the first
- `duty_buffer_minutes` is negative when over limit — used by Tool 6 for the "further delay" option

---

### Tool 5 — Cost Calculator

**Function:** `calculate_cost(option: dict) -> dict`

**Purpose:** Calculates the total operational cost for a given reassignment option.

**Input:**
```python
calculate_cost({
  "swaps": [
    {"out": "C001", "in": "S101", "role": "Captain"},
    {"out": "C002", "in": "S102", "role": "First Officer"}
  ],
  "additional_delay_minutes": 0,
  "pax_count": 250,
  "original_delay_hours": 3
})
```

**Cost components:**

| Component | Rate | Trigger |
|-----------|------|---------|
| `standby_cost` | Per crew (from standby record) | Any standby crew activated |
| `hotel_cost` | SGD 180 / person / night | Crew requires overnight stay |
| `transport_cost` | SGD 150 / person | Crew not at departure airport |
| `meal_allowance` | SGD 30 / person | Total delay > 4 hours |
| `passenger_delay_cost` | SGD 50 / pax | Total delay > 3 hours |
| `additional_delay_cost` | SGD 500 / hour | Extra delay beyond original disruption |
| `crew_positioning_cost` | SGD 200 / person | Crew repositioned from another base |

**Output:**
```json
{
  "option_id": 1,
  "standby_cost": 2150,
  "hotel_cost": 0,
  "transport_cost": 300,
  "meal_allowance": 0,
  "passenger_delay_cost": 0,
  "additional_delay_cost": 0,
  "crew_positioning_cost": 0,
  "total_cost": 2450,
  "currency": "SGD"
}
```

**Implementation notes:**
- Called once per reassignment option
- `additional_delay_cost = ceil(additional_delay_minutes / 60) × 500`
- Always include all components in output (zero-valued rather than omitted) for consistent schema

---

### Tool 6 — Reassignment Generator

**Function:** `generate_reassignment_options(violations: list, standbys: dict, costs: dict) -> list[dict]`

**Purpose:** Combines violation results, available standby crew, and cost data to produce a set of reassignment options for the planner.

**Input:**
```python
generate_reassignment_options(
  violations=validate_constraints_output,
  standbys={"Captain": [...], "First Officer": [...], "Cabin Crew": [...]},
  costs={}  # populated per option by calling Tool 5
)
```

**Options generated:**

| Option | Label | Strategy |
|--------|-------|----------|
| 1 | Targeted Crew Swap | Replace only `HIGH` violation crew with cheapest available standby |
| 2 | Expanded Swap | Replace `HIGH` + `MEDIUM` risk crew |
| 3 | Full Crew Replacement | Replace all crew on the flight |
| 4 | Further Delay | Add delay until original crew become legal (if feasible) |

**Output:**
```json
[
  {
    "option_id": 1,
    "label": "Targeted Crew Swap",
    "swaps": [
      {"out": "C001", "in": "S101", "role": "Captain"},
      {"out": "C002", "in": "S102", "role": "First Officer"}
    ],
    "retained_crew": ["C003", "C004", "C005", "C006", "C007", "C008", "C009", "C010"],
    "additional_delay_minutes": 0,
    "compliance_status": "FULLY_COMPLIANT",
    "cost": { "total_cost": 2450, "currency": "SGD" }
  }
]
```

**Implementation notes:**
- Option 4 only generated if `additional_delay_minutes ≤ 120` and airport slot is available
- If no standby found for a required role, mark option as `INFEASIBLE` and exclude from output

---

## Final Agent Output

After all tools have been called, the agent synthesises results into a structured planner report via a single LLM call.

**Model:** `claude-sonnet-4-20250514` via Anthropic API

**Format:**
```
DISRUPTION CASE: SQ123 SIN → BKK
Delay: +3 hours | Revised departure: 17:00
Impacted crew: 10 | Overall risk: HIGH

CREW STATUS:
  ✗ C001 Capt. Ahmad Riza    — Exceeds max duty by 1h 20m [HIGH]
  ✗ C002 FO Sarah Lim        — Exceeds max duty by 1h 20m [HIGH]
  ⚠ C005 Cabin Crew          — 25 min duty buffer remaining [MEDIUM]
  ✓ C003–C010                — Compliant

──────────────────────────────────────────
OPTION 1: Targeted Crew Swap
──────────────────────────────────────────
Swaps:
  C001 Captain       → S101 Capt. David Tan    (avail 15:30)
  C002 First Officer → S102 FO James Wong      (avail 15:45)

Retained: C003, C004, C005, C006, C007, C008, C009, C010

Compliance:       FULLY COMPLIANT
Additional delay: 0 minutes
Estimated cost:   SGD 2,450
Risk:             LOW

──────────────────────────────────────────
OPTION 2: Expanded Swap
──────────────────────────────────────────
...
```

---

## Project Structure

```
crew-disruption-agent/
├── CLAUDE.md                              ← this file
├── README.md
├── requirements.txt
├── main.py                                ← FastAPI app entry point
│
├── agent/
│   └── output_generator.py                ← LLM: tool outputs → planner report
│
├── tools/
│   ├── tool1_flight_info.py               ← get_flight_info()
│   ├── tool2_crew_roster.py               ← get_crew_roster()
│   ├── tool3_crew_available.py            ← get_available_crew()
│   ├── tool4_validate_constraints.py      ← validate_constraints()
│   ├── tool5_cost_calculator.py           ← calculate_cost()
│   └── tool6_reassignment_generator.py    ← generate_reassignment_options()
│
├── models/
│   ├── disruption.py                      ← Pydantic: DisruptionEvent, FlightInfo
│   ├── crew.py                            ← Pydantic: CrewMember, EligibilityResult, StandbyCrew
│   └── option.py                          ← Pydantic: ReassignmentOption, CostBreakdown
│
├── data/
│   ├── flights.json                       ← mock flight schedules
│   ├── rosters.json                       ← mock crew rosters (keyed by flight_no)
│   └── standby_crew.json                  ← mock standby pool
│
└── tests/
    ├── test_tool1_flight_info.py
    ├── test_tool2_crew_roster.py
    ├── test_tool3_crew_available.py
    ├── test_tool4_validate_constraints.py
    ├── test_tool5_cost_calculator.py
    └── test_tool6_reassignment_generator.py
```

---

## API Endpoints

| Method | Path | Tool | Description |
|--------|------|------|-------------|
| `POST` | `/disruption/analyze` | All | Main entry — runs all tools and returns report |
| `GET` | `/flights/{flight_no}` | Tool 1 | Flight info lookup |
| `GET` | `/roster/{flight_no}` | Tool 2 | Assigned crew roster |
| `GET` | `/standby/available` | Tool 3 | Available standby crew |
| `POST` | `/crew/validate` | Tool 4 | Validate constraints |
| `POST` | `/cost/calculate` | Tool 5 | Calculate option cost |
| `POST` | `/options/generate` | Tool 6 | Generate and rank reassignment options |

**Main request:**
```json
POST /disruption/analyze
{
  "flight_no": "SQ123",
  "delay_hours": 3,
  "disruption_type": "delay"
}
```

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend API | Python 3.11 + FastAPI |
| LLM | Anthropic API — `claude-sonnet-4-20250514` |
| Data | JSON mock files in `data/` |
| Validation | Pydantic v2 models |
| Testing | pytest |
| API docs | FastAPI auto-docs at `/docs` |

---

## Mock Data Conventions

- All times: `HH:MM` strings in local airport time
- Crew IDs: `C001–C999` (assigned), `S101–S999` (standby)
- Aircraft codes: `B787`, `B777`, `A350`, `A320`
- All costs in SGD
- Default passenger count: 250 pax (B787 config)
- Visa codes: ISO 3166-1 alpha-2 (`TH`, `MY`, `ID`, `AU`, etc.)

---

## Development Setup

```bash
git clone <repo-url>
cd crew-disruption-agent
pip install -r requirements.txt

export ANTHROPIC_API_KEY=your_key_here

uvicorn main:app --reload
pytest tests/
```

---

## Regulatory Reference

- **Max duty time:** 10h short-haul, 14h long-haul (from report time)
- **Min rest between duties:** 10 hours
- **Standby reporting buffer:** 30 minutes minimum before departure
- **Role hierarchy:** Captain > First Officer > Senior Cabin Crew > Cabin Crew
- **Aircraft qualification:** Crew must hold type rating for aircraft type
- Visa and base constraints use static lookup tables for hackathon scope

---

## Out of Scope (Hackathon)

- Natural language disruption parsing
- Real-time roster system integration
- Multi-flight cascading disruptions
- Crew preference / seniority bidding
- Union rule variations
- Live airport data or slot management feeds
