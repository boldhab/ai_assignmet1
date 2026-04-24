# Job Candidate Matcher (Utility-Based Agent)

A Python application that ranks job candidates using a utility-based scoring model.

## System Overview

The Job Candidate Matcher is a decision-support system that evaluates and ranks candidates using a weighted utility function. It combines:
- A GUI workflow (Tkinter) for interactive use
- A CLI fallback mode for environments without Tkinter

The system helps recruiters or hiring managers compare multiple applicants in a consistent and explainable way.

## Objective

The main objective is to select the most suitable candidate(s) based on configurable employer priorities such as skills, experience, communication quality, and salary expectation.

Specific goals:
- Normalize candidate data into comparable scores
- Apply weighted preferences from the employer
- Produce ranked output for all candidates
- Highlight best candidate and top 3 candidates

## System Component

The system contains the following major components:
- Input Component: collects employer preferences and candidate information
- Scoring Engine: computes utility scores using the weighted model
- Ranking Component: sorts candidates by score (descending)
- Presentation Component: displays candidate tables and ranking results
- Fallback Component: runs terminal mode if GUI dependencies are unavailable

The project includes:
- A Tkinter GUI for adding candidates and viewing ranked results.
- An automatic CLI fallback if Tkinter is not available.

## Working Principle

1. User enters employer preferences and candidate data.
2. System normalizes each candidate attribute into sub-scores.
3. Utility score is calculated as weighted sum of sub-scores.
4. Candidates are ranked from highest to lowest score.
5. UI can display all ranked candidates or top 3 candidates.

## Internal Module

Main internal modules inside `4.py`:
- Utility Logic Module:
  - `compute_utility(candidate, prefs)`
  - `utility_based_agent(candidate_list, prefs)`
- CLI Module:
  - `run_cli_fallback()` for terminal interaction
- GUI Helper Module:
  - Styled widgets and section helpers
- Application Module:
  - `CandidateMatcherApp` with handlers for add, clear, rank all, and top 3

## Environment Property

- Language: Python 3
- UI Library: Tkinter / ttk
- OS Support: Cross-platform (Linux, macOS, Windows)
- Runtime Mode:
  - GUI mode if Tkinter is available
  - CLI mode if Tkinter is unavailable

## Features Implemented

- Add candidate data:
  - Name
  - Skills match (0-100)
  - Experience (years)
  - Communication (0-10)
  - Expected salary
- Configure employer preferences:
  - Target experience
  - Maximum salary budget
  - Weights for skills, experience, communication, and salary
- Show all ranked candidates (highest utility score first)
- Choose best top 3 candidates by rank
- Display all added candidates in the UI table

## Advantage and Limitation

Advantages:
- Simple and fast candidate comparison
- Transparent ranking logic with configurable weights
- Works in both GUI and CLI environments
- Supports both full ranking and top-3 shortlisting

Limitations:
- Utility model is heuristic, not machine-learning based
- Result quality depends on manually chosen weights
- Limited validation of preference constraints (for example, weight sum)
- Single-file implementation can become harder to maintain at larger scale

## Scoring Logic

Each candidate gets a utility score in the range [0, 1] using weighted factors:

- Skills score: `skills_match / 100`
- Experience score: based on distance from target experience
- Communication score: `communication / 10`
- Salary score:
  - Better if within budget
  - Penalized if above budget

Final utility is the weighted sum of these scores.

## Requirements

- Python 3.8+
- Tkinter (optional but recommended for GUI)

## Run

From the project folder:

```bash
python3 4.py
```

## How To Use (GUI)

1. Launch the app.
2. Set employer preferences (or keep defaults).
3. Enter candidate details and click Add Candidate.
4. Repeat for all candidates.
5. Click Show All Ranked Candidates to rank everyone.
6. Click Choose Best Candidate (Top 3) to show the top 3 by score.

## CLI Fallback

If Tkinter is not installed, the program switches to terminal mode automatically.
You can still enter candidates and get ranking output in the console.

## Project Structure

- `4.py` - Main application (logic + GUI + CLI fallback)

## Notes

- Weight fields are user-defined and are applied directly.
- For best interpretability, use weights that sum to 1.0.
