
# 🧠 AURA — Personal AI Agent.

### Autonomous Reinforcement Learning Based Personal AI Agent

AURA is an intelligent full-stack personal AI assistant that transforms user goals into actionable plans, generates personalized tasks, adapts scheduling decisions using reinforcement learning, and improves future planning through user feedback and AI reflection.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-AI_Workflow-7C3AED?style=for-the-badge)

![Backend Tests](https://img.shields.io/badge/Backend_Tests-77_Passed-brightgreen)
![Frontend Build](https://img.shields.io/badge/Frontend_Build-Passing-brightgreen)
![Project Status](https://img.shields.io/badge/Status-Academic_Prototype-blue)

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Objectives](#-objectives)
- [Key Features](#-key-features)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [AI Workflow](#-ai-workflow)
- [Reinforcement Learning](#-reinforcement-learning)
- [Database Schema](#-database-schema)
- [Frontend Modules](#-frontend-modules)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [API Endpoints](#-api-endpoints)
- [Testing and Performance](#-testing-and-performance)
- [Screenshots](#-screenshots)
- [Security](#-security)
- [Future Scope](#-future-scope)
- [Developer](#-developer)

---

## 🌟 Overview

AURA stands for **Autonomous Reinforcement Learning Based Personal AI Agent**.

Traditional task management applications require users to manually create tasks, assign priorities, and organize schedules. These applications generally do not learn from individual user performance.

AURA addresses this limitation by combining artificial intelligence, reinforcement learning, adaptive scheduling, and personalized feedback.

The system allows users to describe their goals using natural language. AURA analyzes these goals, generates structured tasks, selects suitable actions, and learns from task outcomes to support future decision-making.

### Example User Input

> I want to learn Python in 30 days. I can dedicate 2 hours daily, and my target is to build a Python application.

AURA can:

1. Understand the user's goal.
2. Extract the deadline, available time, and target.
3. Generate a structured learning plan.
4. Divide the goal into actionable tasks.
5. Select suitable reinforcement learning actions.
6. Schedule tasks according to available time.
7. Collect user feedback.
8. Record rewards and learning experiences.
9. Generate personalized recommendations.

---

## ❓ Problem Statement

Existing productivity and task management systems have several limitations:

- Manual task creation and scheduling.
- Lack of personalized planning.
- Limited adaptation to changing user performance.
- No continuous learning from task outcomes.
- Difficulty managing complex long-term goals.
- Limited intelligent feedback and recommendations.

AURA provides an AI-driven approach to personalized goal management and adaptive task planning.

---

## 🎯 Objectives

- Develop an intelligent personal AI assistant.
- Automatically convert natural language goals into actionable tasks.
- Implement reinforcement learning-based decision-making.
- Generate adaptive schedules based on user availability.
- Learn from completed, failed, and skipped tasks.
- Provide AI-generated reflections and recommendations.
- Integrate task schedules with Google Calendar.
- Develop a responsive and interactive full-stack application.
- Maintain authenticated and user-specific data access.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| AI Goal Analysis | Understands natural language goals and extracts requirements. |
| Intelligent Planning | Generates structured and personalized task plans. |
| Goal Management | Stores goals, associated tasks, and progress. |
| Task Management | Create, view, update, filter, and delete tasks. |
| Reinforcement Learning | Selects actions using previous learning experiences. |
| Adaptive Scheduling | Organizes tasks according to available study time. |
| Conflict Detection | Checks overlapping scheduled tasks within AURA. |
| Task Decomposition | Divides complex tasks into smaller subtasks. |
| Reward System | Assigns rewards based on task outcomes. |
| AI Reflection | Generates performance summaries and recommendations. |
| RL Analytics | Visualizes rewards, learning history, and action distribution. |
| Google Calendar | Synchronizes eligible scheduled tasks with Google Calendar. |
| Authentication | Provides user registration and JWT-based login. |
| Dashboard | Displays goals, tasks, completion rates, and learning statistics. |
| Responsive Interface | Modern dark-themed React frontend. |
| Lazy Loading | Loads individual frontend pages on demand. |

---

## 🛠 Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React.js | User interface development |
| Vite | Frontend development and production builds |
| Tailwind CSS | Responsive styling |
| JavaScript | Frontend application logic |
| Axios | REST API communication |
| React Router DOM | Navigation and protected routes |
| Recharts | Data visualization |
| Lucide React | Interface icons |
| React Hot Toast | User notifications |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| Pydantic | Request and response validation |
| SQLAlchemy | Database ORM |
| LangChain | LLM integration |
| LangGraph | AI workflow orchestration |
| JWT | Authentication |
| Pytest | Automated backend testing |

### Database and External Services

| Technology | Purpose |
|---|---|
| Neon PostgreSQL | Cloud relational database |
| Google Calendar API | Calendar event synchronization |
| OAuth 2.0 | Google account authorization |
| Cryptography | Calendar credential encryption |
| LLM Service | Goal analysis, planning, and reflection |

### Development Tools

- Visual Studio Code
- Git and GitHub
- Swagger UI
- Python virtual environment
- Node.js and npm
- Windows PowerShell

---

## 🏗 System Architecture

AURA follows a layered full-stack architecture that separates the user interface, API services, AI processing, reinforcement learning, and database operations.

```mermaid
flowchart TD
    U["User"] --> F["React Frontend"]

    F --> D["Dashboard"]
    F --> G["AI Goals"]
    F --> T["Task Management"]
    F --> A["RL Analytics"]
    F --> R["AI Reflection"]
    F --> C["Calendar"]

    D --> API["FastAPI REST API"]
    G --> API
    T --> API
    A --> API
    R --> API
    C --> API

    API --> AUTH["JWT Authentication"]
    API --> AI["LangGraph AI Workflow"]
    API --> DB["Database Repository Layer"]
    API --> GC["Google Calendar Integration"]

    AI --> GA["Goal Analyzer"]
    AI --> P["AI Planner"]
    AI --> RL["Reinforcement Learning"]
    AI --> E["Action Executor"]
    AI --> REF["Reflection Engine"]

    GA --> LLM["LLM Service"]
    P --> LLM
    REF --> LLM

    RL --> DB
    E --> DB
    REF --> DB

    DB --> PG[("Neon PostgreSQL")]
    GC --> GOOGLE["Google Calendar API"]

    style F fill:#312e81,color:#ffffff
    style API fill:#047857,color:#ffffff
    style AI fill:#6d28d9,color:#ffffff
    style RL fill:#7c3aed,color:#ffffff
    style PG fill:#0369a1,color:#ffffff
```

### Architecture Layers

1. **Presentation Layer:** React frontend and user interface.
2. **API Layer:** FastAPI routes and request validation.
3. **Authentication Layer:** JWT-based user authentication.
4. **AI Processing Layer:** Goal analysis, planning, and reflection.
5. **Decision Layer:** Reinforcement learning and action execution.
6. **Data Layer:** SQLAlchemy repositories and Neon PostgreSQL.
7. **Integration Layer:** Google Calendar and OAuth authorization.

---

## 🔄 AI Workflow

AURA uses LangGraph to coordinate its intelligent planning workflow.

```mermaid
flowchart TD
    START(["Start"]) --> INPUT["User Goal Input"]

    INPUT --> ANALYZE["Goal Analyzer"]
    ANALYZE --> REFLECT["Retrieve Previous Reflection"]
    REFLECT --> PLAN["AI Task Planner"]
    PLAN --> SAVE["Save Goal and Tasks"]
    SAVE --> RL["RL Decision Engine"]
    RL --> EXECUTE["Action Executor"]
    EXECUTE --> OUTPUT["Return Personalized Plan"]
    OUTPUT --> USER["User Performs Tasks"]
    USER --> FEEDBACK["Submit Task Outcome"]
    FEEDBACK --> REWARD["Calculate Reward"]
    REWARD --> EXPERIENCE["Store Learning Experience"]
    EXPERIENCE --> CHECK{"Reflection Trigger?"}
    CHECK -->|Yes| GENERATE["Generate AI Reflection"]
    CHECK -->|No| END(["Finish"])
    GENERATE --> STORE["Store Reflection"]
    STORE --> END
    STORE -.-> REFLECT

    style ANALYZE fill:#4338ca,color:#ffffff
    style PLAN fill:#6d28d9,color:#ffffff
    style RL fill:#7c3aed,color:#ffffff
    style REWARD fill:#047857,color:#ffffff
    style GENERATE fill:#0369a1,color:#ffffff
```

### Workflow Explanation

#### 1. Goal Analyzer

Extracts important information from the user's natural language input:

- Goal
- Deadline
- Available time
- Target

#### 2. Reflection Node

Retrieves previous learning reflections when available.

These reflections provide additional context for future planning.

#### 3. Planner Node

Generates structured tasks according to the user's goal and requirements.

The goal and generated tasks are stored in the database.

#### 4. Reinforcement Learning Node

Evaluates task information and previous learning experiences to select suitable actions.

#### 5. Execution Node

Executes the selected actions, including scheduling, rescheduling, task decomposition, and duration adjustment.

#### 6. Feedback and Learning

The user submits task outcomes. AURA calculates rewards and stores learning experiences.

#### 7. Reflection

The reflection engine analyzes task outcomes and generates recommendations to support future planning.

---

## 🧠 Reinforcement Learning

Reinforcement learning allows AURA to adapt its decision-making using feedback from task outcomes.

### RL Components

| Component | Description |
|---|---|
| Agent | AURA decision engine |
| Environment | User goals, tasks, schedules, and outcomes |
| State | Task information and user performance context |
| Action | Decision selected for a task |
| Reward | Numerical feedback based on the outcome |
| Experience | Recorded state, action, and reward |
| Learning | Uses previous experiences to guide future decisions |

### State Representation

AURA considers information such as:

- Task priority
- Task difficulty
- Task status
- Deadline
- Available time
- Previous success rate
- Task information

### Available RL Actions

| Action | Purpose |
|---|---|
| `schedule_task` | Assigns a suitable time slot to a task. |
| `reschedule_task` | Adjusts the existing task schedule. |
| `split_task` | Divides a complex task into smaller subtasks. |
| `increase_duration` | Increases the allocated task duration. |
| `decrease_duration` | Reduces the allocated task duration. |

### Reward Function

| Task Outcome | Reward |
|---|---:|
| Completed | +1.0 |
| Failed | -1.0 |
| Skipped | -0.5 |

```text
Reward(result):

    Completed  →  +1.0
    Failed     →  -1.0
    Skipped    →  -0.5
```

### Learning Cycle

```mermaid
flowchart LR
    S["Task State"] --> A["Select Action"]
    A --> E["Execute Action"]
    E --> F["User Feedback"]
    F --> R["Calculate Reward"]
    R --> X["Store Experience"]
    X --> L["Update Learning"]
    L --> S
```

AURA implements experience-based reinforcement learning and reward-guided action selection.

The current academic implementation does not claim to use deep reinforcement learning or a trained neural-network policy.

---

## 📅 Adaptive Scheduling

The scheduling system considers:

- User availability
- Task duration
- Existing scheduled tasks
- Task difficulty
- Reinforcement learning actions

The current scheduler uses Indian Standard Time.

```text
Timezone: Asia/Kolkata
Default study start: 6:00 PM
Default daily availability: 2 hours
Maximum supported daily window: 4 hours
```

AURA checks existing task schedules to reduce overlapping time slots.

Google Calendar synchronization is available for eligible scheduled tasks through an explicit user action.

---

## 🗄 Database Schema

AURA uses Neon PostgreSQL as its relational database and SQLAlchemy for database operations.

### Main Database Entities

| Entity | Purpose |
|---|---|
| Users | Stores registered user accounts. |
| Goals | Stores user goals and planning requirements. |
| Tasks | Stores generated tasks, subtasks, and schedules. |
| Task Outcomes | Stores user feedback and calculated rewards. |
| Experiences | Stores reinforcement learning experiences. |
| Reflections | Stores AI-generated performance analysis. |
| Google Calendar Connections | Stores encrypted calendar credentials. |

### Entity Relationship Diagram

The following diagram represents the logical relationships between the main database entities.

```mermaid
erDiagram
    USERS ||--o{ GOALS : owns
    USERS ||--o{ TASKS : owns
    USERS ||--o{ TASK_OUTCOMES : submits
    USERS ||--o{ EXPERIENCES : generates
    USERS ||--o{ REFLECTIONS : receives
    USERS ||--o| GOOGLE_CALENDAR_CONNECTIONS : connects

    GOALS o|--o{ TASKS : contains
    TASKS o|--o{ TASKS : parent_of
    TASKS ||--o| TASK_OUTCOMES : receives
    TASKS ||--o{ EXPERIENCES : generates
    TASK_OUTCOMES ||--o| EXPERIENCES : produces

    USERS {
        int id PK
        string name
        string email
    }

    GOALS {
        int id PK
        int user_id FK
        string title
        text description
        string deadline
        string available_time
        string target
        string status
        datetime created_at
    }

    TASKS {
        int id PK
        int user_id
        int goal_id FK
        int parent_task_id
        string title
        text description
        string status
        string priority
        string difficulty
        string rl_action
        json rl_state
        int duration_minutes
        string deadline
        string available_time
        datetime scheduled_at
        datetime completed_at
        datetime created_at
    }

    TASK_OUTCOMES {
        int id PK
        int user_id
        int task_id
        string result
        text feedback
        float reward
        datetime completed_at
        datetime created_at
    }

    EXPERIENCES {
        int id PK
        int user_id
        int task_id
        json state
        string action
        float reward
    }

    REFLECTIONS {
        int id PK
        int user_id
        text summary
        text strengths
        text weaknesses
        text recommendation
    }

    GOOGLE_CALENDAR_CONNECTIONS {
        int user_id
        string calendar_id
    }
```

The diagram is a simplified logical representation rather than a complete physical database definition.

---

## 🖥 Frontend Modules

AURA provides six main authenticated workspace pages along with login and registration.

| Page | Route | Functionality |
|---|---|---|
| Login | `/login` | User authentication |
| Registration | `/signup` | New account creation |
| Dashboard | `/dashboard` | Goals, tasks, rewards, and statistics |
| AI Goals | `/goals` | AI planning and goal progress |
| Tasks | `/tasks` | Task management and RL feedback |
| RL Analytics | `/analytics` | Reward charts and action distribution |
| AI Reflection | `/reflection` | AI-generated recommendations |
| Google Calendar | `/calendar` | Calendar connection and synchronization |

### Frontend Highlights

- Modern dark-themed interface.
- Responsive sidebar navigation.
- Protected application routes.
- Live backend data.
- Interactive charts.
- Task search and filtering.
- Loading and error states.
- Toast notifications.
- Route-based lazy loading.
- Indian Standard Time display.

---

## 📁 Project Structure

```text
AURA/
│
├── backend/
│   ├── api/
│   │   └── calendar_routes.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── create_tables.py
│   │   ├── user_repository.py
│   │   ├── goal_repository.py
│   │   ├── task_repository.py
│   │   ├── outcome_repository.py
│   │   ├── experience_repository.py
│   │   └── reflection_repository.py
│   │
│   ├── graph/
│   │   └── workflow.py
│   │
│   ├── integrations/
│   │   ├── google_calendar.py
│   │   └── calendar_sync.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── goal.py
│   │   ├── task.py
│   │   ├── task_outcome.py
│   │   ├── experience.py
│   │   ├── reflection.py
│   │   └── google_calendar_connection.py
│   │
│   ├── rl/
│   │   ├── action_executor.py
│   │   ├── scheduler.py
│   │   └── scheduling_conflicts.py
│   │
│   ├── conftest.py
│   ├── main.py
│   └── .env
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   │   └── axios.js
│   │   ├── layouts/
│   │   │   └── DashboardLayout.jsx
│   │   ├── pages/
│   │   │   ├── Auth.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Goals.jsx
│   │   │   ├── Tasks.jsx
│   │   │   ├── Analytics.jsx
│   │   │   ├── Reflection.jsx
│   │   │   └── Calendar.jsx
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── requirements.txt
├── .gitignore
└── README.md
```

This is an abbreviated structure showing the main application files. Additional AI, authentication, reinforcement learning, and test modules are omitted for readability.

The `.env` file is local and must not be committed to GitHub.

---

## ⚙ Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- Node.js compatible with the installed Vite version
- npm
- Git
- Neon PostgreSQL account
- LLM provider API credentials
- Google Cloud credentials for optional Calendar integration

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

Replace the URL with the actual repository URL.

### 2. Create Python Virtual Environment

```powershell
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Backend Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file inside the backend directory.

```text
backend/.env
```

Example configuration:

```env
DATABASE_URL=your_neon_postgresql_connection_string

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://127.0.0.1:8000/auth/google/callback
```

Also configure the JWT signing secret, LLM provider API key, and calendar credential encryption key using the exact environment variable names required by the backend configuration.

Never upload real environment variables or credentials to GitHub.

### 5. Initialize the Database

For a new database, review the database initialization script and run:

```bash
python -m backend.database.create_tables
```

Existing databases may require schema updates or migrations before running the latest application.

### 6. Start the Backend

From the root project directory:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Install Frontend Dependencies

Open a separate terminal.

```bash
cd frontend
npm install
```

### 8. Start the Frontend

```bash
npm run dev
```

Open the application:

```text
http://localhost:5173
```

### 9. Create a Production Build

```bash
npm run build
```

The optimized frontend files are generated inside:

```text
frontend/dist/
```

Preview the production build locally:

```bash
npm run preview
```

The backend must remain running. Configure the backend CORS settings for the frontend preview or deployment origin if required.

---

## 🔌 API Endpoints

AURA provides 26 API operations across authentication, goals, tasks, reinforcement learning, analytics, and Google Calendar integration.

### General and Authentication

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend root endpoint |
| POST | `/users` | Register a new user |
| POST | `/login` | Authenticate and obtain JWT |
| GET | `/users/me` | Retrieve current user profile |

### Goal Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/goals` | Generate an AI goal plan |
| GET | `/goals` | Retrieve all user goals |
| GET | `/goals/{goal_id}` | Retrieve a specific goal |
| PATCH | `/goals/{goal_id}` | Update goal information |
| DELETE | `/goals/{goal_id}` | Delete a goal |
| GET | `/goals/{goal_id}/tasks` | Retrieve associated tasks |
| GET | `/goals/{goal_id}/progress` | Retrieve goal progress |

### Task Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Retrieve user tasks |
| GET | `/tasks/{task_id}` | Retrieve a specific task |
| PATCH | `/tasks/{task_id}` | Update task status |
| DELETE | `/tasks/{task_id}` | Delete a task |

### Reinforcement Learning and Reflection

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks/{task_id}/outcome` | Submit task feedback and reward |
| GET | `/outcomes` | Retrieve recorded task outcomes |
| GET | `/reflection` | Generate AI reflection |

### Dashboard and Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | `/dashboard/stats` | Retrieve dashboard statistics |
| GET | `/analytics/rl` | Retrieve RL learning analytics |

### Google Calendar

| Method | Endpoint | Description |
|---|---|---|
| GET | `/auth/google/connect` | Generate Google authorization URL |
| GET | `/auth/google/callback` | Process OAuth authorization |
| GET | `/auth/google/status` | Retrieve connection status |
| DELETE | `/auth/google/disconnect` | Remove local calendar connection |
| POST | `/auth/google/sync/{task_id}` | Synchronize task with Calendar |

---

## 📝 Example API Requests

### Generate an AI Goal

**POST** `/goals`

```json
{
  "user_input": "I want to learn React.js in 15 days. I can study 2 hours daily and my target is to build a responsive web application."
}
```

### Create a Manual Task

**POST** `/tasks`

```json
{
  "title": "Learn React Components",
  "description": "Understand functional components and props."
}
```

### Update Task Status

```http
PATCH /tasks/123?status=in_progress
```

### Submit Task Outcome

**POST** `/tasks/123/outcome`

```json
{
  "result": "completed",
  "feedback": "Completed the task within the allocated time."
}
```

The backend calculates the reward and records the corresponding learning experience.

The task must have an assigned RL action to submit reinforcement learning feedback.

### Authorization Header

Protected endpoints require a valid JWT access token.

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

---

## 📆 Google Calendar Integration

AURA integrates with Google Calendar using OAuth 2.0.

### Configuration

1. Create a project in Google Cloud Console.
2. Enable Google Calendar API.
3. Configure the OAuth consent screen.
4. Create OAuth credentials for a web application.
5. Add the following authorized redirect URI:

```text
http://127.0.0.1:8000/auth/google/callback
```

6. Configure the Google credentials in `backend/.env`.
7. Open the Calendar page in AURA.
8. Connect your Google account.
9. Authorize the required permissions.
10. Refresh the connection status.
11. Synchronize an eligible scheduled task.

### Integration Features

- OAuth authorization with PKCE.
- Encrypted calendar credential storage.
- Credential refresh handling.
- User-specific calendar connections.
- Manual task synchronization.
- Deterministic event identifiers to avoid duplicate events.
- Indian Standard Time support.

---

## 🧪 Testing and Performance

### Backend Testing

Run the automated backend test suite:

```bash
python -m pytest backend -q
```

### Recorded Test Results

```text
77 passed, 2 warnings in 67.62s
```

| Metric | Result |
|---|---:|
| Tests passed | 77 |
| Tests failed | 0 |
| Warnings | 2 |
| Test execution time | 67.62 seconds |

The backend test suite uses isolated test database configurations to avoid modifying production data.

### Frontend Build

```bash
cd frontend
npm run build
```

Recorded optimized build result:

```text
vite v8.4.2 building client environment for production...

✓ 2889 modules transformed.
✓ built in 868ms
```

| Metric | Result |
|---|---:|
| Modules transformed | 2,889 |
| Build errors | 0 |
| Build warnings | 0 |
| Build time | 868 ms |
| Main JavaScript bundle | 346.81 kB |
| Main bundle gzip size | 113.86 kB |

### Frontend Optimization

Route-based lazy loading was implemented to reduce the main JavaScript bundle.

| Metric | Before | After |
|---|---:|---:|
| Main JS bundle | 822.67 kB | 346.81 kB |
| Main JS gzip size | 246.45 kB | 113.86 kB |

**Main JavaScript bundle reduction: 57.84%**

Individual workspace pages are loaded as separate JavaScript chunks when required.

This reduces the initial main bundle size rather than the total size of all application assets.

### Integration Testing

Manual integration testing covers:

- User registration and login.
- Dashboard statistics.
- AI goal generation.
- Goal progress tracking.
- Task creation and status updates.
- RL feedback and reward calculation.
- Analytics visualization.
- AI reflection.
- Google Calendar synchronization.
- Logout and protected routes.

Automated frontend end-to-end tests and dedicated Calendar automated tests are future enhancements.

---

## 📸 Screenshots

### Login Page

<!-- Add login page screenshot here -->

### Dashboard

<!-- Add dashboard screenshot here -->

### AI Goal Planner

<!-- Add goal planner screenshot here -->

### Task Management

<!-- Add task management screenshot here -->

### Reinforcement Learning Analytics

<!-- Add analytics screenshot here -->

### AI Reflection

<!-- Add reflection screenshot here -->

### Google Calendar

<!-- Add calendar screenshot here -->

---

## 🔐 Security

AURA implements several application security measures:

- JWT-based authentication.
- Password hashing.
- User-specific database queries.
- Protected backend API endpoints.
- Protected frontend routes.
- Request validation using Pydantic.
- Encrypted Google Calendar credentials.
- Signed OAuth state and PKCE.
- Duplicate task outcome protection.
- Environment-based credential management.
- Database transaction handling.

### Important Security Note

The current implementation is intended for academic demonstration and development.

Before public production deployment, additional security review is required, including token storage, OAuth state isolation, HTTPS, rate limiting, dependency auditing, and deployment configuration.

---

## ⚠ Current Limitations

- AI-generated plans depend on the availability and quality of the configured LLM service.
- Reinforcement learning performance depends on accumulated user experiences.
- Scheduling currently follows a predefined daily study window.
- Calendar synchronization requires explicit user interaction.
- External Google Calendar busy periods are not included in AURA's scheduling conflict checks.
- Automated frontend testing is not yet implemented.
- Goal editing is available through the backend API but is not exposed in the current frontend.
- Production deployment and security hardening remain future work.

---

## 🚀 Future Scope

- Advanced reinforcement learning algorithms.
- More flexible and personalized scheduling windows.
- Deadline-aware scheduling optimization.
- Automatic Google Calendar synchronization.
- External calendar conflict detection.
- Voice-based interaction.
- Natural language conversational assistant.
- Mobile application development.
- Push notifications and intelligent reminders.
- Advanced productivity analytics.
- Long-term personalized AI memory.
- Automated frontend testing.
- Cloud deployment and CI/CD.
- Improved security and scalability.

---

## 🎓 Academic Project

| Information | Details |
|---|---|
| Project Name | AURA |
| Full Form | Autonomous Reinforcement Learning Based Personal AI Agent |
| Project Type | Major Academic Project |
| Domain | Artificial Intelligence and Full-Stack Development |
| Backend | Python and FastAPI |
| Frontend | React.js and Tailwind CSS |
| Database | Neon PostgreSQL |
| AI Workflow | LangGraph |
| Learning Approach | Reinforcement Learning |
| Institution | UIET, CSJM University, Kanpur |

---

## 👨‍💻 Developer

**Mohit**

Major Project — Artificial Intelligence and Full-Stack Development

University Institute of Engineering and Technology  
Chhatrapati Shahu Ji Maharaj University, Kanpur

<!-- Add your GitHub profile and LinkedIn links here. -->

---

## 🙏 Acknowledgements

Special thanks to the faculty members, project mentors, and open-source communities whose guidance, tools, and documentation supported the development of AURA.

---

## 📌 Conclusion

AURA demonstrates how artificial intelligence, reinforcement learning, and modern full-stack development can be combined to create an adaptive personal productivity assistant.

By integrating natural language goal analysis, intelligent planning, adaptive scheduling, reward-based learning, and AI reflection, AURA provides a foundation for personalized and intelligent task management.

---

<div align="center">

### 🧠 AURA

**Understand. Plan. Decide. Execute. Learn. Improve.**

Made with Python, React, Artificial Intelligence, and Reinforcement Learning.

⭐ Star this repository if you find the project useful.

</div>
