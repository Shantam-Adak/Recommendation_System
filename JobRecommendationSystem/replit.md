# AI Job Recommender

## Overview

This is an AI-powered job recommendation system built with Streamlit that analyzes resumes and provides personalized career insights. The application extracts text from PDF resumes, uses Google's Gemini AI to analyze skills and experience, identifies skill gaps, and creates career roadmaps. It integrates with job platforms (LinkedIn and Naukri) via Apify to fetch relevant job recommendations based on the user's profile.

**Core Capabilities:**
- PDF resume parsing and text extraction
- AI-powered resume analysis and summarization
- Skill gap identification
- Career roadmap generation
- Job recommendation fetching from LinkedIn and Naukri

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Framework
**Technology:** Streamlit web framework  
**Rationale:** Streamlit provides a rapid development environment for data-centric applications with minimal frontend code. It's ideal for prototyping AI/ML applications with interactive UI components.  
**Trade-offs:** Limited customization compared to full-stack frameworks, but significantly faster development time for MVP and proof-of-concept applications.

### AI/LLM Integration
**Technology:** Google Gemini 2.5 Pro API  
**Rationale:** Gemini provides advanced natural language understanding for resume analysis, skill extraction, and career guidance generation. The API offers high-quality text generation with configurable token limits.  
**Implementation:** Centralized helper function (`ask_gemini`) handles all LLM interactions with configurable prompts and token limits. Error handling includes fallback mechanisms for response parsing.

### PDF Processing
**Technology:** PyMuPDF (fitz)  
**Rationale:** PyMuPDF is a lightweight, fast library for PDF text extraction without requiring external dependencies or heavy frameworks.  
**Implementation:** Stream-based processing allows handling uploaded files directly from Streamlit's file uploader without saving to disk.

### Job Data Aggregation
**Technology:** Apify API client  
**Rationale:** Apify provides pre-built actors (web scrapers) for LinkedIn and Naukri job platforms, eliminating the need to build and maintain custom scrapers. This approach reduces development complexity and handles platform-specific anti-bot mechanisms.  
**Architecture Pattern:** Separate functions for each job platform (`fetch_linkedin_jobs`, `fetch_naukri_jobs`) allow independent scaling and modification of job sources.  
**Pros:** Reliable data extraction, maintained by third-party, handles rate limiting and proxy management.  
**Cons:** Dependency on external service availability and pricing, limited control over scraping logic.

### Configuration Management
**Technology:** python-dotenv for environment variables  
**Rationale:** Secure storage of API keys (Google AI, Apify) outside source code. Follows security best practices for credential management.  
**Required Environment Variables:**
- `GOOGLE_API_KEY` - Google Gemini API authentication
- `APIFY_API_TOKEN` - Apify service authentication

### UI/UX Design Pattern
**Approach:** Sequential workflow with spinner feedback  
**Rationale:** Users upload resume → AI analysis (summary, gaps, roadmap) → optional job search. Each step provides visual feedback through Streamlit spinners and formatted output.  
**Styling:** Custom HTML/CSS injection for result cards with dark backgrounds for better readability.

## External Dependencies

### AI/LLM Services
**Google Generative AI (Gemini 2.5 Pro)**
- **Purpose:** Resume analysis, skill extraction, gap identification, career roadmap generation
- **API Integration:** Via `google-generativeai` Python SDK
- **Configuration:** Requires `GOOGLE_API_KEY` environment variable
- **Token Management:** Configurable max_output_tokens per request (500 for summary, 400 for gaps, variable for roadmap)

### Job Aggregation Platform
**Apify**
- **Purpose:** Job data extraction from LinkedIn and Naukri
- **API Integration:** Via `apify-client` Python SDK
- **Actors Used:**
  - `BHzefUZlZRKWxkTck` - LinkedIn job scraper with residential proxy support
  - `wsrn5gy5C4EDeYCcD` - Naukri job scraper with configurable filters
- **Configuration:** Requires `APIFY_API_TOKEN` environment variable
- **Proxy Strategy:** Residential proxies via Apify for LinkedIn to avoid rate limiting

### Core Libraries
**Streamlit** - Web application framework and UI components  
**PyMuPDF (fitz)** - PDF text extraction and parsing  
**python-dotenv** - Environment variable management for secure configuration

### Future Integration Points
The application structure supports adding:
- Additional job platforms by extending the `job_api.py` module
- Resume storage using database integration
- User authentication for personalized job tracking
- Email notifications for matching jobs