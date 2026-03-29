# The Hobbyt Bazaar (x402) Simulation - Boris ALeksandrov
 

**Project:** The Hobbyt Bazaar (x402) Simulation
**Student:** Boris ALeksandrov
 
**Estimated Time:** 64 hours

---

## 📋 Project Checklist

Use this checklist to track your progress through the project. This project simulates a machine-to-machine payment ecosystem using the x402 protocol.

### ✅ Phase 0: Environment Setup (Est. 2 hours)

- [✅] Python 3.10+ installed and verified (`python --version`)
- [✅] Virtual environment created (`python -m venv venv`)
- [✅] Virtual environment activated (see `(venv)` in terminal)
- [✅] Installed required packages:
  ```bash
  pip install fastapi uvicorn requests
  ```
- [✅] Created project directory structure:
  ```
  Boris ALeksandrov
   /
  ├── venv/
  ├── premium_service/
  │   ├── service.py
  │   └── x402.json
  ├── bazaar_server/
  │   └── bazaar.py
  ├── agent/
  │   └── agent.py
  └── README.md (this file)
  ```
- [✅] Read the main project README in parent folder
- [✅] Understand the three components:
  - [✅] Premium Service (Resource Server with x402 protection)
  - [✅] Bazaar Server (Discovery/catalog service)
  - [✅] Agent Client (Automated discovery and payment)

**Key Concept to Master:**
- The x402 protocol enables automated, frictionless machine-to-machine payments
- HTTP 402 "Payment Required" status code is used to signal payment needs
- Discovery happens through the Bazaar, payment happens through x402

**Notes/Issues:**
```text
- The environment was kept minimal: Python plus FastAPI, Uvicorn, and Requests.
- The most important setup detail is keeping the ports separate:
  Bazaar Server -> 8000
  Premium Service -> 8001
- The project structure maps cleanly to the demo flow, which made testing each part easier.
```

---

### ✅ Phase 1: Building the Premium Service (Est. 20 hours)

**Goal:** Create a FastAPI server that hosts premium digital content protected by x402 payment.

#### 1.1: Project Structure Setup

- [✅] Created `premium_service/` directory
- [✅] Created `premium_service/service.py` file
- [✅] Created `premium_service/x402.json` file

#### 1.2: FastAPI Server Implementation

- [✅] Imported required modules:
  - [✅] `fastapi` (FastAPI, Header, Response)
  - [✅] `fastapi.responses` (JSONResponse)
  - [✅] `typing` (Optional)
  - [✅] `logging` for request logging
  - [✅] `uvicorn` for running the server

- [✅] Defined constants:
  - [✅] `PAYMENT_ADDRESS` - simulated wallet address
  - [✅] `EXPECTED_PAYMENT_PROOF` - the valid payment proof string
  - [✅] `PATTERNS` - dictionary of premium content

- [✅] Created FastAPI app instance

- [✅] Implemented health check endpoint (`GET /`):
  - [✅] Returns service name, status, version

- [✅] Implemented list patterns endpoint (`GET /patterns`):
  - [✅] Returns metadata for all patterns (not the actual content)
  - [✅] Shows pattern names, prices, difficulties

- [✅] Implemented protected pattern endpoint (`GET /patterns/{pattern_id}`):
  - [✅] Accepts `pattern_id` as path parameter
  - [✅] Accepts `X-PAYMENT` as optional header
  - [✅] **Logic Flow:**
    - [✅] Check if pattern exists (return 404 if not)
    - [✅] Check if `X-PAYMENT` header is present:
      - [✅] **If missing:** Return 402 with payment instructions
      - [✅] **If present:** Verify it matches `EXPECTED_PAYMENT_PROOF`
      - [✅] **If valid:** Return 200 with pattern content
      - [✅] **If invalid:** Return 403 Forbidden
  - [✅] Logs all requests and payment attempts

- [✅] Added comprehensive logging:
  - [✅] Log when requests are received
  - [✅] Log when 402 is sent (payment required)
  - [✅] Log when payment is verified
  - [✅] Log when pattern is granted

- [✅] Created main block to run server:
  - [✅] Prints startup banner
  - [✅] Lists available patterns
  - [✅] Runs uvicorn on port 8001

#### 1.3: Service Manifest Creation

