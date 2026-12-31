"""Tool: look up one ride by its ID."""

from app.database import query

DEFINITION = {
    "name": "lookup_ride",
    "description": "Look up details of a specific ride by its ride ID. Returns the route, fare, surge factor, distance, driver name, and ride status.",
    "parameters": {
        "type": "object",
        "properties": {
            "ride_id": {
                "type": "string",
                "description": "The ride ID, such as R101",
            }
        },
        "required": ["ride_id"],
    },
}


def lookup_ride(ride_id: str) -> str:
    ride_id = ride_id.strip().upper()
    rows = query("SELECT * FROM rides WHERE ride_id = ?", (ride_id,))
    if not rows:
        valid = [row["ride_id"] for row in query("SELECT ride_id FROM rides ORDER BY ride_id")]
        return f"No ride found with ID {ride_id}. Valid IDs: {', '.join(valid)}"
    ride = rows[0]
    parts = [
        f"Ride {ride['ride_id']}: {ride['customer']}",
        f"Route: {ride['pickup']} → {ride['drop_point']}",
        f"Status: {ride['status']}",
        f"Estimated fare: Rs {ride['estimated_fare']}, Actual fare: Rs {ride['actual_fare']}",
        f"Surge factor: {ride['surge_factor']}x",
        f"Distance: estimated {ride['estimated_distance_km']} km, actual {ride['actual_distance_km']} km",
        f"Driver: {ride['driver']}",
    ]
    if ride["cancel_fee"] is not None:
        parts.append(f"Cancel fee: Rs {ride['cancel_fee']} (cancelled after {ride['cancel_time_minutes']} min)")
    if ride["lost_item"]:
        parts.append(f"Lost item reported: {ride['lost_item']}")
    return "\n".join(parts)
