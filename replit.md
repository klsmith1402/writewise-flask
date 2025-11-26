# WriteWise - AI Writing Coach

## Overview
WriteWise is a Flask web application that uses OpenAI's GPT-4o-mini model to improve writing. The app provides:

**Writing Coach** (`/`):
- **Clarity Mode**: Improves grammar, clarity, and flow without changing the meaning
- **Natural Mode**: Makes text sound more natural and human by varying sentence length and reducing repetition

**Outline Generator** (`/outline`):
- Generates thesis statements and structured outlines for assignments
- Saves generated content to the database as Projects

## Current State
The application is fully functional and running on port 5000. The Flask server is configured to accept connections from all hosts (0.0.0.0) to work properly in the Replit environment.

## Recent Changes (November 26, 2025)
- Installed Python 3.11 and dependencies (Flask, openai, python-dotenv, flask-sqlalchemy)
- Created main.py with Flask app and OpenAI integration
- Implemented two helper functions: `improve_clarity()` and `make_more_natural()`
- Created templates/index.html with responsive UI and embedded CSS
- Added error handling for missing OPENAI_API_KEY
- Configured .gitignore for Python projects
- Set up Flask workflow to run on port 5000
- Added SQLite database with SQLAlchemy (writewise.db)
- Created Project model for storing writing projects

## Project Architecture

### Backend (main.py)
- Flask web server running on port 5000
- SQLAlchemy with SQLite database (instance/writewise.db)
- OpenAI client initialization with graceful error handling
- Two AI improvement functions that call GPT-4o-mini
- Single route (`/`) that handles both GET and POST requests
- Error messages displayed when API key is missing or API calls fail

### Database (SQLite with SQLAlchemy)
- **Project Model**:
  - `id` (Integer, primary key)
  - `title` (String, required)
  - `assignment_prompt` (Text) - instructions for the assignment
  - `thesis` (Text) - generated thesis statement
  - `outline` (Text) - generated outline text
  - `created_at` (DateTime, auto-set on creation)
  - `updated_at` (DateTime, auto-updated on changes)
- Tables are automatically created on app startup

### Frontend (templates/index.html)
- Clean, centered layout with max-width of 800px
- Large textarea for text input
- Two submit buttons for different improvement modes
- Conditional display of suggestion results in a styled box
- Responsive design with modern styling

### Dependencies
- **Flask**: Web framework for Python
- **Flask-SQLAlchemy**: SQLAlchemy integration for Flask
- **openai**: Official OpenAI Python library
- **python-dotenv**: Environment variable management

## Environment Variables
- **OPENAI_API_KEY** (required): OpenAI API key for GPT-4o-mini access
  - Should be set in Replit Secrets
  - App will run without it but show error messages when trying to improve text

## Running the Application
The Flask server is configured to run automatically via the workflow:
- Command: `python main.py`
- Port: 5000
- Debug mode: Disabled for security

## Next Steps
1. Build UI to manage Projects (create, edit, view)
2. Consider adding writing history to track improvements
3. Implement side-by-side comparison view
4. Add additional improvement modes (conciseness, formality, tone)
5. Display word count and readability metrics
