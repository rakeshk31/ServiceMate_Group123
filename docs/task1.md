# ServiceMate -- Task 1: Design

**Course:** AIMLCZG521 -- Conversational AI\
**Assignment:** Group Assignment 1\
**Group:** 123\
**Variant:** V16 -- Library Services with Small Context Window

------------------------------------------------------------------------

## 1(a) Service description

### Service overview

ServiceMate is a conversational library-service assistant for registered
library members, including students, faculty members and other library
customers. It helps them make common library enquiries through a chat
interface.

Group 123 is assigned **Variant V16 -- Library Services**. Its special
challenge is a **small context window**: the complete prompt, including
a 400-token reply reserve, must fit within 3,000 tokens. ServiceMate
therefore manages conversation history and relevant memory carefully and
records what is removed when the context limit is approached.

### Three main services

1.  **Search a book**
    -   Search the library catalogue using a title, author or keyword.
    -   Return matching book details, including book ID, title, author,
        category and availability.
    -   Ask for clarification when the search details are missing or
        unclear.
2.  **Reserve a book**
    -   Accept a reservation request for a selected book.
    -   Validate the customer and book, and check availability.
    -   Ask for explicit customer confirmation before creating the
        reservation.
    -   Return a reservation reference only after the database confirms
        success.
    -   Prevent duplicate reservations when a request is repeated.
3.  **Check fines**
    -   Retrieve the current customer's fine records.
    -   Display the fine amount and payment status.
    -   Clearly report when no fine is pending.

### What ServiceMate must never do

-   Never reserve a book without explicit customer confirmation.
-   Never reserve an unavailable book or create a reservation for an
    invalid customer or book.
-   Never create duplicate reservations for a repeated request.
-   Never disclose one customer's reservations or fines to another
    customer.
-   Never invent book details, availability, fine amounts or reservation
    references.
-   Never claim that a reservation succeeded unless the database
    operation succeeded.
-   Never treat requests outside the three supported services as
    supported tasks; politely explain the service scope.
-   Never silently exceed the 3,000-token context budget or remove the
    response reserve. Record what context was trimmed.

------------------------------------------------------------------------

## 1(b) Architecture

### Architecture diagram

The diagram maps the design to the starter project's actual modules and
functions. **The current starter implementation uses a deterministic
intent parser. A live LLM call is not yet connected to the execution
path.**

``` mermaid
flowchart TD
    U[Library member] --> UI[Streamlit UI<br/>app.py]
    UI --> CM[Conversation manager<br/>run_turn()]
    UI <--> CS[Conversation state<br/>st.session_state.history]
    CM --> CB[Context budget manager<br/>fit_context()]
    CB --> IP[Intent parser<br/>parse_intent()]
    IP -. planned LLM adapter .-> LLM[LLM<br/>not connected in current baseline]
    IP --> RP[Request routing / workflow]
    RP --> T1[search_books()]
    RP --> T2[availability()]
    RP --> T3[reserve()]
    RP --> T4[customer_fines()]
    T1 --> DB[(SQLite database<br/>connect())]
    T2 --> DB
    T3 --> DB
    T4 --> DB
    CM <--> MEM[Long-term memory<br/>remember() / recall() / forget()]
    MEM <--> DB
    CM --> LOG[JSONL event log<br/>log() → data/run_log.jsonl]
    CM --> UI
```

### Components and actual code mapping

  ----------------------------------------------------------------------------
  Component               Actual file/function         Responsibility
  ----------------------- ---------------------------- -----------------------
  User interface          `app.py` -- Streamlit        Accepts customer
                          interface                    selection and chat
                                                       messages, and displays
                                                       responses.

  Conversation manager    `servicemate.py` --          Coordinates context
                          `run_turn()`                 preparation, intent
                                                       detection, tool
                                                       execution, response
                                                       generation and logging.

  Context manager         `fit_context()`              Estimates prompt size,
                                                       reserves response space
                                                       and trims older context
                                                       under the V16 limit.

  Intent detection        `parse_intent()`             Routes requests to
                                                       search, reserve, fines,
                                                       memory or out-of-scope
                                                       handling in the current
                                                       baseline.

  LLM                     Not connected in current     A system-prompt
                          baseline                     definition exists, but
                                                       the current execution
                                                       path uses deterministic
                                                       parsing rather than a
                                                       live model API.

  Search tool             `search_books()`             Searches the book
                                                       catalogue.

  Availability tool       `availability()`             Checks whether a
                                                       specified book is
                                                       available.

  Reservation tool        `reserve()`                  Validates and creates a
                                                       reservation after
                                                       confirmation; checks
                                                       availability and uses a
                                                       request key to prevent
                                                       duplicate changes.

  Fine tool               `customer_fines()`           Retrieves fine records
                                                       for the selected
                                                       customer.

  Database                SQLite -- created through    Stores customers,
                          `connect()`                  books, loans,
                                                       reservations, fines and
                                                       memory records.

  Conversation state      `app.py` --                  Holds current chat
                          `st.session_state.history`   history during the
                                                       Streamlit session.

  Long-term memory        `remember()`, `recall()`,    Stores, retrieves and
                          `forget()` and SQLite        removes supported
                          `memory` table               customer memory.

  Logging                 `log()` --                   Records events such as
                          `data/run_log.jsonl`         user turns,
                                                       context-budget
                                                       calculations and tool
                                                       observations.
  ----------------------------------------------------------------------------

