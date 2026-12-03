#  Reflections



### Assumptions 

### 1. Supply Consumption

- **Question:** What does supply consumption look like on an average
  day, a busy day, and a slow day?
- **Assumption:** We are working with a large health clinic and need
  to treat the inventory accordingly. We need to understand consumption
  rates across items and categories.
- **Risk:** Underestimating consumption can result in shortages.
  Overestimating consumption can lead to excess stock, unnecessary
  spending, and limited storage space. We would need historical data
  with timestamps to accurately measure daily consumption.

### 2. Low Stock

- **Question:** What quantity constitutes low stock?
- **Assumption:** Not all supplies should have the same low stock limit.
  We need to account for the importance, availability, consumption
  rate, and storage requirements of each category.

  | Category   | Low Stock Limit |
  |------------|-----------------|
  | PPE        | 25              |
  | Wound Care | 20              |
  | Medication | 30              |
  | Equipment  | 15              |

  An item is considered low stock when its quantity falls below
  its category's limit. The default limit is 15.

- **Risk:** These limits may not accurately reflect the clinic's
  needs. I would confirm them with Priya's team and compare them
  against historical consumption rates.

### 3. Inventory Management

- **Question:** How much stock can we maintain to meet demand
  without taking up unnecessary space?
- **Assumption:** Different supplies require different inventory
  management strategies.

  - **Just-in-Time (JIT):** Supplies that are frequently used,
    easily ordered, and delivered relatively quickly. We should
    still maintain a minimum amount of safety stock.

  - **Just-in-Case (JIC):** Essential medications, emergency
    supplies, and supplies with longer delivery times. We should
    maintain additional stock in case of emergencies or delays.

- **Risk:** JIT can result in shortages if deliveries are delayed.
  JIC can result in excess stock, expired supplies, and limited
  storage space. We would need to confirm delivery times, storage
  capacity, and consumption rates with Priya's team.

This research helped inform my category-specific low stock limits.
The program does not currently automate replenishment.

### 4. Transaction Structure

- **Question:** What fields are required for each transaction?
- **Assumption:** Each row represents one transaction.

  | Command | Required Fields              |
  |---------|------------------------------|
  | ADD     | command, item, qty, category |
  | REMOVE  | command, item, qty           |
  | SEARCH  | command, item                |

  - ADD increases the running total.
  - REMOVE decreases the running total.
  - SEARCH looks up an item without changing its quantity.
  - Quantities must be non-negative integers.

- **Risk:** Missing fields can cause an indexing error
  (`IndexError`). Invalid quantities can cause a conversion error
  (`ValueError`). I use `validate_line()` to check each transaction
  before processing it.

### 5. Intended Audience

- **Question:** Who will be accessing this data, and how should
  it be presented?
- **Assumption:** Priya's team will be accessing this data.
  They are not programmers, so the output should be easy to read
  and understand.
- **Risk:** Unorganized or unclear output may make it difficult
  to identify shortages and understand transaction results.

My program provides:

- Inventory organized by category
- Processing logs showing skipped and fixed transactions
- Search results
- Low stock report, sorted by lowest quantity
- JSON export for future use


## Edge-Cases found and handled

### 1. Blank Lines — Lines 25 and 95

**Input:** `''`

- **Problem:** No transaction data (Missing Data).
- **Handled:** Used `line.strip()` to check for empty lines.
- **Result:** SKIPPED — Blank Line.

### 2. Missing Quantity — Line 141

**Input:** `ADD,Gauze Pads 4x4,,Wound Care`

- **Problem:** Quantity is missing and cannot be cast to an
  integer (`ValueError`).
- **Handled:** Used `try/except` to catch the exception.
- **Result:** SKIPPED — qty is not a number.

### 3. Invalid Quantity — Lines 147 and 155

**Input:**

- `ADD,Saline Solution 500mL,five,Medication`
- `ADD,Medical Tape,N/A,Wound Care`

- **Problem:** Quantity contains a string that cannot be cast
  to an integer (`ValueError`).
- **Handled:** Used `try/except` to catch the exception.
- **Result:** SKIPPED — qty is not a number.

### 4. Lowercase Command - Line 283

**Input:** `add,Surgical Face Masks,5,PPE`

- **Problem:** Command is lowercase (Formatting Error).
- **Handled:** Used `.strip().upper()` to standardize the command.
- **Result:** FIXED — command case fixed.

