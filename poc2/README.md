# AP2 Dispute Resolution Adjudicator - BorisAleksandrov


**Project:** The AP2 Dispute Resolution Adjudicator
**Student:** BorisAleksandrov

**Estimated Time:** 64 hours

---

## 📋 Project Checklist

Use this checklist to track your progress through the project. This project focuses on **verifying and auditing** AP2 transactions to resolve disputes programmatically.

### ✅ Phase 0: Environment Setup (Est. 2 hours)

- [✅] Python 3.10+ installed and verified (`python --version`)
- [✅] Virtual environment created (`python -m venv venv`)
- [✅] Virtual environment activated (see `(venv)` in terminal)
- [✅] Created project directory structure:
  ```
  BorisAleksandrov
  /
  ├── venv/
  ├── mandates.py
  ├── crypto.py
  ├── adjudicator.py
  ├── case_valid.json
  ├── case_tampered_price.json
  ├── case_unauthorized.json
  └── README.md (this file)
  ```
- [✅] Read the main project README in parent folder
- [✅] Understand the Adjudicator's role: verifying cryptographic proof, not creating it
- [✅] Understand key concepts:
  - [✅] Non-repudiation
  - [✅] Dispute-grade evidence
  - [✅] Cryptographic verification vs. subjective judgment

---

### ✅ Phase 1: Setup and Data Loading (Est. 10 hours)

**Goal:** Define data structures and create test case files representing transaction evidence.

#### 1.1: Define Data Structures

- [✅] Created `mandates.py` file
- [✅] Imported required modules (`dataclasses`, `typing`, `json`)
- [✅] Defined `CartItem` dataclass:
  - [✅] `item_id: str`
  - [✅] `description: str`
  - [✅] `price: float`
  - [✅] `quantity: int`
- [✅] Defined `IntentMandate` dataclass:
  - [✅] `intent_id: str`
  - [✅] `max_amount: float`
  - [✅] `allowed_categories: List[str]`
  - [✅] `requires_human_approval: bool`
  - [✅] `user_signature: str`
- [✅] Defined `CartMandate` dataclass:
  - [✅] `cart_id: str`
  - [✅] `parent_intent_id: str`
  - [✅] `items: List[CartItem]`
  - [✅] `total_amount: float`
  - [✅] `currency: str`
  - [✅] `expiration: str`
  - [✅] `merchant_signature: str`
  - [✅] `user_signature: str`
- [✅] Added helper functions to convert JSON to dataclass objects
- [✅] Tested `mandates.py` runs without errors

#### 1.2: Create Test Case Files

- [✅] Created `case_valid.json` - represents a valid transaction:
  - [✅] Contains valid IntentMandate with correct user signature
  - [✅] Contains valid CartMandate with correct merchant and user signatures
  - [✅] Cart references correct Intent (parent_intent_id matches)
  - [✅] Cart total is within Intent's max_amount
  - [✅] All signatures are correctly calculated
- [✅] Created `case_tampered_price.json` - represents merchant fraud:
  - [✅] Started with valid transaction
  - [✅] Manually changed `total_amount` in CartMandate
  - [✅] Left merchant_signature unchanged (making it invalid)
  - [✅] This simulates merchant changing price after signing
- [✅] Created `case_unauthorized.json` - represents disputed authorization:
  - [✅] Valid merchant signature
  - [✅] Invalid or missing user signature on CartMandate
  - [✅] Simulates user claiming they never approved
- [✅] Verified all JSON files are properly formatted

#### 1.3: Build the Case Loader

- [✅] Started `adjudicator.py` file
- [✅] Implemented `load_case_file(filename)` function:
  - [✅] Opens and reads JSON file
  - [✅] Parses JSON into Python dictionaries
  - [✅] Converts dictionaries to dataclass objects
  - [✅] Returns tuple of (IntentMandate, CartMandate)
  - [✅] Handles file not found errors gracefully
  - [✅] Handles JSON parsing errors gracefully
- [✅] Tested loader with all three case files
- [✅] Verified dataclass objects are correctly created

**Notes/Issues:**
```
I reused the same mandate structure from my AP2 simulation project so the adjudicator works with a familiar IntentMandate and CartMandate format. The main thing I focused on here was making sure the JSON files matched the dataclass fields exactly, because even small naming mismatches would break loading. I also created separate case files for a valid flow, a tampered price case, an unauthorized approval case, and a budget exceeded case so I could test each dispute type clearly.
```

---

### ✅ Phase 2: Building the Verification Engine (Est. 24 hours)

**Goal:** Create the cryptographic verification system that checks mandate signatures.

#### 2.1: Create the Crypto Module

