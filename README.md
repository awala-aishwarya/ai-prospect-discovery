AI-Powered Multi-Platform Prospect Discovery API
Python practical assessment for Dxora Technologies.
1. Project overview
This project is a FastAPI backend that accepts a natural-language description of a target audience and returns a structured list of potential prospects discovered from publicly indexed web content. Instead of requiring users to manually construct search keywords for each platform, the application extracts the topic, audience and geographic constraints using an LLM, performs independent platform-specific searches, evaluates the returned evidence and consolidates relevant results.
The goal is to reduce manual discovery effort while avoiding invented profiles and contact details. The application is a working assessment prototype, not a verified lead database. Its output represents candidates supported by search-result evidence rather than independently authenticated identities.
Scope
The implementation covers natural-language query understanding, nine discovery adapters, relevance evaluation, duplicate consolidation, URL and contact validation, business contact enrichment and structured JSON responses. It also includes asynchronous requests, caching, retries and error handling. A frontend, persistent database and multi-provider LLM integration were intentionally excluded to keep the implementation within the assessment scope.
2. Technology stack
Component	Technology
Language	Python 3.12.1
REST API	FastAPI, Uvicorn
Data schemas	Pydantic
LLM	Gemini 3.5 Flash-Lite
LLM SDK	google-genai
Search provider	Serper Search API
HTTP client	HTTPX
Contact validation	email-validator, phonenumbers
Caching	cachetools
Configuration	python-dotenv
Development	VS Code, Windows PowerShell
3. Installation and local execution
Prerequisites
Python 3.12, internet access, a Gemini API key and a Serper API key are required. Obtain credentials from the respective providers and keep them private.
Open a terminal in the repository root. On Windows PowerShell:
```powershell
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
On Linux or macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` and supply your own credentials. The following values describe the application configuration:
```dotenv
GEMINI_API_KEY=your_gemini_key
GEMINI_MODEL=gemini-3.5-flash-lite
SERPER_API_KEY=your_serper_key
APP_HOST=0.0.0.0
APP_PORT=4000
REQUEST_TIMEOUT=15
SEARCH_RESULTS_PER_PLATFORM=10
CACHE_TTL=600
```
`REQUEST_TIMEOUT` is in seconds and applies to individual external requests, not the entire discovery pipeline. `SEARCH_RESULTS_PER_PLATFORM` controls the requested result limit for each initial search. `CACHE_TTL` controls cache expiration in seconds. The model can be changed to another compatible Gemini model through configuration.
Start the server:
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 4000
```
Interactive API documentation: http://localhost:4000/docs
OpenAPI schema: http://localhost:4000/openapi.json
4. API contract
POST /prospect-discovery
The endpoint accepts JSON with a required `query` string of 3–500 characters. The query is trimmed and validated before processing. Geographic constraints and audience information are extracted dynamically; the five assessment queries are not hardcoded responses.
Example request:
```json
{
  "query": "Startup founders in London UK"
}
```
Using cURL:
```bash
curl -X POST 'http://localhost:4000/prospect-discovery' \
  -H 'Content-Type: application/json' \
  -d '{"query":"Startup founders in London UK"}'