### Main design choices

1.  **Streamlit for the user interface:** It provides a simple chat
    interface and is quick to demonstrate. A separate web front end
    would add development effort without improving the core experiment.

2.  **SQLite for persistent data:** The assignment uses a small
    controlled library dataset. SQLite is simple to run locally or in
    Google Colab and supports relational tables. A remote database
    server would add unnecessary deployment complexity for this
    prototype.

3.  **Separate functions for library tools:** Search, availability,
    reservation and fine retrieval are separate functions. This keeps
    operations modular and makes validation and testing easier than
    using one large function for every service.

4.  **Separate conversation state and long-term memory:** Streamlit
    session history stores the current conversation. The SQLite memory
    table stores persistent memory. Old chat turns can therefore be
    trimmed without deleting deliberately stored long-term facts.

5.  **Explicit context-budget management:** `fit_context()` estimates
    tokens used by system instructions, user input, history, memory,
    tool results, reply reserve and overhead. It trims older history
    first and records removed content. This directly addresses the V16
    challenge.

6.  **Deterministic baseline before LLM integration:** `parse_intent()`
    makes the initial system predictable and easy to debug. A live LLM
    with structured output can later improve natural-language
    understanding, but its calls, settings, token counts and outputs
    must be implemented and logged before the report claims LLM-based
    results.

### Alternatives considered and rejected

  -----------------------------------------------------------------------
  Alternative             Decision                Reason
  ----------------------- ----------------------- -----------------------
  One large function for  Rejected                Mixes unrelated logic
  all services                                    and makes testing and
                                                  maintenance harder.

  Remote database server  Rejected for this       Adds setup complexity
                          prototype               for a small assignment
                                                  dataset.

  Send the full           Rejected                Can exceed the
  conversation history                            3,000-token context
  every turn                                      limit and wastes
                                                  tokens.

  Store every past        Rejected                Retains irrelevant
  conversation                                    information and can
  permanently as memory                           increase context size.

  Reserve immediately     Rejected                Reservation changes
  without confirmation                            library data and
                                                  requires explicit
                                                  customer approval.

  Claim a live LLM is     Rejected                The current code path
  already integrated                              uses deterministic
                                                  intent parsing.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1(c) Choosing the right pattern

The three customer-facing functions are book search, book reservation
and fine checking. The orchestration pattern is selected according to
the complexity and risk of each request. A simple read-only request does
not need a fully autonomous agent.

  -----------------------------------------------------------------------
  Customer request        Suitable pattern        Reason
  ----------------------- ----------------------- -----------------------
  "Find *The Alchemist*." **Router / direct tool  The intent and input
                          call (no agent)**       are clear. Route
                                                  directly to
                                                  `search_books()`. No
                                                  multi-step planning is
                                                  needed.

  "Show me books written  **Router / direct tool  This is a catalogue
  by A.P.J. Abdul Kalam." call (no agent)**       search by author. The
                                                  search tool can return
                                                  the matching records
                                                  directly.

  "How much fine do I     **Router / direct tool  This is a read-only
  have?"                  call (no agent)**       request. Route to
                                                  `customer_fines()` for
                                                  the current customer.

  "Reserve *The           **Fixed workflow**      The system must
  Alchemist* for me."                             identify the book,
                                                  validate the customer,
                                                  check availability, ask
                                                  for confirmation and
                                                  then create the
                                                  reservation. The steps
                                                  and safety conditions
                                                  are known.

  "Is *The Alchemist*     **Multi-step workflow / The system must
  available? If yes,      constrained ReAct**     identify the book,
  reserve it for me."                             check availability, ask
                                                  for confirmation and
                                                  reserve only after
                                                  confirmation. The next
                                                  action depends on the
                                                  tool observation.

  "Reserve book B001."    **Fixed workflow with   The book ID is
                          confirmation**          supplied, but the
                                                  system must still
                                                  validate availability
                                                  and obtain explicit
                                                  confirmation before
                                                  changing the database.

  "Check my fine and find **Router with two       This contains two
  *The Alchemist*."       independent tool        supported read-only
                          calls**                 requests. The system
                                                  can call the fine and
                                                  search tools and
                                                  combine the results.

  "Tell me the latest     **Out-of-scope          This is outside the
  cricket score."         response; no agent**    three library services.
                                                  Calling library tools
                                                  or starting an agent
                                                  loop is unnecessary.
  -----------------------------------------------------------------------

