# Example Project - Replace with Your Own Specification

> This is a placeholder. Replace this file with your own project spec before running the harness.

## Project Type
web-app

## Overview

Describe what the project does, who it's for, and the core value proposition.

## Technology Stack

- **Frontend**: React + Vite + Tailwind CSS
- **Backend**: Node.js + Express
- **Database**: SQLite (better-sqlite3)
- **Ports**: Frontend on 3000, Backend on 3001
- **Package Manager**: npm
- **Key Libraries**: [list specific libraries]

## Core Features

### Feature 1: Example Feature
- Describe what it does
- Input: what the user provides
- Output: what the user sees
- Edge cases: empty state, error state
- Acceptance criteria: exact conditions for "done"

### Feature 2: Another Feature
- ...

## Database Schema

### users
| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | |
| name | TEXT | NOT NULL | Max 100 chars |
| email | TEXT | UNIQUE, NOT NULL | Validated format |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | |

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login with email/password
  - Body: `{ "email": "string", "password": "string" }`
  - Success: `200 { "token": "..." }`
  - Error: `401 { "error": "Invalid credentials" }`

### Resources
- `GET /api/items` - List all items
  - Query: `?page=1&limit=20`
  - Success: `200 { "data": [...], "total": 42 }`
- `POST /api/items` - Create item
- `PUT /api/items/:id` - Update item
- `DELETE /api/items/:id` - Delete item

## UI Layout

### Main Layout
- Left sidebar: navigation
- Center: main content area
- Right panel: details (optional)

### Responsive Behavior
- Desktop (>1024px): full sidebar
- Mobile (<768px): hamburger menu

### Design System
- Primary color: #3B82F6 (blue)
- Font: Inter, system-ui, sans-serif
- Dark mode support: yes

## Success Criteria

### Functional
- All CRUD operations work end-to-end
- Data persists across page refreshes

### Visual
- Responsive on mobile/tablet/desktop
- Consistent spacing and alignment

### Technical
- Zero console errors
- Clean, polished UI
