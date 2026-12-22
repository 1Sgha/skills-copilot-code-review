# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- View active announcements and, when signed in, manage all announcements

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| GET    | `/activities/days` | List days with scheduled activities |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| POST   | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Remove a student from an activity |
| POST   | `/auth/login` | Sign in with a JSON body containing `username` and `password`; sets an HTTP-only session cookie |
| GET    | `/auth/check-session` | Get the current signed-in user from the session cookie |
| POST   | `/auth/logout` | End the current session |
| GET    | `/announcements` | List announcements active today |
| GET    | `/announcements/manage` | List all announcements (sign-in required) |
| POST   | `/announcements` | Create an announcement (sign-in required) |
| PUT    | `/announcements/{id}` | Replace an announcement (sign-in required) |
| DELETE | `/announcements/{id}` | Delete an announcement (sign-in required) |

Announcement writes accept JSON with `message` (1–500 non-whitespace characters),
`expiration_date` (required), and `start_date` (optional or null). Dates are
`YYYY-MM-DD`, inclusive, and evaluated in UTC. The start cannot be after the
expiration date. Authenticated POST, PUT, and DELETE requests require the
`X-Requested-With: XMLHttpRequest` header. Sessions expire after 12 hours.
An example announcement is added the first time announcement storage is initialized.
The authentication API now accepts login credentials as JSON instead of query
parameters, and session checks use the cookie rather than a username parameter.
Existing clients must update accordingly.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

Data is stored in MongoDB. Start MongoDB on localhost before running the application.