### 5. Unknown Command — Line 328

**Input:** `ADDD,Blood Pressure Cuffs,5,Equipment`

- **Problem:** ADDD is not a supported command (Validation Error).
- **Handled:** Checked the command against ADD, REMOVE, and SEARCH.
- **Result:** SKIPPED — unknown command or wrong field count.

### 6. Incorrect Field Count — Lines 358 and 374

**Input:**

- `ADD,Elastic Bandages,7,Wound Care,extra,fields`
- `REMOVE,Acetaminophen 500mg`

- **Problem:** Incorrect number of fields (Validation Error).
  Accessing a missing field could cause an `IndexError`.
- **Handled:** Used `len(parts)` to check the required field count
  for each command.
- **Result:** SKIPPED — unknown command or wrong field count.

### 7. Missing Item Name — Line 383

**Input:** `SEARCH,`

- **Problem:** Item name is blank (Missing Data).
- **Handled:** Used `.strip()` to check if the item name was empty.
- **Result:** SKIPPED — item name is blank.

### 8. Removing an Item That Does Not Exist - Lines 262 and 221

**Input:**

- `REMOVE,Another Fake Item,1`
- `REMOVE,Nonexistent Item Nobody Ever Added,3`

- **Problem:** Item does not exist in inventory (Lookup Failure).
- **Handled:** Used `find_item()` to search for the item.
  If it returns `None`, the transaction is skipped.
- **Result:** SKIPPED — ITEM NOT FOUND.

### 9. Removing More Than Current Stock - Line 264

**Input:** `REMOVE,Alcohol Prep Pads,9999`

- **Problem:** Removing more than what is available would result
  in negative inventory (Business Logic Error).
- **Handled:** The `remove()` method checks if the amount is
  greater than `self.qty` before updating the stock.
- **Result:** SKIPPED — removed more than in stock.

### 10. Padded Whitespace - Line 348

**Input:** `ADD,  Hand Sanitizer 8oz  ,7,PPE`

- **Problem:** Extra whitespace could cause the same item to be
  stored as two separate objects (Data Consistency Error).
- **Handled:** Used `.strip()` to remove unnecessary whitespace.
- **Result:** FIXED — whitespace removed.

### Additional Reflection

A SEARCH for something that isn't there isn't a bad line.
It's a valid question with the answer "not found."

A REMOVE for a missing item is different because it couldn't
perform its intended task.

An unsuccessful REMOVE increases the skipped count, while
a missing SEARCH result does not.


## Function scope

A variable created inside a function belongs to that function's
local scope.

For example, `validate_line()` and `process_transactions()`
both contain a variable named `command`. Changing one does
not change the other because they belong to different scopes.

The `quantity` variable in `validate_line()` is used to validate
the input, while `self.qty` stores the item's actual stock count.
The `add()` and `remove()` methods intentionally update `self.qty`.

If every variable were visible everywhere, functions could
unintentionally overwrite each other's values, resulting in
inaccurate counts and unexpected behavior (Logic Errors).

Function scope allows each function to perform its own task
without unintentionally interfering with another.


## Search complexity: linear scan vs. dict lookup

I chose a nested dictionary because we need to organize supplies
by category and frequently look up items by name.

```python
inventory = {
    "PPE": {},
    "Wound Care": {},
    "Medication": {},
    "Equipment": {}
}
```

- Outer dictionary key = category
- Inner dictionary key = item name
- Inner dictionary value = Healthcare_Supply object

My `find_item()` function loops through each category and checks
if the item name exists within that dictionary.

```python
def find_item(inventory, name):
    for category in inventory.values():
        if name in category:
            return category[name]
    return None
```

### Time Complexity

- **Linear Scan — O(n):** Checks each item until a match is found.
- **Dictionary Lookup — O(1) on average:** Looks up an item by its key.
- **My Implementation — O(c) on average:** Checks each category,
  where c represents the number of categories.

Because my program has four fixed categories, the time complexity
is O(1) on average relative to the number of inventory items.

| Inventory Size | Linear Scan         | My Implementation  |
|----------------|---------------------|--------------------|
| 25 items       | Up to 25 checks     | Up to 4 categories |
| 10,000 items   | Up to 10,000 checks | Up to 4 categories |

