# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. To enable teacher access, create a private `src/teachers.json` file with
   assigned, unique passwords. The file is ignored by Git and must not be
   committed. Its format is:

   ```json
   {"teachers": [{"username": "<teacher username>", "password": "<assigned password>"}]}
   ```

   Alternatively, set `TEACHERS_FILE` to the path of a credentials file stored
   outside the repository. Restrict access to this file: passwords are stored
   in plaintext. If the file is absent, teacher login is disabled. Restart the
   application after changing credentials.

3. Run the application:

   ```
   python app.py
   ```

4. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/login`                                                          | Log in with a JSON body containing `username` and `password`; returns a `token` |
| POST   | `/logout`                                                         | Invalidate the session supplied in the `X-Teacher-Token` header      |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up a student for an activity (teacher token required)          |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student from an activity (teacher token required)   |

Include the token returned by `/login` in the `X-Teacher-Token` header for
both signup and unregister requests. Send the same header to `/logout` to
invalidate the session.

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

All data is stored in memory, which means data will be reset when the server restarts.
