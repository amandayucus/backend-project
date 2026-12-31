# CRUD Walkthrough

## Create booking
Owner: user 4 (test@test.com), event_id: 1
[curl + 201 response]

## Get booking (owner)
GET /bookings/19 as user 4
[curl + 200 response]

## Get booking (non-owner)
GET /bookings/19 as user 9 (b@test.com)
[curl + 404 response]

## Update booking
PATCH /bookings/19 as owner -> 200
PATCH /bookings/19 as non-owner -> 404
[curls + responses]

## Delete booking
DELETE /bookings/19 as non-owner -> 404
DELETE /bookings/19 as owner -> 204
GET /bookings/19 after delete -> 404
[curls + responses]

## Missing/invalid token
GET /bookings/19 with no token -> 401
GET /bookings/19 with invalid token -> 401
[curls + responses]

## Pagination
GET /bookings?page=1&per_page=2 -> bounded items + total/page/per_page/pages
GET /bookings?page=0&per_page=-1 -> 400
[curls + responses]

## Admin-only route
GET /auth/protected-test as admin user 6 -> 200
GET /auth/protected-test as regular user 4 -> 403
GET /auth/protected-test with no token -> 401
[curls + responses]

## 401 vs 404
A 401 on GET /bookings/19 is an authentication failure: the backend is thinking "I don't know who you are because your token is missing or invalid." A 404 Booking not found for user 9 is an authorization/ownership decision: the backend is thinking "I know you're user 9, but booking 19 doesn't belong to you, so for you it effectively doesn't exist."