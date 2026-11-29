LLM Research and Model Selection
AI-Powered Multi-Platform Prospect Discovery API  
Dxora Technologies — Python Practical Test  
Research and implementation: November 2026
1. Purpose of the research
The main challenge in this project is translating a user's natural-language request into a search strategy and deciding which discovered profiles actually match that request. A conventional keyword search can return organizations, unrelated professionals and pages from the wrong location. An LLM helps interpret the intended audience and evaluate the available evidence before the API returns its results.
I considered three models: Google Gemini 3.5 Flash-Lite, OpenAI GPT-5.4 mini and Anthropic Claude Haiku 5.5. My selection criteria were structured output support, suitability for extraction and classification, expected inference speed, context capacity, API cost and integration effort within the assessment time limit.
Only Gemini was integrated and tested. The other two models are research alternatives, not experimentally evaluated competitors. Pricing and specifications below are carried forward from the earlier research notes; they have not been independently reverified for this revision and should be checked against the official references before submission.
2. How the LLM is used in the application
The application separates AI-based interpretation from external discovery and deterministic validation. The LLM does not act as a search engine or generate contact details from its internal knowledge. Serper supplies publicly indexed search evidence, and Python handles URL checks, contact format validation and duplicate consolidation.
The first LLM operation takes place in `app/services/query_service.py`. The query is converted into a structured `SearchIntent` containing the interest, audience, city, state, country and target entity type. Missing geographic fields can remain null instead of being invented. The resulting intent is used to construct search queries dynamically across the nine discovery adapters.
For example, the input `Football lovers in Washington DC in USA` produced the following structured interpretation during development:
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
For hobby-oriented requests, the search strategy prioritizes public clubs, communities and public-facing creators rather than collecting private individuals' contact details. For professional requests, such as agency owners or startup founders, the requested role is an important relevance constraint.
The second LLM operation is implemented in `app/services/relevance_service.py`. After URL filtering and exact URL deduplication, candidate titles, links, snippets and platform labels are supplied to the model together with the extracted intent. The model returns a structured evaluation containing a candidate identifier, name, location, relevance decision, score and reason. Candidates must have a score of at least 0.80 and meet the additional application checks to be retained. The score is a model judgment, not a calibrated probability of accuracy.
The shared `app/services/llm_service.py` uses the asynchronous Google GenAI SDK, a temperature setting of 0.1, JSON response mode and Pydantic response schemas. Responses are parsed and validated before being passed to the next stage. This makes the integration predictable at the schema level, although valid JSON alone cannot guarantee factual correctness.
3. Models considered
Google Gemini 3.5 Flash-Lite
Gemini was selected as the primary model because its structured response capabilities and asynchronous Python SDK fit the FastAPI architecture. It supports the two main workloads in this project: extracting a small set of fields from a user query and evaluating a batch of search candidates against explicit constraints.
The earlier pricing research recorded standard rates of $0.30 per million input tokens and $2.50 per million output tokens. The exact context-window size was not verified. Developer-tier access and quotas depend on the account and provider availability.
Gemini is positioned for efficient inference, but the project does not contain isolated measurements of its latency or extraction accuracy. The strongest evidence in its favor is that it was successfully integrated and used to execute all five mandatory test queries.
OpenAI GPT-5.4 mini
GPT-5.4 mini was considered as an alternative for structured extraction and reasoning over ambiguous search evidence. Its Structured Outputs capability would allow a provider adapter to return the same application-level schema used by Gemini. The Python integration would use the OpenAI SDK.
The earlier research recorded a context window of 400,000 tokens, with input pricing of $0.75 and output pricing of $4.50 per million tokens. These figures require confirmation against the current model documentation.
Under the assumed workload, this model is more expensive than the selected Gemini model. A switch would be justified if controlled testing demonstrated better relevance decisions or extraction accuracy sufficient to offset the additional cost. No such benchmark was performed during this assessment.
Anthropic Claude Haiku 5.5
Claude Haiku 5.5 was considered for classification, extraction and structured response generation. A separate adapter using the Anthropic Python SDK could potentially support the same intent and candidate evaluation schemas.
The earlier research recorded a context window of one million tokens and pricing of $0.10 per million input tokens and $0.50 per million output tokens for prompts up to 100,000 tokens. These specifications and pricing tiers require confirmation against the provider's current documentation.
Under those assumptions, Haiku has the lowest estimated token cost of the three models. However, its integration, response latency, schema compatibility and accuracy were not tested in this project.
All three models are intended for relatively efficient workloads. Without identical prompts, labeled data and measured timings, it would be misleading to rank them numerically by speed or accuracy.
4. Final model selection and development experience
I initially configured Gemini 2.5 Flash-Lite. During API testing, the provider returned a 404 error indicating that the model was unavailable to my account and recommended Gemini 3.5 Flash-Lite. I updated the environment configuration and the default model setting, then successfully repeated the structured query interpretation test.
The working model is configured through the environment rather than hard-coded throughout the application:
```env
GEMINI_MODEL=gemini-3.5-flash-lite
```
This allows another compatible Gemini model to be selected without rewriting the discovery pipeline. Switching to OpenAI or Anthropic would require a separate provider adapter.
The decision to retain Gemini was based on working credentials, successful schema validation, asynchronous integration and the available development time. It was not based on a claim that Gemini is the cheapest or most accurate model in every situation.
5. Estimated token usage and operating cost
A typical uncached request can involve two LLM operations. For an illustrative cost calculation, I assume 400 input and 100 output tokens for query interpretation, followed by 2,600 input and 900 output tokens for candidate evaluation. This gives a combined budget of 3,000 input tokens and 1,000 output tokens.
The calculation is:
```text
Cost = (input tokens × input rate + output tokens × output rate) / 1,000,000
```
Using the earlier pricing assumptions, Gemini would cost approximately $0.00340 per request: $0.00090 for input and $0.00250 for output. This corresponds to $0.34 for 100 requests, $3.40 for 1,000 requests and $34.00 for 10,000 requests.
GPT-5.4 mini would cost approximately $0.00675 per request: $0.00225 for input and $0.00450 for output. The equivalent costs are $0.675 for 100 requests, $6.75 for 1,000 requests and $67.50 for 10,000 requests.
Claude Haiku 5.5 would cost approximately $0.00080 per request under the assumed short-prompt pricing tier: $0.00030 for input and $0.00050 for output. The equivalent costs are $0.08 for 100 requests, $0.80 for 1,000 requests and $8.00 for 10,000 requests.
These figures are estimates, not measured token consumption or actual invoices. Candidate count, snippet length, schema overhead, provider tokenization and reasoning tokens can change the cost. Search API credits, hosting, taxes and additional reasoning tokens beyond the assumed budget are excluded. Cache hits can reduce the number of external calls.
6. Functional evaluation and observations
I tested the complete Gemini-based API through Swagger using all five mandatory assessment queries. Each final request returned HTTP 200 and a structured response. The original and final result counts were recorded to observe the effect of changes to search construction, relevance filtering and consolidation.
Football lovers in Washington DC in USA: The initial response contained 11 records; the final response contained seven. D.C. United was consolidated into one record containing multiple platform links. Three phone links were returned through business contact enrichment. Contact ownership was not independently verified.
Digital marketing agency owners in New York USA: The count decreased from nine to two. Generic agency profiles were removed from the final output, leaving individual professional profiles with New York metropolitan locations. Their ownership roles still require independent verification.
Startup founders in London UK: The count decreased from four to one. Generic startup organizations were excluded, leaving one individual profile with a London location. Founder status was not independently confirmed.
Cricket lovers in Ahmedabad India: The count decreased from three to one. The remaining profile had a matching Ahmedabad location, but its public-facing cricket involvement requires further evidence.
Restaurant owners in Dubai UAE: The count decreased from five to two. Both final records had Dubai locations. Their restaurant ownership roles remain unverified.
Across the five tests, the total record count decreased from 32 to 13, a reduction of approximately 59.4%. The final responses contained 18 links, including three phone links. No real email or WhatsApp contacts were returned in these final tests, although format validation for both contact types was implemented and tested with synthetic examples.
The raw recorded responses are saved locally in `test_results/`. Any public repository examples should be reviewed and redacted where appropriate.
The five successful HTTP responses establish functional execution for these test cases, not 100% relevance accuracy. A lower record count demonstrates greater selectivity but does not establish improved precision or recall without independently labeled ground truth.
7. Speed, reliability and cost optimization
The application uses asynchronous platform discovery with a concurrency limit of three. Search requests are handled independently so that a failure on one platform does not automatically prevent other platforms from returning results. Search requests have a configurable 15-second timeout and retry temporary failures with exponential backoff. The LLM request also has a configurable timeout of 15 seconds; this is not an end-to-end API latency guarantee.
Query interpretations and search results are cached in memory using a 600-second TTL. This avoids repeated external calls for identical cached inputs. The cache is process-local and is not persistent across restarts.
Before relevance evaluation, unsupported URLs and exact duplicate URLs are removed. Remaining candidates are evaluated in a batch rather than making one LLM request per profile. This reduces avoidable prompt overhead and external calls.
Contact enrichment is restricted to prospects with associated business website domains. Email, phone and WhatsApp format validation uses deterministic Python libraries rather than additional LLM calls. These checks do not prove that a contact belongs to the intended prospect or is currently reachable.
The search result limit is configurable through `SEARCH_RESULTS_PER_PLATFORM`, with a default of ten. This provides a way to balance discovery coverage against API credits, processing time and prompt size.
Actual model-level latency, token usage and end-to-end percentile timings were not measured. A future benchmark should record these separately rather than treating the timeout configuration as a performance result.
8. Failure handling and fallback strategy
The current LLM service handles request timeouts, invalid structured responses and provider failures. When the LLM cannot complete processing, the FastAPI endpoint returns a controlled HTTP 502 error. Independent platform discovery failures are logged, and the pipeline can continue when some platforms remain available. If all discovery requests fail, the current implementation returns a controlled server error.
The proposed production fallback would use a provider-independent interface with Gemini as the primary model, Claude as a secondary option and GPT as another alternative. A fallback should be triggered by temporary provider failures or invalid responses, preserve the same Pydantic schemas, and enforce a bounded retry and cost budget.
Automatic cross-provider fallback is not implemented. The current application uses Gemini only, and does not invent prospects when external services fail.
9. Limitations and future evaluation
The discovery adapters use domain-specific Serper searches rather than native APIs for every social platform. Search indexing, incomplete snippets, outdated information and restricted platform visibility limit coverage. Strict role and geographic filtering can exclude legitimate candidates, while incorrect model judgments can still allow irrelevant candidates through.
A meaningful comparison of the three LLMs would use the same query set and manually labeled search candidates. Query field extraction accuracy, schema compliance, precision, recall, F1-score, median latency, 95th-percentile latency, actual token usage and cost per verified relevant prospect would be measured under equivalent conditions.
These measurements remain future work and are not presented as completed assessment results.
10. Official references
Google Gemini API pricing
Google Gemini model documentation
Google Gemini structured output
OpenAI GPT-5.4 mini documentation
OpenAI API pricing
Anthropic model documentation
Anthropic API pricing
11. Conclusion
Gemini 3.5 Flash-Lite was a practical choice for this assessment because it provided working structured extraction and relevance evaluation within the available development time. Combining the LLM with independent search adapters, deterministic validation, conservative consolidation and caching produced a functioning API that executed all five required test queries successfully.
The results demonstrate integration feasibility while highlighting the need for better discovery coverage and independent relevance verification. The alternative models remain candidates for future controlled benchmarking and provider fallback integration.