### Why an agent is not needed for every request

A direct router is more suitable for simple requests such as searching
for a book or checking fines. These requests have a clear intent,
require one read-only tool call and do not require the assistant to
decide among dependent actions.

A constrained agent or workflow is useful for a multi-step reservation
because the next step depends on the availability result and customer
confirmation. The agent must still follow fixed rules: it cannot skip
confirmation or override the database's availability result.

**Implementation note:** The current starter code implements basic
intent routing and reservation confirmation. It does not yet implement a
full LLM-driven ReAct planner or complete multi-intent orchestration.
The patterns above describe the selected design; claim full
implementation only after the corresponding code and tests have been
added.

------------------------------------------------------------------------

## 1(d) Agent lifecycle

The lifecycle consists of five stages:

1.  **Understand** -- identify the customer's intent, entities and
    missing information.
2.  **Plan** -- select the tool or sequence of tools.
3.  **Act** -- call the selected tool with validated inputs.
4.  **Observe** -- inspect the actual tool/database result and decide
    what to do next.
5.  **Respond** -- provide an answer grounded in the observed result.

The examples below use outputs generated by the current ServiceMate
baseline and recorded in `data/run_log.jsonl`. They are actual baseline
outputs, not simulated LLM responses.

### Example 1: Search for a book (single-step request)

**Customer request:** "Search The Alchemist"

  ------------------------------------------------------------------------------------
  Lifecycle stage         What ServiceMate does   Observed result
  ----------------------- ----------------------- ------------------------------------
  Understand              `parse_intent()`        Intent: `search`; query:
                          identifies a            `The Alchemist`.
                          book-search request and 
                          extracts the phrase.    

  Plan                    Selects the catalogue   `search_books(c, "The Alchemist")`
                          search tool.            

  Act                     Executes the search     Search tool is called.
                          against SQLite.         

  Observe                 Reads the returned      `B001 – The Alchemist`; author
                          catalogue record.       `Paulo Coelho`; category `Fiction`;
                                                  `available=1`.

  Respond                 Formats the result for  "Search results: B001 --- The
                          the customer.           Alchemist by Paulo Coelho
                                                  (available)."
  ------------------------------------------------------------------------------------

**Actual context-budget log for this turn**

  Logged field               Value
  ------------------------ -------
  Estimated tokens             159
  Maximum context budget     3,000
  System                       133
  User                           5
  History                        1
  Memory                         1
  Tools                          1
  Reply reserve                  7
  Overhead                      11
  Removed context items       None

The component estimates add up to 159 tokens. The implementation uses a
character-based estimate (`tok()`), approximately characters divided by
four. These are estimates, not exact tokenizer measurements.

### Example 2: Check customer fines (single-step request)

**Customer request:** "Check fines"

  ----------------------------------------------------------------------------------
  Lifecycle stage         What ServiceMate does   Observed result
  ----------------------- ----------------------- ----------------------------------
  Understand              `parse_intent()`        Intent: `fines`.
                          identifies a fine       
                          enquiry.                

  Plan                    Selects fine retrieval  `customer_fines(c, customer_id)`
                          for the current         
                          customer.               

  Act                     Executes the fine query Fine tool is called for the
                          against SQLite.         selected customer.

  Observe                 Reads the fine records  For customer `C100`, fine `F001`
                          returned by the         is ₹50 and unpaid.
                          database.               

  Respond                 Displays amount and     "Your outstanding fine is ₹50.00."
                          payment status.         
  ----------------------------------------------------------------------------------