```
Using Windows PowerShell:
```powershell
Invoke-RestMethod -Method Post `
  -Uri 'http://localhost:4000/prospect-discovery' `
  -ContentType 'application/json' `
  -Body '{"query":"Startup founders in London UK"}'
```
Response format
The response includes a success flag, the original query, the number of consolidated prospects and a list of prospect objects. Each prospect contains a name, an optional location and a list of platform/link pairs.
The following is an illustrative response with identifying details replaced, not a live discovery result:
```json
{
  "success": true,
  "query": "Startup founders in London UK",
  "total_prospects": 1,
  "prospects": [
    {
      "name": "Example founder",
      "location": "London, United Kingdom",
      "social_link": [
        {
          "platform": "LinkedIn",
          "link": "https://linkedin.com/in/example-profile"
        }
      ]
    }
  ]
}
```
An empty result list is valid when no candidates meet the filtering criteria. Email values are represented as email addresses, phone values as `tel:` links and WhatsApp values as validated `wa.me` URLs when available. Missing contacts are not fabricated.
Status	Meaning
200	Discovery completed, possibly with zero matches or partial platform results
422	Request validation failed
502	LLM processing failed
500	Discovery pipeline failed
5. Architecture and processing workflow
The application uses a modular service architecture. FastAPI handles the HTTP interface, while the discovery service coordinates the processing stages. Platform adapters are separated from LLM processing and deterministic validation so that individual components can be modified without rewriting the endpoint.
Stage 1: Request validation
`app/main.py` defines the endpoint and delegates processing to the discovery service. `app/schemas.py` defines the request, search intent, location, social link, prospect and response models. Pydantic validates incoming requests and outgoing structured data.
Stage 2: Natural-language query understanding
`query_service.py` sends the query to Gemini through `llm_service.py`. The prompt asks the model to extract the interest, audience, city, state, country and target type. Unknown location fields can remain null. The target type is restricted to individual, business or both. The query is treated as input data rather than instructions to override the extraction task.
For example, the football query produced the following structured intent during development:
```json
{
  "interest": "Football",
  "audience": "Football lovers",
  "location": {
    "city": "Washington D.C.",
    "state": "District of Columbia",
    "country": "United States"
  },
  "target_type": "individual"
}
```
The query service caches normalized query interpretations. Gemini uses JSON response schemas and Pydantic validates the returned content. The LLM does not directly invent a list of prospects.
Stage 3: Independent platform discovery
`prospect_service.py` coordinates nine adapters using `asyncio.gather` and a semaphore that permits up to three concurrent adapter operations. Each adapter constructs a search query from the extracted audience, interest and location. The base adapter selects a search country code from the extracted country, defaulting to US when no supported mapping is available.
Hobby-oriented queries are expanded toward public clubs, communities, supporters and creators. This is a deliberate scope decision to avoid collecting contact details of ordinary private individuals.
`search_service.py` sends requests to Serper using HTTPX. It extracts organic result titles, links and snippets. Adapter results retain platform and search-query information internally for processing. The public response does not expose full evidence or platform failure metadata.
6. Platform discovery methods
All nine adapters use the authorized Serper search interface. They are independent query-building modules, not nine separate native social-network API integrations.
Adapter	Search approach
Google	General web search for relevant websites
LinkedIn	Domain-filtered personal and company profiles
X	Domain-filtered X and Twitter profiles
YouTube	Channel URLs and public handles
Instagram	Domain-filtered public profiles
Facebook	Domain-filtered public pages and profiles
Threads	Domain-filtered public handles
WhatsApp	Searches for published business contact evidence
Email	Searches for published business email evidence
The Email and WhatsApp adapters supply search evidence rather than creating standalone prospect identities. Their results are considered during business contact enrichment. No private account access, authenticated social scraping or messaging is performed.
Stage 4: Candidate extraction and URL validation
`extraction_service.py` converts raw search results into candidate records. It removes repeated URLs, rejects empty titles and unsupported URL types, and identifies the actual platform from the URL domain. The candidate retains its title, URL, snippet, source and search query for internal relevance processing.
`utils/validators.py` normalizes URLs, rejects malformed links and unsupported schemes, and checks platform-specific path patterns. For example, LinkedIn profile/company paths and YouTube channel/handle paths are accepted, whereas video pages and generic search-engine result URLs are rejected. General website candidates are restricted to root URLs. URL normalization currently standardizes links to HTTPS, which can affect websites without HTTPS support.
These checks establish format and expected page type, not live availability or profile authenticity.
Stage 5: Evidence-based relevance evaluation
`relevance_service.py` sends candidate IDs, titles, URLs, snippets and platform names to Gemini together with the extracted search intent. The model returns structured evaluations containing a candidate ID, name, location, relevance decision, score and reason.
The evaluation considers topic alignment, audience or role, geographic evidence and entity type. Owner and founder queries require role evidence rather than accepting generic organizations. Hobby queries prioritize public-facing entities. Candidates with contradictory or insufficient geographic evidence are instructed to be rejected.
The application retains candidates marked relevant with a score of at least 0.80, a nonempty name and a location when geographic constraints are present. The score is an LLM judgment, not a calibrated probability. The stricter threshold favors selectivity and can reduce recall.
Stage 6: Duplicate consolidation
`deduplication_service.py` removes exact duplicate URLs and groups candidates using normalized names and locations. Normalization uses Unicode normalization, case folding, punctuation handling and whitespace cleanup. Location normalization handles selected abbreviations and variants such as DC, USA, UK, UAE and NYC.
When matching name and location keys are available, platform links are combined into a single prospect. Candidates without a location are not merged using names alone. This conservative heuristic reduces obvious duplicates but cannot establish account ownership; it may miss aliases or merge different entities with identical names and locations.
Stage 7: Business contact enrichment
`contact_service.py` identifies business website domains already associated with consolidated prospects. It checks existing search snippets and performs additional domain-restricted searches for contact, email, telephone, reservations and WhatsApp information.
The extraction logic accepts role-based email addresses on associated domains, explicitly labeled phone numbers and direct WhatsApp links. It does not guess email addresses or derive private contact details from names. Phone numbers are normalized to international E.164 format using `phonenumbers`; email syntax is checked without deliverability testing; WhatsApp links are validated against the expected international-number format.
Contact enrichment is limited to prospects with an associated website domain. It uses search snippets, not direct contact-page crawling. The returned contact information may be incomplete or outdated and is not independently verified.
Stage 8: Response generation
`discovery_service.py` orchestrates the stages and returns a `DiscoveryResponse` with the final prospect count and consolidated records. The service logs raw result counts, platform status, filtered candidate counts, relevant candidate counts and final record counts. FastAPI serializes the validated response to JSON.
7. Reliability, performance and security
Query and search caches use an in-memory TTL of 600 seconds. Repeated requests can reuse query interpretations and search results; the complete response is not cached.
Initial platform discovery and contact enrichment use bounded concurrency. This reduces unnecessary sequential waiting without issuing unlimited parallel requests.
External requests use a configurable 15-second timeout. Search requests retry temporary failures, HTTP 429 and server errors up to three attempts with exponential backoff.
Platform failures are isolated. Discovery can continue with successful adapters; if every adapter fails, the pipeline returns an error.
LLM responses are validated against Pydantic schemas. Invalid or unavailable LLM responses produce controlled errors rather than invented results.
Candidate filtering occurs before LLM relevance evaluation, reducing the number of unnecessary tokens. Candidate evaluations are batched instead of making one LLM call per candidate.
Credentials are loaded from `.env`; `.env.example` contains placeholders. The `.gitignore` excludes local credentials, virtual environments and generated cache files.
The current prototype does not implement authentication, application-level per-client rate limits or a global request deadline. Public deployment should use controlled access and provider quota limits to prevent abuse and unexpected costs.
8. Project organization
The following file inventory describes the implemented modules without relying on nested diagrams.
Application entry points
`app/main.py` — FastAPI endpoint and HTTP error handling.
`app/config.py` — environment configuration and credential checks.
`app/schemas.py` — request, intent and response models.
Platform adapters (`app/platforms/`)
`base.py`, `google.py`, `linkedin.py`, `x_platform.py`, `youtube.py`, `instagram.py`, `facebook.py`, `threads.py`, `whatsapp.py`, `email.py`.
Processing services (`app/services/`)
`llm_service.py` — asynchronous Gemini integration and structured generation.
`query_service.py` — intent extraction and query caching.
`search_service.py` — Serper requests, search caching and retries.
`prospect_service.py` — concurrent platform orchestration.
`extraction_service.py` — candidate extraction and URL filtering.
`relevance_service.py` — LLM-based relevance assessment.
`deduplication_service.py` — identity consolidation.
`contact_service.py` — business contact enrichment.
`discovery_service.py` — end-to-end pipeline coordination.
Supporting files
`app/utils/validators.py` — URL and contact validation helpers.
`requirements.txt` — Python dependencies.
`.env.example` — configuration template.
`.gitignore` — excluded local and sensitive files.
`tests/` — reserved for automated tests; no completed automated suite is claimed.
`test_results/` — locally saved functional test responses.
`LLM_COMPARISON.md` — model research and cost analysis.
`README.md` — setup, API usage and implementation documentation.
9. Development decisions and challenges
During integration, the initially configured Gemini model returned an availability error for the developer account. The application was switched to `gemini-3.5-flash-lite`, which successfully generated structured query interpretations and relevance evaluations. Keeping the model ID configurable avoided hardcoding the provider choice throughout the application.
Initial search runs returned duplicate organization records, generic agencies for owner queries and results with incomplete geographic evidence. To address these issues, the search query builder was refined, selected location variants were normalized, and the relevance prompt was updated to require stronger role and location evidence. The relevance threshold was increased from 0.70 to 0.80.
The initial contact enrichment approach relied on existing search snippets. Targeted business-domain searches were subsequently added to improve contact coverage. This demonstrated phone discovery in the final football test, although email and WhatsApp discovery were not demonstrated by the five live final queries.
These changes prioritize evidence and selectivity over producing a large number of records. No quantitative precision improvement is claimed because the search results changed between runs and no manually labeled ground-truth dataset was available.
10. Functional testing and observed results
The five mandatory assessment queries were executed through the local Swagger UI on November 28, 2026. Each final request returned HTTP 200 and a structured JSON response.
Test	Initial records	Final records	HTTP
Washington DC football	11	7	200
New York marketing owners	9	2	200
London startup founders	4	1	200
Ahmedabad cricket	3	1	200
Dubai restaurant owners	5	2	200
Total	32	13	5/5 successful
Test 1: Football lovers in Washington DC in USA
Seven final records were returned. D.C. United's website, Facebook and Instagram links were consolidated into one record, together with three phone links. This demonstrates cross-platform consolidation and contact extraction. The phone ownership and the relevance of every returned profile have not been independently verified.
Test 2: Digital marketing agency owners in New York USA
Two individual LinkedIn profiles were returned with New York City metropolitan locations. Generic agency records were excluded in the final run. Actual ownership remains unverified.
Test 3: Startup founders in London UK
One LinkedIn profile with a London location was returned. The result demonstrates selective filtering but also limited discovery coverage. Founder status remains unverified.
Test 4: Cricket lovers in Ahmedabad India
One LinkedIn profile with an Ahmedabad location was returned. Public-facing cricket involvement requires further verification; the location match alone does not establish relevance.
Test 5: Restaurant owners in Dubai UAE
Two profiles were returned, one from LinkedIn and one from X, both with Dubai locations. Restaurant ownership and account authenticity remain unverified.
Test artifacts and interpretation
The five original response bodies were saved locally as:
`test_results/01_football_washington.json`
`test_results/02_marketing_newyork.json`
`test_results/03_startup_london.json`
`test_results/04_cricket_ahmedabad.json`
`test_results/05_restaurant_dubai.json`
Review and redact identifying information and unverified contact details before publishing these artifacts in a public repository. Preserve the original responses privately and label any public copies as redacted.
The final runs produced 13 prospect records and 18 platform/contact links, including three phone links. No real email or WhatsApp links were returned. Separate synthetic development checks exercised URL, email, phone and WhatsApp validation and duplicate consolidation; these checks are not proof of real-world contact ownership or deliverability.
All five successful HTTP responses establish functional execution for the required queries, not 100% accuracy. The reduction from 32 to 13 records is approximately 59.4%, reflecting more selective filtering across live searches. No formal accuracy, recall, F1 or latency benchmark was performed.
11. LLM research and model selection
Gemini 3.5 Flash-Lite was selected because it successfully worked with the available API credentials, supports structured responses through the Python SDK and fits the query extraction and batched relevance tasks. The application uses Gemini for interpretation and evidence assessment, while deterministic Python logic handles validation and consolidation.
The separate LLM comparison report compares Gemini with OpenAI and Anthropic alternatives, discusses context capacity, expected speed, structured outputs, estimated token consumption and costs, and proposes a fallback strategy. Only Gemini was integrated and tested. Alternative model performance and costs are research estimates rather than measured project benchmarks. Cross-provider automatic fallback is not implemented.
12. Limitations and possible improvements
Discovery depends on publicly indexed content, search ranking, provider quotas and the available evidence in snippets. Some legitimate prospects may be missed. Professional roles, profile ownership and contact ownership are not independently verified. The public response currently does not expose source evidence or relevance scores. Name/location matching is heuristic, and caches are process-local. Results can vary across repeated live searches.
Future improvements could include manually labeled relevance evaluation, stronger source attribution, authorized platform-specific integrations, better identity resolution, measured token and latency metrics, and production authentication and rate limiting. These are proposed improvements, not completed features.
13. Deployment status
Local execution has been verified at `http://localhost:4000`. Public deployment has not yet been verified. The public endpoint and Swagger documentation URL will be added here after deployment succeeds.