- [✅] Created `crypto.py` file
- [✅] Imported `hashlib` and `json`
- [✅] Implemented `sign(data_object, secret_key)` function:
  - [✅] Converts dataclass to dictionary
  - [✅] Serializes to JSON with sorted keys
  - [✅] Concatenates JSON string with secret key
  - [✅] Returns SHA-256 hash as hexadecimal
- [✅] Implemented `verify(data_object, signature, secret_key)` function:
  - [✅] Re-signs the data object
  - [✅] Compares new signature with provided signature
  - [✅] Returns `True` if match, `False` otherwise
- [✅] Added test code to verify functions work
- [✅] Tested with sample data

#### 2.2: Build the Adjudicator Class

- [✅] In `adjudicator.py`, created `Adjudicator` class
- [✅] Added `__init__` method:
  - [✅] Stores user_secret_key
  - [✅] Stores merchant_secret_key
  - [✅] Initializes evidence storage
- [✅] Added constants for secret keys:
  - [✅] `USER_SECRET_KEY = "user_secret_2024"`
  - [✅] `MERCHANT_SECRET_KEY = "merchant_secret_2024"`

#### 2.3: Implement Core Verification Methods

- [✅] Implemented `verify_signature(self, data_object, signature, secret_key, signer_name)`:
  - [✅] Calls `verify()` from crypto module
  - [✅] Prints clear status message with signer name
  - [✅] Returns `True` or `False`
  - [✅] Example output: "✓ User signature on IntentMandate: VALID"

- [✅] Implemented `verify_intent_mandate(self, intent_mandate)`:
  - [✅] Verifies user's signature on IntentMandate
  - [✅] Uses `verify_signature()` method
  - [✅] Prints detailed result
  - [✅] Returns `True` or `False`

- [✅] Implemented `verify_cart_mandate(self, cart_mandate)`:
  - [✅] Verifies merchant's signature on CartMandate
  - [✅] Verifies user's signature on CartMandate
  - [✅] Both signatures must be valid
  - [✅] Prints detailed results for each
  - [✅] Returns `True` if both valid, `False` otherwise

- [✅] Implemented `verify_chain_integrity(self, cart_mandate, intent_mandate)`:
  - [✅] Checks `cart_mandate.parent_intent_id == intent_mandate.intent_id`
  - [✅] Prints clear result
  - [✅] Returns `True` or `False`

- [✅] Implemented `verify_budget_compliance(self, cart_mandate, intent_mandate)`:
  - [✅] Checks `cart_mandate.total_amount <= intent_mandate.max_amount`
  - [✅] Prints amounts being compared
  - [✅] Returns `True` or `False`

- [✅] Tested all verification methods independently
- [✅] **Code Review:** All methods work correctly and print clear messages

**Notes/Issues:**
```
For the crypto logic, I kept the signing approach simple and consistent by using deterministic JSON serialization and SHA-256 hashing with shared secret keys. The main issue I had to think through was that the merchant and user should not sign exactly the same cart payload, so I separated which signature fields are blanked before verification. That made the verification logic much more accurate and closer to the flow from the first AP2 project. 
```

---

### ✅ Phase 3: Implementing Dispute Logic (Est. 20 hours)

**Goal:** Build specific adjudication methods for each dispute type.

#### 3.1: Unauthorized Transaction Dispute

- [✅] Implemented `adjudicate_unauthorized_transaction(self, cart_mandate)` method:
  - [✅] Prints dispute header: "=== ADJUDICATING: Unauthorized Transaction ==="
  - [✅] Prints claim: "User claims: 'I never approved this purchase'"
  - [✅] Prints evidence being examined
  - [✅] Verifies user's signature on CartMandate
  - [✅] **Logic:**
    - [✅] If signature is VALID → User DID approve → Claim REJECTED
    - [✅] If signature is INVALID → User did NOT approve → Claim UPHELD
  - [✅] Prints clear judgment with reasoning
  - [✅] Returns judgment as string: "REJECTED" or "UPHELD"
- [✅] Tested with `case_valid.json` (should reject claim)
- [✅] Tested with `case_unauthorized.json` (should uphold claim)

#### 3.2: Price Mismatch Dispute

- [✅] Implemented `adjudicate_price_mismatch(self, cart_mandate)` method:
  - [✅] Prints dispute header: "=== ADJUDICATING: Price Mismatch ==="
  - [✅] Prints claim: "User claims: 'Merchant charged more than agreed price'"
  - [✅] Prints cart total being examined
  - [✅] Verifies merchant's signature on CartMandate
  - [✅] **Logic:**
    - [✅] If signature is VALID → Data unchanged → Claim REJECTED
    - [✅] If signature is INVALID → Data was tampered → Claim UPHELD
  - [✅] Prints clear judgment with reasoning
  - [✅] Returns judgment as string
- [✅] Tested with `case_valid.json` (should reject claim)
- [✅] Tested with `case_tampered_price.json` (should uphold claim)

#### 3.3: Agent Error (Budget Exceeded) Dispute