If the inventory grows from 25 to 10,000 items, a linear scan
would require more checks. My implementation would still only
need to check a maximum of four categories, assuming the
number of categories remains the same.

   




>



## AI-assisted edge-case discovery

> **Instructions (delete before your final push):** your data file has
> more edge cases than the 3 you need, and real business data has
> problems nobody planted on purpose. In 1-2 sentences each: what prompt
> would you give an AI assistant to help you think of more kinds of bad
> or unexpected input than you found by hand? How would you check its
> suggestions before trusting them? Name a specific check, not "I'd be
> careful."

- AI Prompt: Review my Python health clinic supply tracker and identify
edge cases I may have overlooked. Ill paste my current code and output below. Focus on finding edge cases I didn't handle within my validate_line function. Provide example
inputs and expected outputs.

- Verification: I would manually calculate the expected stock count, run each
suggested transaction through my program, and compare the
actual results with my expected results. I would also check
that skipped transactions do not change the inventory.



## One real AI prompt, checked

> **Instructions (delete before your final push):** paste one prompt you
> actually used with an AI during this sprint, word for word, in the box
> below. Then fill in the four lines under it:
>
> - **Technique:** which technique(s) it uses (Task / Context / Evidence /
>   Output, one-shot, XML tags, plan mode, tests and edge cases), and
>   where each one shows up in the prompt.
> - **What came back:** the AI's answer, trimmed but not reworded.
> - **How I checked it:** one concrete check you ran yourself: a case you
>   worked by hand, a test you wrote, or re-running your code on your
>   data file.
> - **What the check showed:** was the answer right, partly right, or
>   wrong? What did you keep, change or throw out?
>
> Didn't use AI? Write the prompt you would have used, label it "not
> sent", and run the same check on your own code instead.

```text
> I want you to take a look at my code and revise this so that
> it is more legible and easy to read for anyone even a 11th grader. 
The file is a .md so i need you to make sure it is formatted correctly
```

- **Technique:** TCEO(Task, Context, Evidence, Output)
- **What came back:" A legible formatted reflections based solely on my input 
- **How I checked it:**Read through line by line to make sure it lines up with my findings and intended point.
- **What the check showed:** The check showed everything was correct and in working order, the text supported my actual thoughts and findings

## Above and Beyond ##
**PANDAS:
Pandas reported the total quantity added per category, this reflects the ADD transactions before any REMOVE commands were applied, so its totals were higher than my stock final stock counts. Pandas was able to produce these totals as well as a 5 number summary with just a few lines. Whereas I wrote dictionaries and loops myself to return the same information. When I totaled my own valid ADD lines for comparison, Equipment (862) and Medication (253) matched pandas exactly, but PPE differed by 5 (636 vs. 631) and Wound Care by 7 (819 vs. 826). The gaps appear to trace to two lines: a lowercase add command that my code corrected and counted, and a six-field ADD line that my code rejected but pandas seems to have counted. In other words, the two tools made different decisions about the same messy lines, and only my code told me about them. My script validated every line so that bad data could not crash it, produce untrustworthy numbers, or quietly change a count, and it reported 23 lines it could not use as written. Pandas gave no such report. It turned the bad quantities into empty values and carried on."
**DEBUG CHALLENGE**
## Above & Beyond: Debug Challenge

**Bug 1: line 17, in `Student.average`**
`return self.total / len(self.grades)` reads `self.total`, but `Student.__init__`
only stores `name` and `grades`, so no `total` attribute exists. Running the
script crashed with an `AttributeError`. I fixed it by computing the total
from the grades list: `return sum(self.grades) / len(self.grades)`.

**Bug 2: line 23, in `find_top_student`**
`for i in range(len(students) - 1):` stops one index early, so the last student
in the list is never compared. This is an off-by-one error, and it does not
crash. It silently returns a wrong answer: Priya (average about 94.7) is last in
the list, so she was skipped and Amina (86) was reported as the top student.
I fixed it with `range(len(students))`, and the output is now "Top student: Priya".

**Bug 3: line 35, in `get_passing_students`**
`passing = student` replaces the list with a single `Student` object on every
passing iteration, instead of adding to it. The function was supposed to return
a list but returned one student, and any earlier matches were overwritten and
lost. I fixed it with `passing.append(student)`, so the function now returns a
list with both Amina and Priya. Devon (average 69) is correctly left out.