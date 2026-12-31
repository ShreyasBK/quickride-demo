-- The pretend company's data. app/database.py runs this file once, to create quickride.db.
-- To start over after editing it: stop the server, delete quickride.db, start again.

CREATE TABLE customers (
    name            TEXT PRIMARY KEY,
    sample_question TEXT NOT NULL      -- shown as a suggestion in the chat page
);

CREATE TABLE wallets (
    customer   TEXT PRIMARY KEY REFERENCES customers(name),
    balance    INTEGER NOT NULL,       -- in rupees
    last_topup TEXT NOT NULL
);

CREATE TABLE rides (
    ride_id               TEXT PRIMARY KEY,
    customer              TEXT NOT NULL REFERENCES customers(name),
    pickup                TEXT NOT NULL,
    drop_point            TEXT NOT NULL,
    status                TEXT NOT NULL,
    estimated_fare        INTEGER NOT NULL,
    actual_fare           INTEGER NOT NULL,
    surge_factor          REAL NOT NULL,
    estimated_distance_km INTEGER NOT NULL,
    actual_distance_km    INTEGER NOT NULL,
    driver                TEXT NOT NULL,
    cancel_time_minutes   INTEGER,     -- only for rides the customer cancelled
    cancel_fee            INTEGER,
    lost_item             TEXT         -- only if something was left behind
);

CREATE TABLE help_articles (
    id      TEXT PRIMARY KEY,
    title   TEXT NOT NULL,
    content TEXT NOT NULL
);

INSERT INTO customers (name, sample_question) VALUES
    ('Ananya', 'My ride R101 had surge pricing. Is that fair?'),
    ('Bhaskar', 'Why did ride R102 cost more than the estimate?'),
    ('Chandini', 'I was charged Rs 50 for cancelling R103. Why?'),
    ('Dinesh', 'I left my laptop in the car on ride R104'),
    ('Esha', 'My driver cancelled ride R105. Will I be charged?'),
    ('Farhan', 'How do I top up my wallet?');

INSERT INTO wallets (customer, balance, last_topup) VALUES
    ('Ananya', 500, '2024-12-01'),
    ('Bhaskar', 150, '2024-11-15'),
    ('Chandini', 320, '2024-12-05'),
    ('Dinesh', 800, '2024-12-10'),
    ('Esha', 1200, '2024-12-08'),
    ('Farhan', 45, '2024-10-20');

INSERT INTO rides (ride_id, customer, pickup, drop_point, status, estimated_fare, actual_fare, surge_factor, estimated_distance_km, actual_distance_km, driver, cancel_time_minutes, cancel_fee, lost_item) VALUES
    ('R101', 'Ananya', 'Koramangala', 'Indiranagar', 'completed', 180, 270, 1.5, 6, 6, 'Raju', NULL, NULL, NULL),
    ('R102', 'Bhaskar', 'Jayanagar', 'Whitefield', 'completed', 400, 520, 1.0, 22, 28, 'Sunil', NULL, NULL, NULL),
    ('R103', 'Chandini', 'MG Road', 'Electronic City', 'cancelled_by_rider', 350, 0, 1.0, 18, 0, 'Prakash', 3, 50, NULL),
    ('R104', 'Dinesh', 'Malleshwaram', 'Hebbal', 'completed', 150, 160, 1.0, 8, 9, 'Venkat', NULL, NULL, 'laptop'),
    ('R105', 'Esha', 'HSR Layout', 'Kempegowda Airport', 'cancelled_by_driver', 600, 0, 1.2, 35, 0, 'Manoj', NULL, NULL, NULL);

INSERT INTO help_articles (id, title, content) VALUES
    ('H1', 'How fares are calculated', 'QuickRide fares have three parts: a base fare (Rs 30), a per-km charge (Rs 12/km), and a per-minute charge (Rs 1.5/min). During high demand, a surge factor multiplies the total fare. The estimated fare shown before booking uses the shortest route. If the actual route is longer (due to traffic or detours), the fare is recalculated using the actual distance.'),
    ('H2', 'Surge pricing explained', 'Surge pricing activates when rider demand exceeds available drivers in an area. The surge factor (e.g., 1.5x) multiplies the total fare. Surge is shown before you confirm the ride. Surge charges are non-refundable as they reflect real-time demand. You can wait a few minutes for surge to drop, or choose QuickRide Share for lower rates.'),
    ('H3', 'Cancellation by rider', 'If you cancel a ride within 2 minutes of booking, there is no charge. After 2 minutes, a cancellation fee of Rs 50 applies. If the driver has already started moving toward you, an additional distance fee may apply. Frequent cancellations (more than 3 in a day) may result in a temporary booking restriction.'),
    ('H4', 'Cancellation by driver', 'If your driver cancels the ride, you will not be charged any fee. QuickRide will automatically search for another driver. If no driver is found within 5 minutes, you can rebook or cancel without penalty. Drivers who cancel frequently are penalized by the platform.'),
    ('H5', 'Lost items in a ride', 'If you left something in a QuickRide vehicle, go to your ride history and tap ''Report lost item''. We will connect you with the driver. Most items are returned within 24-48 hours. The driver may ask for a return trip fee (Rs 50-100). For valuable items (electronics, documents), please also file a police report. QuickRide is not responsible for items left in vehicles but we do our best to help.'),
    ('H6', 'Refund for wrong route taken', 'If your driver took a significantly longer route than necessary, you can request a fare review. Go to ride history, select the ride, and tap ''Dispute fare''. Our team will compare the actual route with the optimal route. If the detour was unnecessary, we will refund the difference within 3 business days to your QuickRide wallet.'),
    ('H7', 'QuickRide Wallet', 'The QuickRide Wallet lets you pay for rides without cash or cards. Top up via UPI, net banking, or debit card. Minimum top-up is Rs 100. Wallet balance does not expire. Refunds are credited to the wallet within 3 business days. You can transfer wallet balance to your bank account (Rs 10 processing fee). Wallet payments get a 5% discount on all rides.'),
    ('H8', 'Safety features', 'QuickRide offers: SOS button in the app (calls police and shares location), live ride sharing with up to 5 contacts, driver identity verification before every shift, in-app audio recording (with consent), speed alerts if driver exceeds 80 km/h. For night rides (10 PM - 6 AM), we enable extra verification and preferred driver matching.'),
    ('H9', 'Rating your ride', 'After each ride, rate your experience from 1 to 5 stars. Ratings below 3 stars prompt a reason selection. Your feedback directly affects driver ratings. Drivers below 4.0 average receive warnings and retraining. You can also compliment excellent drivers with a badge. Ratings are anonymous — drivers see their average, not individual ratings.'),
    ('H10', 'QuickRide Share', 'QuickRide Share matches you with riders going the same way. Fares are 30-40% lower than solo rides. You may share with up to 2 other riders. The route may have small detours (5-10 minutes extra) for pickups and drops. You can set preferences: same gender only, quiet ride, no detour beyond 10 minutes. Cancel for free until a co-rider is matched.');
