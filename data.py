"""
QuickRide demo data — customers, rides, help articles, wallets.
Matches the 17.2 session exactly.
"""

RIDES = {
    "R101": {
        "ride_id": "R101",
        "customer": "Ananya",
        "pickup": "Koramangala",
        "drop": "Indiranagar",
        "status": "completed",
        "estimated_fare": 180,
        "actual_fare": 270,
        "surge_factor": 1.5,
        "estimated_distance_km": 6,
        "actual_distance_km": 6,
        "driver": "Raju",
    },
    "R102": {
        "ride_id": "R102",
        "customer": "Bhaskar",
        "pickup": "Jayanagar",
        "drop": "Whitefield",
        "status": "completed",
        "estimated_fare": 400,
        "actual_fare": 520,
        "surge_factor": 1.0,
        "estimated_distance_km": 22,
        "actual_distance_km": 28,
        "driver": "Sunil",
    },
    "R103": {
        "ride_id": "R103",
        "customer": "Chandini",
        "pickup": "MG Road",
        "drop": "Electronic City",
        "status": "cancelled_by_rider",
        "estimated_fare": 350,
        "actual_fare": 0,
        "surge_factor": 1.0,
        "estimated_distance_km": 18,
        "actual_distance_km": 0,
        "driver": "Prakash",
        "cancel_time_minutes": 3,
        "cancel_fee": 50,
    },
    "R104": {
        "ride_id": "R104",
        "customer": "Dinesh",
        "pickup": "Malleshwaram",
        "drop": "Hebbal",
        "status": "completed",
        "estimated_fare": 150,
        "actual_fare": 160,
        "surge_factor": 1.0,
        "estimated_distance_km": 8,
        "actual_distance_km": 9,
        "driver": "Venkat",
        "lost_item": "laptop",
    },
    "R105": {
        "ride_id": "R105",
        "customer": "Esha",
        "pickup": "HSR Layout",
        "drop": "Kempegowda Airport",
        "status": "cancelled_by_driver",
        "estimated_fare": 600,
        "actual_fare": 0,
        "surge_factor": 1.2,
        "estimated_distance_km": 35,
        "actual_distance_km": 0,
        "driver": "Manoj",
    },
}

WALLETS = {
    "Ananya": {"name": "Ananya", "balance": 500, "last_topup": "2024-12-01"},
    "Bhaskar": {"name": "Bhaskar", "balance": 150, "last_topup": "2024-11-15"},
    "Chandini": {"name": "Chandini", "balance": 320, "last_topup": "2024-12-05"},
    "Dinesh": {"name": "Dinesh", "balance": 800, "last_topup": "2024-12-10"},
    "Esha": {"name": "Esha", "balance": 1200, "last_topup": "2024-12-08"},
    "Farhan": {"name": "Farhan", "balance": 45, "last_topup": "2024-10-20"},
}

