# AP2 Simulation Project - BorisAleksandrov


**Project:** Simulating Secure AI Transactions (AP2)
**Student:** BorisAleksandrov

**Estimated Time:** 64 hours

---

## 📋 Project Checklist

Use this checklist to track your progress through the project. Check off each item as you complete it.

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
  ├── simulation.py
  └── README.md (this file)
  ```
- [✅] Read the main project README in parent folder
- [✅] Understand the AP2 protocol concepts (IntentMandate, CartMandate, PaymentMandate)

---

### ✅ Phase 1: Data Modeling (Est. 10 hours)

**Goal:** Create the dataclass structures for all three mandate types.

- [✅] Created `mandates.py` file
- [✅] Imported required modules (`dataclasses`, `typing`)
- [✅] Defined `CartItem` dataclass with fields:
  - [✅] `item_id: str`
  - [✅] `description: str`
  - [✅] `price: float`
  - [✅] `quantity: int`
- [✅] Defined `IntentMandate` dataclass with fields:
  - [✅] `intent_id: str`
  - [✅] `max_amount: float`
  - [✅] `allowed_categories: List[str]`
  - [✅] `requires_human_approval: bool`
  - [✅] `user_signature: str = ""`
- [✅] Defined `CartMandate` dataclass with fields:
  - [✅] `cart_id: str`
  - [✅] `parent_intent_id: str`
  - [✅] `items: List[CartItem]`
  - [✅] `total_amount: float`
  - [✅] `currency: str`
  - [✅] `expiration: str`
  - [✅] `merchant_signature: str = ""`
  - [✅] `user_signature: str = ""`
- [✅] Defined `PaymentMandate` dataclass with fields:
  - [✅] `payment_id: str`
  - [✅] `parent_cart_id: str`
  - [✅] `amount: float`
  - [✅] `currency: str`
  - [✅] `human_present: bool`
  - [✅] `agent_id: str`
- [✅] Tested `mandates.py` runs without errors (`python mandates.py`)
- [✅] **Code Review:** Reviewed code for clarity and correctness

**Notes/Issues:**
```
Created all required dataclasses in mandates.py and confirmed the fields match the project requirements.
No major issues in this phase.
```

---

### ✅ Phase 2: Cryptographic Functions (Est. 8 hours)

**Goal:** Implement signing and verification using SHA-256 hashing.

- [✅] Created `crypto.py` file
- [✅] Imported required modules (`hashlib`, `json`)
- [✅] Implemented `sign(data_object, secret_key)` function:
  - [✅] Converts dataclass to JSON string with sorted keys
  - [✅] Combines JSON string with secret key
  - [✅] Returns SHA-256 hash as hexadecimal string
- [✅] Implemented `verify(data_object, signature, secret_key)` function:
  - [✅] Re-signs the data object
  - [✅] Compares new signature with provided signature
  - [✅] Returns `True` if match, `False` otherwise
- [✅] Added test code at bottom of file (in `if __name__ == "__main__"` block)
- [✅] Tested `crypto.py` and verified output shows:
  - [✅] A signature hash string
  - [✅] `Verification: True`
- [✅] **Code Review:** Ensured functions handle edge cases properly

**Notes/Issues:**
```
Implemented SHA-256 signing and verification in crypto.py.
Verified that unchanged data passes verification and consistent serialization is important for correct signatures.
```

---

### ✅ Phase 3: Simulation Logic (Est. 28 hours)

**Goal:** Build the complete transaction simulation with all roles.

#### 3.1: Basic Setup

- [✅] Created `simulation.py` file
- [✅] Imported all necessary modules and classes
- [✅] Defined `USER_SECRET_KEY` constant
- [✅] Defined `MERCHANT_SECRET_KEY` constant
- [✅] Created `PRODUCT_CATALOG` dictionary with at least 3 products

#### 3.2: User Role Implementation

- [✅] Implemented `create_user_intent()` function:
  - [✅] Prompts user for max amount
  - [✅] Prompts user for allowed categories
  - [✅] Creates `IntentMandate` instance
  - [✅] Signs the mandate with user's secret key
  - [✅] Prints mandate details as JSON
  - [✅] Returns signed intent
- [✅] Tested function independently

#### 3.3: Shopping Agent Implementation

- [✅] Implemented `agent_finds_product(intent)` function:
  - [✅] Verifies intent signature
  - [✅] Searches product catalog for matches
  - [✅] Checks price against `max_amount`
  - [✅] Checks category against `allowed_categories`
  - [✅] Creates `CartItem` for found product
  - [✅] Creates `CartMandate` with correct `parent_intent_id`
  - [✅] Returns cart or `None` if no match
- [✅] Tested function with valid and invalid intents

#### 3.4: Merchant Role Implementation

- [✅] Implemented `merchant_signs_cart(cart)` function:
  - [✅] Prints cart for review
  - [✅] Signs cart with merchant's secret key
  - [✅] Stores signature in `cart.merchant_signature`
  - [✅] Prints confirmation
  - [✅] Returns signed cart
- [✅] Tested function

#### 3.5: User Approval Implementation

- [✅] Implemented `user_approves_cart(cart)` function:
  - [✅] Displays cart items and total
  - [✅] Prompts user for approval (yes/no)
  - [✅] If approved: co-signs cart with user's secret key
  - [✅] Stores signature in `cart.user_signature`
  - [✅] Returns approved cart or `None`
- [✅] Tested both approval and rejection flows

#### 3.6: Payment Processor Implementation

- [✅] Implemented `process_payment(intent, cart)` function with verification:
  - [✅] Verifies user's signature on IntentMandate
  - [✅] Verifies cart references correct intent (`parent_intent_id`)
  - [✅] Verifies merchant's signature on CartMandate
  - [✅] Verifies user's signature on CartMandate
  - [✅] Verifies cart total doesn't exceed intent `max_amount`
  - [✅] Creates `PaymentMandate` if all checks pass
  - [✅] Prints clear success or failure message
  - [✅] Returns `True` or `False`
- [✅] Tested with valid transaction
- [✅] Tested with tampered data (should fail)

**Notes/Issues:**
```
Implemented the main simulation logic for the user, agent, merchant, approval, and payment processor.
A signature verification issue appeared after user co-signing the cart, but it was fixed by using stable signing payloads.
```

---

### ✅ Phase 4: Main Flow & Tampering Demo (Est. 18 hours)

**Goal:** Connect all components and demonstrate security features.

#### 4.1: Main Function

- [✅] Implemented `main()` function that:
  - [✅] Prints welcome header
  - [✅] Calls `create_user_intent()`
  - [✅] Calls `agent_finds_product()`
  - [✅] Handles case where no product found
  - [✅] Calls `merchant_signs_cart()`
  - [✅] Calls `user_approves_cart()`
  - [✅] Handles case where user rejects
  - [✅] Calls `process_payment()`
  - [✅] Prints final success or failure message
- [✅] Tested complete flow from start to finish

#### 4.2: Tampering Demonstration

- [✅] Implemented `demonstrate_tampering()` function:
  - [✅] Creates and signs a test IntentMandate
  - [✅] Modifies data after signing (e.g., changes `max_amount`)
  - [✅] Attempts to verify tampered data
  - [✅] Prints clear demonstration that tampering is detected
- [✅] Added prompt in main to optionally run tampering demo
- [✅] Tested tampering demo shows signature verification fails

#### 4.3: Final Testing

- [✅] Ran complete simulation successfully (happy path)
- [✅] Tested with different budget amounts
- [✅] Tested with different category restrictions
- [✅] Tested rejection scenarios
- [✅] Tested tampering detection
- [✅] All print statements are clear and informative
- [✅] **Final Code Review:** Clean, commented, working code

**Notes/Issues:**
```
Connected the full flow in main() and added the tampering demonstration.
Tested both successful transactions and tampering detection.
```

---

### ✅ Phase 5: Documentation & Demo Prep (Est. 8 hours)

**Goal:** Prepare for demonstration and finalize documentation.

- [✅] Added comments explaining complex sections of code
- [✅] Ensured all functions have docstrings
- [✅] Tested simulation 3+ times to ensure reliability
- [✅] Practiced explaining each step verbally
- [✅] Prepared demo script (see main README)
- [✅] Identified key talking points for presentation:
  - [✅] What problem AP2 solves
  - [✅] How mandate chain works
  - [✅] Importance of dual signatures
  - [✅] Why tampering detection matters
- [✅] Increased terminal font size for presentation
- [✅] **Code Complete:** All functionality implemented and tested

**Notes/Issues:**
```
Added comments and docstrings, reviewed the code, and prepared the demo talking points.
Tested the simulation multiple times to improve reliability and presentation readiness.
```

---

## 📊 Time Tracking

Track your actual time spent on each phase:

| Phase | Estimated | Actual | Notes |
|-------|-----------|--------|-------|
| Phase 0: Setup | 2h | 2h | |
| Phase 1: Data Modeling | 10h | 7h | |
| Phase 2: Crypto Functions | 8h | 9h | |
| Phase 3: Simulation Logic | 28h | 25h | |
| Phase 4: Main Flow & Demo | 18h | 20h | |
| Phase 5: Documentation | 8h | 6h | |
| **Total** | **64h** | **69h** | |

---

## 🎯 Definition of Done

Your project is complete when ALL of these are true:

-   All checkboxes above are checked
-  `python simulation.py` runs without errors
-  Simulation completes full transaction successfully
-  Tampering demonstration correctly detects modifications
-  All five verification checks pass in payment processor
-  Code is clean, commented, and understandable
-  You can explain each component verbally
-  Demo is practiced and ready to present

---

## 🆘 Getting Help

**If you're stuck:**

1. Review the main project README in parent folder
2. Check the Troubleshooting section in main README
3. Review the official AP2 documentation
4. Ask specific questions with error messages

**Common Issues:**
- Import errors? Make sure all three `.py` files are in same directory
- Signature verification failing? Check you're using same secret key
- Virtual environment issues? See setup section in main README

---

## 📝 Daily Progress Log

Use this section to track daily progress:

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

**Good luck with your project, Berk! 🚀**

Remember: The goal is to understand how AP2 creates trust in AI commerce through verifiable authorization chains and tamper-evident signatures.
