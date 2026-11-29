AI-Powered Multi-Platform Prospect Discovery API
Python Practical Assessment — Dxora Technologies
A FastAPI backend that converts natural-language audience queries into structured prospect records using Gemini and publicly indexed web search results.
Live demo: Swagger UI · Source: GitHub
Project Overview
The application extracts the target audience, interest and geographic constraints from a query, searches across multiple platforms, evaluates candidate relevance, consolidates duplicates and validates available public business contact information.
It is a working assessment prototype, not a verified lead database. Results are supported by search-result evidence, but identities, professional roles and contact ownership are not independently authenticated.
Key Features
Dynamic natural-language query understanding using Gemini.
Nine independent discovery adapters using Serper Search API.
Evidence-based relevance scoring and geographic filtering.
URL validation and cross-platform duplicate consolidation.
Public business email, phone and WhatsApp contact extraction where available.
Asynchronous requests, bounded concurrency, caching, retries and error handling.
Structured JSON responses and interactive Swagger documentation.
Technology Stack
Component	Technology
Language	Python 3.12.1
API	FastAPI, Uvicorn
Data validation	Pydantic
LLM	Gemini 3.5 Flash-Lite, google-genai
Search	Serper Search API
HTTP requests	HTTPX, asyncio
Contact validation	email-validator, phonenumbers
Caching	cachetools
Configuration	python-dotenv
Quick Start
1. Clone the repository
```bash
git clone https://github.com/awala-aishwarya/ai-prospect-discovery.git
cd ai-prospect-discovery
```
2. Install dependencies
Requires Python 3.12, internet access, a Gemini API key and a Serper API key.
Windows PowerShell
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and retry activation.
Linux / macOS
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```
3. Configure environment variables
Open `.env` and replace the credential placeholders with your own keys.
```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
SERPER_API_KEY=your_serper_api_key
APP_HOST=0.0.0.0
APP_PORT=4000
REQUEST_TIMEOUT=15
SEARCH_RESULTS_PER_PLATFORM=10
CACHE_TTL=600
```
The timeout applies to individual external requests, not the complete pipeline. The cache TTL is measured in seconds. Never commit the `.env` file or expose actual API keys.
4. Start the server
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 4000
```
Swagger UI: http://localhost:4000/docs
OpenAPI schema: http://localhost:4000/openapi.json
Open Swagger UI, expand `POST /prospect-discovery`, select Try it out, enter a query and click Execute. Press `Ctrl+C` in the terminal to stop the server.
API Usage
POST `/prospect-discovery`
The endpoint accepts a required natural-language query of 3–500 characters. Queries are trimmed and validated before processing.
Request
```json
{
  "query": "Startup founders in London UK"
}
```
cURL (Bash)
```bash
curl -X POST 'http://localhost:4000/prospect-discovery' \
  -H 'Content-Type: application/json' \
  -d '{"query":"Startup founders in London UK"}'
```
Windows PowerShell
```powershell
Invoke-RestMethod -Method Post `
  -Uri 'http://localhost:4000/prospect-discovery' `
  -ContentType 'application/json' `
  -Body '{"query":"Startup founders in London UK"}'
```
Example response (redacted test format)
```json
{
  "success": true,
  "query": "Startup founders in London UK",
  "total_prospects": 1,
  "prospects": [
    {
      "name": "Prospect 1",
      "location": "London, United Kingdom",
      "social_link": [
        {
          "platform": "LinkedIn",
          "link": "[REDACTED]"
        }
      ]
    }
  ]
}
```
This example illustrates the response structure with identifying details removed. Actual results vary with live search evidence. An empty prospect list is valid when no candidates satisfy the filters. Email addresses, `tel:` phone links and validated `wa.me` URLs are included only when available.
HTTP status	Meaning
200	Discovery completed, potentially with zero matches or partial platform results
422	Invalid request
502	LLM processing failed
500	Discovery pipeline failed
Architecture and Workflow
```text
Natural-language query
        |
        v
