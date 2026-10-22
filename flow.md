             User gives goal
                    ↓
              AURA makes plan
                    ↓
              User follows plan
                    ↓
             AURA observes result
                    ↓
          Was the plan successful?
              ↙            ↘
            YES             NO
             ↓               ↓
        Positive reward   Negative reward
              ↘             ↙
                AURA LEARNS
                    ↓
             Better next plan


File Stru--

AURA/                                                             
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   └── planner.py
│   │
│   ├── graph/
│   │   ├── __init__.py
│   │   └── workflow.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── goal.py
│   │
│   └── config/
│       ├── __init__.py
│       └── settings.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md


backend/
├── agents/
│   ├── planner.py
│   ├── task_agent.py
│   ├── reflection.py
│   ├── rag_agent.py
│   └── tool_agent.py
│
├── rl/
|   ├── __init__.py
│   ├── policy.py
│   ├── reward.py
│   └── state.py
│
├── memory/
├── rag/
├── tools/
├── database/
├── graph/
└── schemas/



git add .
git commit -m "Update AURA"
git push




mohit3@example.com
mypassword123