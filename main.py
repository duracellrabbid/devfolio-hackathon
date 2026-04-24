from fastapi import FastAPI

from models.disruption import DisruptionEvent


app = FastAPI(title="Crew Disruption Management Agent", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/disruption/analyze")
def analyze_disruption(event: DisruptionEvent) -> dict[str, object]:
    # Milestone 1 scaffold only: orchestration is implemented in Milestone 4.
    return {
        "message": "Scaffold ready. Next: wire get_flight_schedule and get_assigned_crew.",
        "received": event.model_dump(),
    }