HELP_ARTICLES = [
    {
        "id": "H1",
        "title": "How fares are calculated",
        "content": "QuickRide fares have three parts: a base fare (Rs 30), a per-km charge (Rs 12/km), and a per-minute charge (Rs 1.5/min). During high demand, a surge factor multiplies the total fare. The estimated fare shown before booking uses the shortest route. If the actual route is longer (due to traffic or detours), the fare is recalculated using the actual distance.",
    },
    {
        "id": "H2",
        "title": "Surge pricing explained",
        "content": "Surge pricing activates when rider demand exceeds available drivers in an area. The surge factor (e.g., 1.5x) multiplies the total fare. Surge is shown before you confirm the ride. Surge charges are non-refundable as they reflect real-time demand. You can wait a few minutes for surge to drop, or choose QuickRide Share for lower rates.",
    },
    {
        "id": "H3",
        "title": "Cancellation by rider",
        "content": "If you cancel a ride within 2 minutes of booking, there is no charge. After 2 minutes, a cancellation fee of Rs 50 applies. If the driver has already started moving toward you, an additional distance fee may apply. Frequent cancellations (more than 3 in a day) may result in a temporary booking restriction.",
    },
    {
        "id": "H4",
        "title": "Cancellation by driver",
        "content": "If your driver cancels the ride, you will not be charged any fee. QuickRide will automatically search for another driver. If no driver is found within 5 minutes, you can rebook or cancel without penalty. Drivers who cancel frequently are penalized by the platform.",
    },
    {
        "id": "H5",
        "title": "Lost items in a ride",
        "content": "If you left something in a QuickRide vehicle, go to your ride history and tap 'Report lost item'. We will connect you with the driver. Most items are returned within 24-48 hours. The driver may ask for a return trip fee (Rs 50-100). For valuable items (electronics, documents), please also file a police report. QuickRide is not responsible for items left in vehicles but we do our best to help.",
    },
    {
        "id": "H6",
        "title": "Refund for wrong route taken",
        "content": "If your driver took a significantly longer route than necessary, you can request a fare review. Go to ride history, select the ride, and tap 'Dispute fare'. Our team will compare the actual route with the optimal route. If the detour was unnecessary, we will refund the difference within 3 business days to your QuickRide wallet.",
    },
    {
        "id": "H7",
        "title": "QuickRide Wallet",
        "content": "The QuickRide Wallet lets you pay for rides without cash or cards. Top up via UPI, net banking, or debit card. Minimum top-up is Rs 100. Wallet balance does not expire. Refunds are credited to the wallet within 3 business days. You can transfer wallet balance to your bank account (Rs 10 processing fee). Wallet payments get a 5% discount on all rides.",
    },
    {
        "id": "H8",
        "title": "Safety features",
        "content": "QuickRide offers: SOS button in the app (calls police and shares location), live ride sharing with up to 5 contacts, driver identity verification before every shift, in-app audio recording (with consent), speed alerts if driver exceeds 80 km/h. For night rides (10 PM - 6 AM), we enable extra verification and preferred driver matching.",
    },
    {
        "id": "H9",
        "title": "Rating your ride",
        "content": "After each ride, rate your experience from 1 to 5 stars. Ratings below 3 stars prompt a reason selection. Your feedback directly affects driver ratings. Drivers below 4.0 average receive warnings and retraining. You can also compliment excellent drivers with a badge. Ratings are anonymous — drivers see their average, not individual ratings.",
    },
    {
        "id": "H10",
        "title": "QuickRide Share",
        "content": "QuickRide Share matches you with riders going the same way. Fares are 30-40% lower than solo rides. You may share with up to 2 other riders. The route may have small detours (5-10 minutes extra) for pickups and drops. You can set preferences: same gender only, quiet ride, no detour beyond 10 minutes. Cancel for free until a co-rider is matched.",
    },
]

SYSTEM_PROMPT = """You are a QuickRide customer support agent for a ride-hailing app in Bengaluru, India.

Your job:
- Help customers with questions about their rides, fares, cancellations, refunds, wallet, and policies.
- Use the available tools to look up ride details, search help articles, and check wallet balances.
- Be friendly, specific, and use the actual data from the tools.
- When quoting fares, always mention the currency as Rs.
- If you don't have enough information, ask the customer to clarify.

Important rules:
- Always search for relevant policies before answering policy questions.
- Look up the specific ride before answering ride-specific questions.
- Check the wallet when the customer asks about balance or payments."""

TOOL_DEFINITIONS = [
    {
        "name": "search_help",
        "description": "Search the QuickRide help center for policies and articles about fares, cancellations, refunds, wallets, safety, and ratings.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "What to search for in the help center",
                }
            },
            "required": ["query"],
        },
    },
    {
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
    },
    {
        "name": "check_wallet",
        "description": "Check a customer's QuickRide wallet balance and last top-up date.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The customer's first name",
                }
            },
            "required": ["name"],
        },
    },
]
