# Assessment Submission (0xtanmayx0)
## Problem Statement 1
#### 1. API Data Retrieval and Storage
**Code:** [PS1/books.py](./PS1/books.py) <br>
Fetches book data (title, author, publication year) from an external REST API, stores it in a local SQLite database (`books.db`), and prints the stored records.
* **Assumptions:**
  * Since no specific API was given, I used the public Open Library Search API with `limit=10` to keep the response small and fast.
  * Used parameterized queries (`?`) to avoid SQL injection, and added fallback values in case a book entry is missing an author or year.
#### 2. Data Processing and Visualization
**Code:** [PS1/scores.py](./PS1/scores.py) <br>
Fetches student test scores from a JSON endpoint, calculates the average score, and plots a bar chart using `matplotlib`.
* **Assumptions:**
  * Created a sample `scores.json` dataset and hosted it on GitHub Gist to simulate a live REST API.
  * Assumed scores are standard numeric values and plotted each student's score alongside the overall average.
#### 3. CSV Data Import to a Database
**Code:** [PS1/users.py](./PS1/users.py) | **Data:** [PS1/users.csv](./PS1/users.csv) <br>
Reads user records (`name`, `email`) from `users.csv` using `csv.DictReader` and inserts them into a local SQLite database (`users.db`).
* **Assumptions:**
  * Set `email` as the `PRIMARY KEY` to uniquely identify each user.
  * Used `INSERT OR IGNORE` so running the script multiple times doesn't crash or create duplicate entries.
#### 4. Most Complex Python Code
**Link:** [Key-Scraper](https://github.com/0xtanmayx0/Key-Scraper) <br>
An async real-time secret scanner that monitors GitHub's public Events API for leaked LLM API keys and cloud tokens. It uses `httpx` (HTTP/2) with `ETag` / `304 Not Modified` polling to stay under GitHub's rate limits, a multi-provider regex matrix, and a FastAPI backend for the live dashboard.
#### 5. Most Complex Database Code
**Link:** [PS1/](./PS1/) <br>
I don't have a standalone database-heavy project yet most of my work so far has been focused on security research, auditing, and offensive tooling rather than database engineering. The SQLite scripts in `/PS1/` (using parameterized queries, primary keys, and duplicate handling) are the main database code I have written so far.

---

## Problem Statement 2
#### 1. Self-Rating
| Area | Rating | Explanation |
| :--- | :---: | :--- |
| LLM | B | I have ran local models via Ollama and paired them with AI agent workflow.<br> I have not written standalone scripts from scratch yet I am pretty sure I can do it with docs and guidance. |
| Deep Learning| C | I understand neural networks conceptually but have no hands on experience writing or training them yet. | 
|AI | C | I have broad understanding of AI, but no hands on experience creating classical AI systems.|
| ML | C | I am familiar with the concepts but have little to no experience in training or evaluating ML models. |

---

### 2. High-Level Chatbot Architecture
```mermaid
flowchart TD
    A[User / Frontend UI] -->|Raw Prompt| B{Input Guardrails}
    B -->|Blocked| X[Reject & Log]
    B -->|Safe Prompt| C[Backend / Orchestrator]

    C -->|Fetch / Save History| M[(Memory DB)]
    M -->|Past Turns| C

    C -->|Query| D[(Vector DB / RAG)]
    D -->|Relevant Chunks| C

    C -->|System + Context + History| E[LLM Inference]
    E -->|Raw Response| F{Output Filtering}
    F -->|Blocked / Redacted| Y[Fallback & Log]
    F -->|Safe Response| A
```
### Breakdown of Diagram
#### 1. Frontend
The part that the user sees and interacts with. It can be a web app, mobile application, or CLI. Its only job is to capture the user prompt, send it to the backend, and show the returned response.
#### 2. Input Guardrail
It acts as a security checkpoint, kind of like a bouncer. It blocks known prompt injections and jailbreak patterns, and enforces delimiter/special token sanitization so user input is treated strictly as data, not instructions. <br>
If special token sanitization is not enforced, it can cause unintended behaviour like leakage of the system prompt, user prompts being considered as system instructions, responses breaking midway, malicious tool calls, etc. <br>
It also reduces the chance of jailbreaks to a great extent, regex matching alone is easy to bypass with encoding or rephrasing, so it should only be used as a fast first-pass filter alongside a lightweight classifier model or semantic checks to catch prompt injections, while logging blocked requests to improve our security later.
#### 3. Backend
The operator in between the LLM and the frontend, used to handle authentication, rate limiting, retrieve relevant information from the external database, and perform prompt assembly stitching together the system prompt, user prompt, retrieved documents, and memory into one structured payload.
#### 4. Memory
Stores the past turns per session. As LLMs are stateless and have no idea what happened in previous turns, the backend sends relevant history from memory to act as context while maintaining the context window to avoid overflow. Also make sure proper access control so User A cant access User B's memory.
#### 5. RAG / External Database
Acts as an external source of knowledge to keep the information and responses up to date and give domain-specific or private info like policies, etc. The user input is converted into an embedding and queried through a vector database, and the most relevant chunk is sent with the user input to the LLM. <br>
It is important that the chunking is done in a proper way if not, it can cause the spread of misinformation. The vector database should be protected from unauthorized ingestion of data (RAG Poisoning), as otherwise an attacker can add injections that can cause PII leakage, malicious tool calls, and jailbreaks.
#### 6. LLM Layer
The actual model generating the response. It can be self-hosted for a maximum privacy approach or hosted on an external cloud provider.
#### 7. Output Guardrail
The final safety net, used to prevent system prompt, PII, or harmful information leakage. The blocked attacks are logged for auditing and debugging later. It also sanitizes the response before rendering on the frontend to prevent XSS or malicious links. If a check fails, it blocks the response and returns a safe fallback message.

---

### 3. Vector Database
####  1. Meaning
A Vector Database is a database that stores information in the form of vectors, which are basically just numbers, unlike traditional databases. When a query is given, it is converted into a vector and compared against stored vectors using similarity metrics to find the closest match by meaning.
To keep this process fast, vector databases use Approximate Nearest Neighbour (ANN). One thing that makes it different from traditional databases is that traditional databases search by exact keywords, so if a user searches for something using different words then it misses it but a vector database shines here.
#### 2. Hypothetical Problem
An Internal RAG chatbot for the security team that searches private incident reports, vulnerability notes, and internal policies. The data should not leave company's private network.
#### 3. Database Choice: Qdrant
* **Qdrant is Open-Source and can be hosted locally.**
* **It is memory efficient and fast**
* **Qdrant applies metadata filters during search this can be used for role based access control**

---
## Problem Statement 3

**Link:** [GHSA-94p8-3rv4-v2c6 — Cross-Principal Conversation Hijacking in AG2 MCP Server](https://github.com/ag2ai/ag2/security/advisories/GHSA-94p8-3rv4-v2c6)

**Why it was hard:**
1. **Finding a subtle logic miss in a large codebase:** I used AI to scan the repo faster and stay efficient, then traced the async flow across `executor.py` and `sessions.py` to catch that the older `_entry()` path silently skipped the `entry.principal != principal` check that `_handle_entry()` already had.
2. **Understanding MCP session internals:** I had to dig into how handshake-era `mcp-session-id` lookups bind to live `Conversation` handles and `MemoryStream` objects to prove that one authenticated user could actually read another user's history and inject turns into their session.
3. **Building a clean, working PoC and patch:** With a little AI guidance, I put together an offline reproduction script to reliably trigger the hijack, verified it locally, and suggested a minimal fix that wouldn't break normal session behavior (patched in `ag2` 1.4.1).