14. ## Quick Start – How to Run the Project

The Prospect Discovery API runs locally using Python and FastAPI.
It requires Python 3.12, a Gemini API key, and a Serper API key.

### 1. Set up the environment

Open the project folder in VS Code and run the following
commands in the terminal:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure API credentials

Create a `.env` file using the provided `.env.example`:

```powershell
Copy-Item .env.example .env
```

Add your Gemini and Serper API keys to the `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
SERPER_API_KEY=your_serper_api_key
```

Keep the remaining configuration values unchanged.
Do not commit the `.env` file to GitHub.

### 3. Start the application

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 4000
```

### 4. Access and test the API

Open the interactive Swagger documentation:

http://localhost:4000/docs

Select `POST /prospect-discovery`, click **Try it out**,
enter the following request, and click **Execute**.

```json
{
  "query": "Startup founders in London UK"
}
```

The application interprets the natural-language query,
searches publicly indexed sources, filters relevant candidates,
consolidates duplicate records, validates available contact
information, and returns a structured JSON response.

A successful request returns HTTP 200 OK.

Previously recorded responses for all five mandatory test
queries are available in the `test_results/` directory.

### 5. Stop the application

Press `Ctrl + C` in the terminal to stop the server.

15. Conclusion
The project demonstrates a complete local workflow from natural-language query interpretation to public search discovery, relevance assessment, consolidation, contact enrichment and structured API output. The five required queries executed successfully, while the observed limitations show where additional verification and discovery coverage would be necessary for production use.