- [✅] Implemented `adjudicate_agent_error(self, cart_mandate, intent_mandate)` method:
  - [✅] Prints dispute header: "=== ADJUDICATING: Agent Error ==="
  - [✅] Prints claim: "User claims: 'My agent exceeded my budget'"
  - [✅] Prints budget from IntentMandate
  - [✅] Prints total from CartMandate
  - [✅] Compares `cart.total_amount` vs `intent.max_amount`
  - [✅] **Logic:**
    - [✅] If cart total ≤ budget → Agent followed rules → Claim REJECTED
    - [✅] If cart total > budget → Agent violated rules → Claim UPHELD
  - [✅] Prints clear judgment with reasoning
  - [✅] Returns judgment as string
- [✅] Tested with valid budgets (should reject claim)
- [✅] Created test case with exceeded budget (should uphold claim)

#### 3.4: Full Verification Report

- [✅] Implemented `generate_full_report(self, intent_mandate, cart_mandate)` method:
  - [✅] Runs all verification checks:
    - [✅] Intent signature
    - [✅] Cart merchant signature
    - [✅] Cart user signature
    - [✅] Chain integrity
    - [✅] Budget compliance
  - [✅] Prints comprehensive report
  - [✅] Returns dictionary with all results
- [✅] Tested with all case files

**Notes/Issues:**
```
This phase was mainly about turning the verification results into actual dispute judgments. I made each adjudication method focus on one clear claim: unauthorized purchase, price mismatch, or budget exceeded. The most important part here was keeping the judgment tied directly to cryptographic evidence instead of subjective explanation, so every result is based on whether the signatures and mandate rules still hold.
```

---

### ✅ Phase 4: Creating the Command-Line Interface (Est. 10 hours)

**Goal:** Build user-friendly CLI for the adjudicator tool.

#### 4.1: Main Menu System

- [✅] Implemented `display_welcome()` function:
  - [✅] Prints ASCII art or styled header
  - [✅] Prints "AP2 Dispute Resolution Center"
  - [✅] Prints brief description

- [✅] Implemented `select_case_file()` function:
  - [✅] Lists available case files
  - [✅] Prompts user to enter filename
  - [✅] Validates file exists
  - [✅] Loads and returns case data
  - [✅] Handles errors gracefully

- [✅] Implemented `display_dispute_menu()` function:
  - [✅] Prints menu of dispute types:
    ```
    Select a dispute type:
    1. Unauthorized Transaction
    2. Price Mismatch (Overcharged)
    3. Agent Error (Exceeded Budget)
    4. Generate Full Verification Report
    5. Exit
    ```
  - [✅] Gets user choice
  - [✅] Validates input
  - [✅] Returns choice

#### 4.2: Main Program Flow

- [✅] Implemented `main()` function:
  - [✅] Displays welcome message
  - [✅] Creates Adjudicator instance
  - [✅] Prompts for case file selection
  - [✅] Loads case data
  - [✅] Shows basic case information (IDs, amounts)
  - [✅] Displays dispute menu
  - [✅] Calls appropriate adjudication method
  - [✅] Prints final judgment prominently
  - [✅] Asks if user wants to analyze another case
  - [✅] Handles all errors with clear messages

- [✅] Added `if __name__ == "__main__":` block to call main()

#### 4.3: Enhanced Output Formatting

- [✅] Added visual separators (===, ---, etc.)
- [✅] Used colors or emoji for status (✓, ✗, ⚠️)
- [✅] Made judgments stand out (UPPERCASE, borders)
- [✅] Added helpful explanations for each judgment
- [✅] Ensured all output is easy to read

#### 4.4: Final Testing

- [✅] Tested complete flow with `case_valid.json`:
  - [✅] Unauthorized Transaction → Claim REJECTED
  - [✅] Price Mismatch → Claim REJECTED
  - [✅] Agent Error → Claim REJECTED
  - [✅] Full Report → All checks PASS
- [✅] Tested with `case_tampered_price.json`:
  - [✅] Price Mismatch → Claim UPHELD
  - [✅] Shows merchant signature invalid
- [✅] Tested with `case_unauthorized.json`:
  - [✅] Unauthorized Transaction → Claim UPHELD
  - [✅] Shows user signature invalid
- [✅] Tested error handling:
  - [✅] Non-existent file
  - [✅] Invalid JSON
  - [✅] Corrupted data structures
- [✅] **Final Code Review:** Clean, working, well-documented

**Notes/Issues:**
```
I built the CLI so the project is easy to demonstrate from the terminal and the output is clear enough for presentation. I added both an interactive flow and command-line arguments so I can either click through the menus or run a case directly for faster testing. I also spent time improving the formatting of the output because the final judgment and the reason behind it need to be obvious immediately.
```

---