Request validation and Gemini intent extraction
        |
        v
Nine platform-specific search adapters (Serper)
        |
        v
Candidate extraction and URL validation
        |
        v
Gemini relevance evaluation
        |
        v
Duplicate consolidation
        |
        v
Public business contact enrichment
        |
        v
Validated JSON response
```
Query understanding
Gemini extracts the interest, audience, city, state, country and target type (individual, business or both). Unknown location fields may remain null. Structured JSON generation and Pydantic validation constrain the output. The LLM interprets the query rather than generating invented prospect identities.
Multi-platform discovery
Each adapter builds its own query using the extracted intent. The search service retrieves organic result titles, URLs and snippets. Initial searches run asynchronously with up to three concurrent adapter operations. Country codes are selected from a supported mapping, with US as the default.
Adapter	Discovery approach
Google	General web search for relevant websites
LinkedIn	Public personal and company profile URLs
X	Public X and Twitter profiles
YouTube	Channel URLs and handles
Instagram	Public profile URLs
Facebook	Public pages and profiles
Threads	Public handles
WhatsApp	Published business contact evidence
Email	Published business email evidence
All nine adapters use Serper, not separate native social-platform APIs. Email and WhatsApp searches supply evidence for contact enrichment rather than standalone prospect identities. Hobby queries prioritize public clubs, communities and creators rather than private individuals. No private account access or messaging is performed.
Candidate validation and relevance
The extraction service removes repeated URLs, rejects malformed or unsupported links and checks platform-specific URL patterns. General website candidates are restricted to root URLs. Candidate titles, snippets and source information are retained internally.
Gemini evaluates candidates in a batch using topic, audience, role and geographic evidence. Candidates must be marked relevant, score at least 0.80 and contain a nonempty name. Location is required when the query specifies geography. Owner and founder queries require role evidence. Scores are model judgments, not calibrated probabilities.
Deduplication and contact enrichment
Exact duplicate URLs are removed. Normalized names and locations are used to consolidate likely matching entities and combine platform links. Selected geographic variants, including DC, NYC, USA, UK and UAE, are normalized. Names alone are not used to merge candidates without locations.
Contact enrichment searches associated website domains for published business contacts. It accepts role-based emails on matching domains, explicitly labeled phone numbers and direct WhatsApp links. Email syntax, international phone format and WhatsApp URL format are validated. Missing contacts are never guessed. The implementation uses search snippets rather than direct contact-page crawling.
Project Structure
```text
ai-prospect-discovery/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── platforms/       # Nine discovery adapters and shared base
│   ├── services/        # LLM, search and processing pipeline
│   └── utils/           # URL and contact validators
├── test_results/        # Redacted functional test responses
├── .env.example
├── .gitignore
├── requirements.txt
├── LLM_COMPARISON.md
└── README.md
```
The service layer separates query understanding, search, platform orchestration, extraction, relevance evaluation, deduplication, contact enrichment and end-to-end coordination. FastAPI handles the HTTP interface and Pydantic handles data schemas.
Reliability and Security
Query interpretations and search results use in-memory caches with a 600-second TTL. The final response itself is not cached. Bounded concurrency reduces sequential waiting, while batched candidate evaluation avoids separate LLM calls for every candidate.
Search requests use configurable timeouts and up to three attempts for temporary failures, rate limits and server errors, with exponential backoff. Individual adapter failures are isolated; failure of every adapter produces an error. Invalid LLM responses also produce controlled errors.
Credentials are loaded from environment variables. Local secrets, virtual environments and generated caches are excluded by `.gitignore`. The prototype does not include authentication, per-client rate limiting or a global request deadline. Public deployment requires careful monitoring of provider quotas and costs.
Functional Testing
All five mandatory assessment queries were executed locally through Swagger UI on November 28, 2026.
Test query	Initial records	Final records	HTTP
Football lovers in Washington DC in USA	11	7	200
Digital marketing agency owners in New York USA	9	2	200
Startup founders in London UK	4	1	200
Cricket lovers in Ahmedabad India	3	1	200
Restaurant owners in Dubai UAE	5	2	200
Total	32	13	5/5 successful
The final runs produced 13 records and 18 platform/contact links, including three phone links. No real email or WhatsApp links were returned. The football test demonstrated cross-platform consolidation and phone extraction; the other tests demonstrated selective profile discovery with limited coverage.
The reduction from 32 to 13 records (59.4%) reflects more selective filtering across live searches, not a measured improvement in accuracy. Separate synthetic development checks exercised URL, email, phone and WhatsApp validation and duplicate consolidation. No completed automated test suite or formal accuracy benchmark is claimed.
Saved test responses
The test_results/ directory contains five redacted JSON responses. Names and links were redacted before publication; queries, locations, counts and platform labels are preserved. Original responses are retained privately.
Additional verification — November 29, 2026
A repeated Washington DC football query returned HTTP 200. All nine adapters completed successfully, producing 72 raw results, 24 filtered candidates and one final prospect. Threads returned no search results. Two Gemini requests and nine Serper requests succeeded.
The logged processing interval was approximately 21.5 seconds. This is one observed execution, not a latency benchmark. The changed result count demonstrates the variability of live discovery and strict relevance filtering.
LLM Selection and Development Decisions
Gemini 3.5 Flash-Lite was selected after the initially configured Gemini model returned an availability error. It successfully supported structured intent extraction and batched relevance evaluation with the available credentials. The model ID remains configurable.
During development, search queries were refined, geographic normalization was improved and the relevance threshold was increased from 0.70 to 0.80. Targeted business-domain searches were added to improve contact coverage. These decisions favor evidence and selectivity over result volume.
See LLM_COMPARISON.md for the separate model comparison, token and cost estimates, optimization strategies and proposed fallback approach. Only Gemini was integrated and tested; automatic cross-provider fallback is not implemented.
Limitations
Discovery depends on public indexing, search ranking, snippets and provider quotas.
Profile authenticity, professional roles and contact ownership are not independently verified.
Strict filtering can exclude legitimate prospects, and results can vary across requests.
Name/location matching is heuristic; URL normalization standardizes links to HTTPS.
Contact enrichment is limited to associated website domains and available search evidence.
Source evidence, relevance scores and platform failure metadata are retained internally rather than exposed in the public response.
Future improvements include labeled relevance evaluation, stronger source attribution, authorized native platform integrations, improved identity resolution and production access controls. A frontend, persistent database and multi-provider integration were intentionally excluded from the current assessment scope.
Deployment
The application is deployed on Render and can be tested without local installation.
Live API documentation: Swagger UI
POST endpoint: `https://ai-prospect-discovery-6bhc.onrender.com/prospect-discovery`
OpenAPI schema: View schema
Cloud verification — November 29, 2026
The deployed Swagger UI loaded successfully. A POST request using `Startup founders in London UK` returned HTTP 200, `success: true`, and one prospect with a LinkedIn link. This confirms functional cloud execution, not independently verified founder status.
Hosting configuration
The service uses Render's free Python web service, GitHub main branch, FastAPI and Uvicorn. Python 3.12.1 was selected in the deployment configuration.
Build command
```bash
pip install -r requirements.txt
```
Start command
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```
Credentials are configured through Render environment variables, not committed to GitHub. The free instance may experience cold-start delays. The root URL has no homepage route; use `/docs` for the interactive demonstration. The public endpoint is unauthenticated and can consume external API credits, so provider usage limits and monitoring are important during evaluation.
Conclusion
The project demonstrates an end-to-end workflow from natural-language interpretation to multi-platform search, relevance assessment, consolidation, contact enrichment and structured API responses. All five required local queries and one additional cloud test executed successfully, with documented limitations in discovery coverage and independent verification.