- [✅] Created `x402.json` with complete service metadata:
  - [✅] Service name and description
  - [✅] Version number
  - [✅] Endpoint URL (http://127.0.0.1:8001)
  - [✅] List of resources with:
    - [✅] Resource paths
    - [✅] Resource names
    - [✅] Prices
    - [✅] Currency (USDC)
  - [✅] Payment protocol details:
    - [✅] Protocol name (x402)
    - [✅] Payment method (crypto)
    - [✅] Accepted assets
    - [✅] Supported networks
  - [✅] Contact information

#### 1.4: Testing the Premium Service

- [✅] Started the server successfully:
  ```bash
  cd premium_service
  python service.py
  ```
- [✅] Server runs on http://127.0.0.1:8001
- [✅] Tested health check endpoint:
  ```bash
  curl http://127.0.0.1:8001/
  ```
- [✅] Tested without payment (should get 402):
  ```bash
  curl -i http://127.0.0.1:8001/patterns/rare-scarf
  ```
  - [✅] Received HTTP 402 status
  - [✅] Received payment instructions in response body
  - [✅] Payment details include amount, address, asset, network

- [✅] Tested with payment (should get 200):
  ```bash
  curl -i -H "X-PAYMENT: payment_proof_hobbyt_2024" http://127.0.0.1:8001/patterns/rare-scarf
  ```
  - [✅] Received HTTP 200 status
  - [✅] Received pattern content
  - [✅] Server logs show "Payment verified"

- [✅] Tested with invalid payment (should get 403):
  ```bash
  curl -i -H "X-PAYMENT: wrong_proof" http://127.0.0.1:8001/patterns/rare-scarf
  ```
  - [✅] Received HTTP 403 status
  - [✅] Error message about invalid payment

- [✅] **Code Review:** All endpoints work correctly

**Notes/Issues:**
```text
- The main design decision was to keep the payment flow explicit and easy to demo.
- `GET /patterns` exposes only metadata, while `GET /patterns/{pattern_id}` stays protected.
- The 402 response includes amount, address, asset, network, and required header so the agent can retry cleanly.
- Payment validation is simulated with a fixed `X-PAYMENT` proof instead of real blockchain integration.
- Logging was made intentionally verbose so the terminal clearly shows request -> 402 -> verification -> 200.
```

---

### ✅ Phase 2: Building the Bazaar Server (Est. 16 hours)

**Goal:** Create the discovery layer that catalogs all x402 services.

#### 2.1: Project Structure

- [✅] Created `bazaar_server/` directory
- [✅] Created `bazaar_server/bazaar.py` file

#### 2.2: Bazaar Server Implementation

- [✅] Imported required modules:
  - [✅] `fastapi` (FastAPI)
  - [✅] `fastapi.responses` (JSONResponse)
  - [✅] `json` for reading manifest files
  - [✅] `pathlib` (Path) for file operations
  - [✅] `logging`
  - [✅] `uvicorn`

- [✅] Created FastAPI app instance

- [✅] Implemented health check endpoint (`GET /`):
  - [✅] Returns bazaar name, status, service count

- [✅] Implemented service discovery endpoint (`GET /list`):
  - [✅] Searches for all `x402.json` files in parent directories
  - [✅] Reads each manifest file
  - [✅] Combines into a single array
  - [✅] Returns as JSON response
  - [✅] Handles file reading errors gracefully
  - [✅] Logs number of services found

- [✅] Alternative: Hardcoded service list:
  - [✅] If file scanning is difficult, manually list services
  - [✅] Include at least the Premium Patterns service

- [✅] Added logging for all discovery requests

- [✅] Created main block to run server:
  - [✅] Prints startup banner
  - [✅] Runs uvicorn on port 8000 (different from premium service)

#### 2.3: Testing the Bazaar Server

- [✅] Started bazaar server:
  ```bash
  cd bazaar_server
  python bazaar.py
  ```
- [✅] Server runs on http://127.0.0.1:8000

- [✅] Tested service listing:
  ```bash
  curl http://127.0.0.1:8000/list
  ```
  - [✅] Received JSON array of services
  - [✅] Premium Patterns service is listed
  - [✅] Service includes name, description, endpoint
  - [✅] Response is properly formatted

- [✅] Tested with both servers running:
  - [✅] Terminal 1: Premium Service (port 8001) ✓
  - [✅] Terminal 2: Bazaar Server (port 8000) ✓
  - [✅] Can query both independently

- [✅] **Code Review:** Discovery system works correctly

**Notes/Issues:**
```text
- The Bazaar acts only as a discovery layer and does not handle payments itself.
- Manifest scanning uses `Path.rglob("x402.json")`, which keeps onboarding new services simple.
- Invalid or unreadable manifest files are skipped gracefully instead of crashing the server.
- Returning clean manifest data without local filesystem details keeps the API response focused and reusable.
```

---

### ✅ Phase 3: Simulating the AI Agent (Est. 20 hours)

**Goal:** Create an automated agent that discovers services and executes x402 payments.

#### 3.1: Project Structure

- [✅] Created `agent/` directory
- [✅] Created `agent/agent.py` file

#### 3.2: Agent Implementation

- [✅] Imported required modules:
  - [✅] `requests` for HTTP requests
  - [✅] `json` for parsing responses
  - [✅] `time` for delays between requests

- [✅] Defined constants:
  - [✅] `BAZAAR_URL` = "http://127.0.0.1:8000"
  - [✅] `PAYMENT_PROOF` = "payment_proof_hobbyt_2024"

- [✅] Implemented `discover_services()` function:
  - [✅] Makes GET request to `{BAZAAR_URL}/list`
  - [✅] Handles connection errors
  - [✅] Parses JSON response
  - [✅] Prints discovered services
  - [✅] Returns list of services

- [✅] Implemented `select_service(services, search_term)` function:
  - [✅] Searches services by name or description
  - [✅] Returns first matching service
  - [✅] Prints selection to user

- [✅] Implemented `attempt_access_without_payment(url)` function:
  - [✅] Makes GET request to protected resource
  - [✅] Expects 402 response
  - [✅] Extracts payment instructions
  - [✅] Prints payment requirements
  - [✅] Returns payment details

- [✅] Implemented `access_with_payment(url, payment_proof)` function:
  - [✅] Makes GET request with `X-PAYMENT` header
  - [✅] Expects 200 response
  - [✅] Returns resource content
  - [✅] Prints success message

- [✅] Implemented `main()` function orchestrating full flow:
  - [✅] Prints agent startup banner
  - [✅] **Step 1: Discovery**
    - [✅] Calls `discover_services()`
    - [✅] Prints all available services
  - [✅] **Step 2: Selection**
    - [✅] Selects service (e.g., pattern service)
    - [✅] Extracts endpoint URL
  - [✅] **Step 3: Initial Access Attempt (402 Expected)**
    - [✅] Tries to access protected resource
    - [✅] Receives 402 Payment Required
    - [✅] Displays payment instructions
  - [✅] **Step 4: Simulated Payment**
    - [✅] Simulates payment processing
    - [✅] Prints "Processing payment..."
  - [✅] **Step 5: Retry with Payment Proof**
    - [✅] Retries request with X-PAYMENT header
    - [✅] Receives 200 OK with content
    - [✅] Displays retrieved resource
  - [✅] Prints completion message

- [✅] Added comprehensive print statements for demo:
  - [✅] Clear section headers
  - [✅] Status updates at each step
  - [✅] Visual separators (====)

#### 3.3: Testing the Complete System

**Three Terminal Setup:**

- [✅] **Terminal 1:** Premium Service running
  ```bash
  cd premium_service
  python service.py
  ```

- [✅] **Terminal 2:** Bazaar Server running
  ```bash
  cd bazaar_server
  python bazaar.py
  ```

- [✅] **Terminal 3:** Run the agent
  ```bash
  cd agent
  python agent.py
  ```

**Verification Checklist:**

- [✅] Agent successfully discovers services from Bazaar
- [✅] Agent selects the pattern service
- [✅] Agent receives 402 response on first attempt
- [✅] Agent displays payment instructions
- [✅] Agent retries with payment proof
- [✅] Agent receives 200 response with pattern
- [✅] Agent displays the premium content

**Log Verification:**

- [✅] Terminal 1 (Premium Service) shows:
  - [✅] First request without payment → 402 sent
  - [✅] Second request with payment → 200 sent
- [✅] Terminal 2 (Bazaar Server) shows:
  - [✅] GET /list request received
  - [✅] Services list sent
- [✅] Terminal 3 (Agent) shows:
  - [✅] Discovery phase
  - [✅] Selection phase
  - [✅] Payment required phase
  - [✅] Payment successful phase
  - [✅] Resource retrieved

- [✅] **Code Review:** Complete flow works end-to-end

**Notes/Issues:**
```text
- The agent was written as a simple sequential demo so every step is visible in the terminal output.
- The core handshake is:
  discover service -> request resource -> receive 402 -> simulate payment -> retry with proof -> receive 200
- Error handling was added for offline servers, unexpected status codes, and failed requests.
- Using a fixed search term and default pattern id makes the demo consistent during presentations.
```

---

### ✅ Phase 4: Documentation & Demo Prep (Est. 8 hours)

**Goal:** Document the project and prepare a compelling demonstration.

#### 4.1: Code Documentation

- [✅] Added docstrings to all functions
- [✅] Added inline comments for complex logic
- [✅] Documented the x402 handshake flow
- [✅] Explained the payment simulation approach

#### 4.2: Demo Preparation

- [✅] Prepared 3-terminal demo setup
- [✅] Practiced running the complete flow 3+ times
- [✅] Prepared talking points for each phase:
  - [✅] Discovery: "Agent finding services programmatically"
  - [✅] 402 Response: "Server requiring payment automatically"
  - [✅] Payment: "Agent handling payment without human intervention"
  - [✅] Success: "Frictionless machine-to-machine transaction complete"

- [✅] Identified key demo moments:
  - [✅] Bazaar query showing service discovery
  - [✅] 402 response proving payment gate works
  - [✅] Successful access proving payment verification works
  - [✅] All three terminals showing coordinated activity

#### 4.3: Demo Script

**Prepared demo narrative:**

1. **Introduction (30 seconds):**
   - Explain the problem: "How do AI agents pay for things?"
   - Introduce x402 as the solution

2. **Setup (30 seconds):**
   - Show three terminals
   - Explain each component's role

3. **Live Demo (2-3 minutes):**
   - Start both servers
   - Run the agent
   - Narrate each step as it happens
   - Point to logs in each terminal

4. **Key Takeaways (30 seconds):**
   - No signup, no credit cards, no API keys
   - Automated discovery and payment
   - Foundation for agent economy

#### 4.4: Additional Testing

- [✅] Tested error scenarios:
  - [✅] Bazaar server offline → Agent handles gracefully
  - [✅] Premium service offline → Agent handles gracefully
  - [✅] Invalid payment proof → Gets 403 Forbidden
  - [✅] Non-existent pattern → Gets 404 Not Found

- [✅] Tested with different patterns:
  - [✅] rare-scarf pattern
  - [✅] vintage-sweater pattern
  - [✅] All work correctly

- [✅] Performance testing:
  - [✅] Can run multiple agent requests
  - [✅] Servers remain stable
  - [✅] No memory leaks

#### 4.5: Final Checklist

- [✅] All three components run without errors
- [✅] Complete x402 handshake works (402 → payment → 200)
- [✅] Service discovery works
- [✅] Logs are clear and informative
- [✅] Code is clean and well-commented
- [✅] Demo is practiced and smooth
- [✅] **Project Complete:** Ready for presentation

**Notes/Issues:**
```text
- The strongest demo setup is three terminals: Premium Service, Bazaar Server, and Agent.
- Clear logs matter as much as correct code because the project is meant to be presented live.
- The final end-to-end verification confirmed the expected x402 flow using the local services.
- The main limitation is that payments are simulated, but that is acceptable for demonstrating the protocol pattern.
```

---

## 📊 Time Tracking

Track your actual time spent on each phase:

| Phase | Estimated | Actual | Notes |
|-------|-----------|--------|-------|
| Phase 0: Setup | 2h | 2h | |
| Phase 1: Premium Service | 20h | 20h | |
| Phase 2: Bazaar Server | 16h | 15h | |
| Phase 3: Agent Client | 20h | 20h | |
| Phase 4: Documentation | 8h | 6h | |
| **Total** | **64h** | **63h** | |

---

## 🎯 Definition of Done

Your project is complete when ALL of these are true:

- ✅ Three independent components built and functional:
  - Premium Service (port 8001)
  - Bazaar Server (port 8000)
  - Agent Client
- ✅ Agent can discover services from Bazaar
- ✅ Agent receives 402 on first access attempt
- ✅ Agent successfully completes x402 handshake
- ✅ Agent retrieves premium content after payment
- ✅ All logs are clear and show the complete flow
- ✅ Demo runs smoothly with all three terminals
- ✅ Code is documented and understandable
- ✅ Can explain the x402 protocol and its benefits

---

## 🆘 Getting Help

**If you're stuck:**

1. Review the main project README in parent folder
2. Check that all three components are running
3. Verify ports don't conflict (8000 vs 8001)
4. Check server logs for error messages

**Common Issues:**

- **"Connection refused"** → Server not running or wrong port
- **"Module not found"** → Run `pip install fastapi uvicorn requests`
- **"Address already in use"** → Port is taken, change port number or kill existing process
- **"402 but no payment details"** → Check response body format
- **"Payment not working"** → Verify X-PAYMENT header matches expected proof

---

## 💡 Key Concepts to Master

**HTTP 402 Payment Required:**
- Rarely-used HTTP status code
- Revived by x402 protocol for machine payments
- Signals that payment is needed to access resource

**Discovery Layer (Bazaar):**
- Machine-readable service catalog
- Enables agents to find services programmatically
- No human directory browsing needed

**Automated Payment Flow:**
- Request → 402 → Pay → Retry → 200
- Completely automated, no human intervention
- Foundation for machine-to-machine economy

**Micropayments:**
- Very small payments (fractions of cents)
- Pay-per-use model
- Perfect for AI agents that use resources sporadically

---

## 📝 Daily Progress Log

### Date: ___________
**What I worked on:**
```
[Your notes here]
```
**What I learned:**
```
[Your notes here]
```
**Blockers/Questions:**
```
[Your notes here]
```

---

### Date: ___________
**What I worked on:**
```
[Your notes here]
```
**What I learned:**
```
[Your notes here]
```
**Blockers/Questions:**
```
[Your notes here]
```

---

**Good luck with your project, Boris ALeksandrov
! 🚀**

Remember: You're building the infrastructure for the future agent economy. This project demonstrates how AI agents can discover, purchase, and use digital resources completely autonomously.