### ✅ Phase 5: Documentation & Demo Prep (Est. 18 hours)

**Goal:** Prepare comprehensive documentation and demonstration.

#### 5.1: Code Documentation

- [✅] Added docstrings to all functions and methods
- [✅] Added inline comments explaining complex logic
- [✅] Documented all verification rules
- [✅] Explained the non-repudiation concept in comments

#### 5.2: Test Case Documentation

- [✅] Documented what each JSON case file represents
- [✅] Added comments in JSON files explaining signatures
- [✅] Created a test cases summary document

#### 5.3: Demo Preparation

- [✅] Practiced running through complete demo
- [✅] Prepared talking points:
  - [✅] Why traditional dispute resolution fails for AI agents
  - [✅] How cryptographic proof eliminates ambiguity
  - [✅] The difference between subjective vs. mathematical judgment
  - [✅] Real-world implications for trust in AI commerce
- [✅] Prepared "Demo 1: Invalid Claim" script:
  - [✅] Load `case_valid.json`
  - [✅] Select "Unauthorized Transaction"
  - [✅] Show judgment: CLAIM REJECTED
  - [✅] Explain: valid signature proves user approved
- [✅] Prepared "Demo 2: Valid Claim" script:
  - [✅] Load `case_tampered_price.json`
  - [✅] Select "Price Mismatch"
  - [✅] Show judgment: CLAIM UPHELD
  - [✅] Explain: invalid signature proves data was altered
- [✅] Prepared "Demo 3: Full Verification" script:
  - [✅] Show all verification checks
  - [✅] Explain each component of the mandate chain
- [✅] Increased terminal font size for presentation
- [✅] Tested demo flow 3+ times

#### 5.4: Project Completion

- [✅] All code is complete and tested
- [✅] All three dispute types work correctly
- [✅] CLI is user-friendly and clear
- [✅] Error handling is robust
- [✅] Documentation is comprehensive
- [✅] Demo is practiced and ready
- [✅] **Code Complete:** Ready for presentation

**Notes/Issues:**
```
At the end of the project, I focused on making the work presentation-ready by documenting the files, organizing the test cases, and checking that each dispute flow behaves as expected. I also made sure the README reflects Boris Aleksandrov's version of the project instead of the original Berk template. The final result is a small but complete adjudication tool that can explain how AP2 creates dispute-grade evidence through signed mandate chains.
```

---

## 📊 Time Tracking

Track your actual time spent on each phase:

| Phase | Estimated | Actual | Notes |
|-------|-----------|--------|-------|
| Phase 0: Setup | 2h | 1h | |
| Phase 1: Data Loading | 10h | 9h | |
| Phase 2: Verification Engine | 24h | 22h | |
| Phase 3: Dispute Logic | 20h | 19h | |
| Phase 4: CLI Interface | 10h | 9h | |
| Phase 5: Documentation | 18h | 15h | |
| **Total** | **64h** | **75h** | |

---

## 🎯 Definition of Done

Your project is complete when ALL of these are true:

- ✅ `python adjudicator.py` runs without errors
- ✅ Can load and parse all JSON case files
- ✅ All three dispute types adjudicate correctly:
  - Unauthorized Transaction
  - Price Mismatch
  - Agent Error (Budget Exceeded)
- ✅ Verification engine correctly validates signatures
- ✅ CLI is user-friendly with clear menus
- ✅ Output clearly shows judgment and reasoning
- ✅ Demo prepared with all three scenarios
- ✅ Code is clean, commented, and documented
- ✅ Can explain how cryptographic proof differs from traditional disputes

---

## 🆘 Getting Help

**If you're stuck:**

1. Review the main project README in parent folder
2. Check that JSON case files have correct structure
3. Verify signatures were calculated using same secret keys
4. Test each method independently before integration

**Common Issues:**
- **"Signature always invalid"** → Check you're using same secret keys that created signatures
- **"Cannot load JSON"** → Verify JSON syntax (use jsonlint.com)
- **"dataclass errors"** → Ensure field names match exactly between JSON and dataclass
- **"Import errors"** → Make sure all `.py` files are in same directory

---

## 💡 Key Concepts to Master

**Non-Repudiation:**
- A party cannot deny they signed something
- Cryptographic signatures provide mathematical proof
- Different from traditional "he said, she said" disputes

**Dispute-Grade Evidence:**
- Evidence strong enough to definitively resolve disputes
- Created automatically by AP2 protocol
- Based on cryptography, not human interpretation

**Verification vs. Subjective Judgment:**
- Traditional: "Is this receipt authentic?"
- AP2: "Does this signature mathematically match the data?"
- No ambiguity, no interpretation needed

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

**Good luck with your project, Boris! 🚀**

Remember: You're building the future of automated, trustworthy dispute resolution. This project demonstrates how mathematical proof can replace subjective judgment in resolving conflicts.