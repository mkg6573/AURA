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


mohit3@example.com
mypassword123