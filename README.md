# AutoOps - Agentic Operations Platform

AutoOps is an AI-powered operations platform that automates business workflows using a Plan → Execute → Evaluate → Learn pipeline.

## Features

- **Goal-Based Automation**: Simply describe what you want to accomplish
- **Intelligent Planning**: AI generates structured plans to achieve your goals
- **Automated Execution**: Integrates with Gmail, Google Sheets, and more
- **Continuous Learning**: Improves over time based on execution results
- **Modern UI**: Clean, responsive interface built with Next.js and Tailwind CSS

## Project Structure

```
autoops/
├── backend/               # FastAPI backend
│   ├── app/
│   │   ├── main.py        # Main application entry point
│   │   ├── models/        # Database models and schemas
│   │   ├── routes/        # API endpoints
│   │   ├── services/      # Business logic
│   │   └── utils/         # Utility functions
│   ├── .env               # Environment variables
│   └── requirements.txt   # Python dependencies
└── frontend/              # Next.js frontend
    ├── app/               # Next.js app directory
    ├── components/        # React components
    └── lib/               # Utility functions
```

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- MongoDB Atlas account
- Groq API key
- Google API credentials (for Gmail and Sheets integration)

### Backend Setup

1. Navigate to the backend directory:
   ```
   cd backend
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Fill in your MongoDB URI, Groq API key, and Google API credentials

4. Start the backend server:
   ```
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Start the development server:
   ```
   npm run dev
   ```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Usage

1. Enter your goal in the input field (e.g., "Send a weekly sales report to the team via email")
2. Click "Run AutoOps"
3. The system will:
   - Generate a plan
   - Execute each step
   - Evaluate the results
   - Learn from the execution

## API Endpoints

- `POST /api/run`: Run the full AutoOps pipeline
- `POST /api/plan`: Generate a plan for a goal
- `POST /api/execute`: Execute a plan
- `POST /api/evaluate`: Evaluate execution results
- `POST /api/learn`: Learn from evaluation results

## Technologies Used

- **Backend**: FastAPI, MongoDB, Groq LLM
- **Frontend**: Next.js, Tailwind CSS, shadcn/ui
- **Integrations**: Gmail API, Google Sheets API
- **Machine Learning**: scikit-learn for trend analysis

## License

MIT