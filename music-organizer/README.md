# 🎵 Music Organizer – AI-Powered Music Management

An AI-powered music organization application built with Python, LangChain, and Google Gemini. It helps users scan local music folders, extract audio metadata, generate audio fingerprints, search songs using natural language, and organize selected songs into folders.

## 🚀 Project Overview

Music Organizer aims to simplify managing large music collections using Agentic AI.

Instead of manually searching through hundreds of audio files, users can interact with an AI agent through a CLI and describe the songs they want.

For example:

- Find romantic Malayalam songs.
- Find songs by a particular artist.
- Find songs from the 2000s.
- Group peaceful and relaxing songs.
- Organize selected songs into a new folder.

The AI agent uses Python tools to interact with the local filesystem and PostgreSQL database.

## ✨ Planned Features

### 1. Music Folder Scanning
- Select a local music folder using a folder picker.
- Recursively scan nested directories.
- Identify supported audio files.
- Detect new, modified, and previously scanned files.
- Avoid unnecessary reprocessing of unchanged files.

### 2. Audio Metadata Extraction
Extract available metadata from audio files, including:

- Title
- Artist
- Album
- Genre
- Duration
- Bitrate
- Sample rate
- Track number
- Release year

### 3. Audio Fingerprinting
- Generate audio fingerprints using Chromaprint.
- Use AcoustID to identify matching recordings.
- Retrieve additional recording information through MusicBrainz.
- Support duplicate and recording identification.

### 4. AI-Powered Music Search
Use natural-language queries to search the music collection.

Examples:

- Find romantic Malayalam songs.
- Find songs from the 1990s.
- Find songs by a particular artist.
- Find peaceful instrumental music.

### 5. Music Organization
- Display matching songs in the CLI.
- Allow users to select individual songs.
- Select a destination folder.
- Create logical song groups.
- Copy or move selected songs after user confirmation.

### 6. Intelligent Agent Workflow
- Use Gemini to understand user requests.
- Use LangChain for agent creation and tool calling.
- Allow the agent to choose appropriate tools.
- Use LangGraph for controlled workflows when needed.
- Implement validation and human approval for sensitive file operations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| uv | Python project and dependency management |
| LangChain | Agent development and tool calling |
| Google Gemini | Language model |
| LangGraph | Agent workflow orchestration |
| PostgreSQL | Music metadata storage |
| Mutagen | Audio metadata extraction |
| Chromaprint | Audio fingerprint generation |
| AcoustID | Audio recording identification |
| MusicBrainz | Music information retrieval |
| Pydantic | Data and tool argument validation |
| Tkinter | Folder selection dialog |
| Typer | CLI development |

## 🏗️ Project Architecture

```text
User
  |
  v
CLI Application
  |
  v
Gemini Agent (LangChain)
  |
  v
Tool Calling
  |
  +---------------------+
  |                     |
  v                     v
Folder Tools        Search Tools
  |                     |
  v                     v
Audio Processing    PostgreSQL
  |
  +---------------------+
  |
  v
Metadata Extraction
  |
  v
Fingerprint Generation
  |
  v
PostgreSQL
  |
  v
Music Organization
  |
  v
Local Music Folders
```

## 📂 Project Structure

```text
music-organizer/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   └── tools.py
│   │
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── menu.py
│   │   ├── folder_picker.py
│   │   └── song_selector.py
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── folder_tools.py
│   │   ├── metadata_tools.py
│   │   ├── fingerprint_tools.py
│   │   ├── search_tools.py
│   │   └── file_tools.py
│   │
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── scanner.py
│   │   ├── metadata.py
│   │   └── fingerprint.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   ├── songs_repository.py
│   │   ├── groups_repository.py
│   │   └── migrations/
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── scan_service.py
│   │   ├── search_service.py
│   │   └── organization_service.py
│   │
│   └── config/
│       ├── __init__.py
│       └── settings.py
│
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.11+
- uv
- PostgreSQL
- Google Gemini API key

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd music-organizer
```

### 2. Create a virtual environment

```bash
uv venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
uv add langchain langchain-core langchain-google-genai
uv add mutagen psycopg python-dotenv pydantic typer
```

Additional audio fingerprinting dependencies can be installed when implementing that feature.

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GOOGLE_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql://username:password@localhost:5432/music_organizer
```

Never commit your `.env` file or expose API keys.

### 5. Run the application

```bash
uv run python -m app.main
```

## 🔄 Expected Application Workflow

1. User selects a music folder.
2. AI agent checks whether the folder has already been indexed.
3. Agent invokes the required scanning and audio-processing tools.
4. Metadata and fingerprints are stored in PostgreSQL.
5. User searches for songs using natural language.
6. Agent retrieves matching songs from the database.
7. User selects the songs they want.
8. User chooses a destination folder.
9. Agent requests confirmation before copying or moving files.
10. Selected songs are organized into the destination folder.

## 🗄️ Database Design (Planned)

### Songs

Stores information about individual audio files.

- id
- file_path
- title
- artist
- album
- genre
- language
- duration
- fingerprint
- file_size
- modified_at
- scanned_at

### Music Folders

Tracks indexed music directories and their scan information.

- id
- folder_path
- last_scanned_at
- scan_status

### Groups

Stores user-created music groups.

- id
- name
- description
- created_at

### Group Songs

Maintains the relationship between songs and groups.

- group_id
- song_id

A song can belong to multiple groups.

## 🔐 Safety and Reliability

- Validate filesystem paths before performing operations.
- Restrict file operations to approved locations.
- Ask for user confirmation before copying or moving songs.
- Prevent accidental overwrites.
- Track scanning status and handle processing failures.
- Avoid regenerating fingerprints for unchanged files.
- Keep original music files untouched during indexing.

## 📌 Development Status

**Status: Planning / Initial Development**

The project is being developed incrementally, starting with the Python application structure, folder scanning, metadata extraction, database integration, and agentic tool calling.

Future improvements include LangGraph workflows, semantic music search, guardrails, and agent evaluations.

## 🎯 Project Goal

Build a practical Agentic AI application that combines LLMs, tool calling, audio processing, database retrieval, and controlled filesystem operations to make local music management intelligent and convenient.