**Actual context-budget log:** 158 estimated tokens out of 3,000; no
context items were removed.

### Example 3: Reserve a book (multi-step request with confirmation)

**Customer request:** "Reserve The Alchemist"

A reservation changes library data. ServiceMate must not create it until
the customer confirms.

#### Turn 1 -- Request and confirmation gate

  --------------------------------------------------------------------------------------
  Lifecycle stage         What ServiceMate does   Observed result
  ----------------------- ----------------------- --------------------------------------
  Understand              Detects a reservation   Intent: `reserve`.
                          request for the         
                          selected book.          

  Plan                    Requires explicit       Reservation must not yet be committed.
                          confirmation before     
                          creating the            
                          reservation.            

  Act                     Calls the reservation   `reserve(..., confirmed=False, ...)`
                          workflow without        
                          confirmation.           

  Observe                 Inspects the tool       Status: `confirmation_required`.
                          result.                 

  Respond                 Asks the customer to    "Please confirm before I reserve this
                          confirm.                book."
  --------------------------------------------------------------------------------------

**Actual context-budget log:** 159 estimated tokens out of 3,000; no
context items were removed.

#### Turn 2 -- Customer confirms

**Customer request:** "Yes, confirm the reservation."

  -------------------------------------------------------------------------------------------------
  Lifecycle stage         What ServiceMate does   Observed result
  ----------------------- ----------------------- -------------------------------------------------
  Understand              Interprets the reply as Confirmation: `true` in the CLI/test run.
                          confirmation of the     
                          pending reservation.    

  Plan                    Continues the           Call reservation tool with confirmation and
                          reservation for the     request key.
                          same customer and book. 

  Act                     Executes the            `reserve(..., confirmed=True, request_key=...)`
                          reservation operation.  

  Observe                 Inspects the database   Status: `success`; reservation reference:
                          operation result.       `R4BD3D473`; book: `The Alchemist`.

  Respond                 Confirms only after the "Your reservation for The Alchemist was
                          successful tool result. successful. Reservation ID: R4BD3D473."
  -------------------------------------------------------------------------------------------------

**Actual context-budget log:** 159 estimated tokens out of 3,000; no
context items were removed.

### Token measurement limitation and required instrumentation

The current `run_log.jsonl` records an estimated token count for the
complete turn and a breakdown by prompt component. It does **not**
record separate token counts for Understand, Plan, Act, Observe and
Respond. Tool calls in the current baseline are also not separate LLM
calls. It would therefore be incorrect to invent token counts for each
lifecycle stage.

For the final submission, add stage-level logging around the lifecycle.
If a live LLM is integrated, record the model-reported input and output
token counts for every LLM call. For tool execution, record the tool
name, input, output, duration and status. Tool execution itself should
not be labelled as LLM tokens. Replace or supplement the tables above
with measured stage-level values from the final run.

A suitable event structure is:

``` json
{
  "session_id": "S001",
  "turn_id": "T003",
  "stage": "understand",
  "input_summary": "Customer requests reservation for B001",
  "output_summary": "Intent=reserve; book_id=B001",
  "model": "actual-model-name-or-deterministic-parser",
  "input_tokens": null,
  "output_tokens": null,
  "tool_name": null,
  "tool_status": null
}
```

Keep token values as `null` until measured. Do not present estimates as
exact counts.

### Summary of Task 1

ServiceMate is designed as a library-service assistant with three
functions: book search, book reservation and fine checking. Its
architecture separates the user interface, conversation manager, tools,
database, short-term conversation state, long-term memory and event
logging. Direct routing is preferred for simple read-only requests,
while a controlled multi-step workflow is used for reservations. The
current baseline demonstrates real search, fine and reservation outputs
and keeps estimated context usage well below the 3,000-token limit for
these sample turns. However, the present code uses deterministic intent
parsing and turn-level token estimates. A live LLM, full ReAct planner
and stage-level token instrumentation must be added before reporting
those as implemented results.

------------------------------------------------------------------------

## References to assignment requirements

-   Group 123 is assigned Variant V16: Library Services with the Small
    Context Window challenge (assignment page 3).
-   V16 requires the complete prompt, including a 400-token reply
    reserve, to fit within 3,000 tokens and requires showing what is cut
    each turn (assignment page 3).
-   Task 1(a)--1(d) require the service description, architecture,
    orchestration-pattern choices and lifecycle evidence with tokens
    (assignment pages 4--5).
