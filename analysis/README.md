

# Healthcare Supply Inventory Tracker

A Python-based inventory tracker built to help a community health
clinic monitor medical supplies, identify shortages, and maintain
accurate inventory records.

## Business Scenario

Priya, a supply coordinator at a community health clinic, needs
to know which medical supplies are running low across each category.

Running out of essential supplies during an appointment can disrupt
patient care. Inaccurate transactions can also affect inventory
counts, purchasing decisions, and supply availability.

The goal is to provide accurate, reliable, and readable inventory
reports while ensuring invalid transactions do not affect stock counts.

## What It Does

The program reads a healthcare transaction file and:

- Processes ADD, REMOVE, and SEARCH commands.
- Validates transactions before updating inventory.
- Fixes lowercase commands and unnecessary whitespace.
- Skips invalid transactions and reports why they were skipped.
- Prevents inventory from reaching negative quantities.
- Organizes supplies by category.
- Identifies low stock using category-specific limits.
- Exports inventory data to a JSON file for future use.

## Findings

### Transaction Summary

| Metric                 | Result |
|------------------------|--------|
| Total lines processed  | 430    |
| Lines not skipped      | 407    |
| Skipped transactions   | 23     |
| Corrected transactions | 2      |
| Unique supplies        | 26     |
| Supply categories      | 4      |
| Low stock items        | 4      |

Approximately 5.35% of all lines were skipped.

Reasons for skipped transactions included:

- Blank lines and missing fields
- Invalid quantities (ValueError)
- Unknown commands and incorrect field counts (Validation Error)
- Removing nonexistent items (Lookup Failure)
- Removing more than available stock (Business Logic Error)

### Low Stock Report

| Item                 | Category   | Qty | Limit | Shortfall |
|----------------------|------------|----:|------:|----------:|
| Blood Pressure Cuffs | Equipment  | 0   | 15    | 15        |
| Elastic Bandages     | Wound Care | 1   | 20    | 19        |
| Cotton Swabs         | Wound Care | 17  | 20    | 3         |
| Ibuprofen 200mg      | Medication | 29  | 30    | 1         |

Blood Pressure Cuffs and Elastic Bandages should be prioritized
for replenishment based on their current quantities.

## Key Decisions

### Class Design

The `Healthcare_Supply` class represents one item in inventory.

| Attribute | Purpose                              |
|-----------|--------------------------------------|
| `name`    | Identifies the supply                 |
| `qty`     | Tracks the item's current stock count |
| `cat`     | Identifies its supply category        |

These attributes allow me to identify items, maintain running
stock counts, and determine whether an item is low on stock.

### Low Stock Assumption

Not all supplies should have the same low stock limit.
I considered supply importance, availability, storage requirements,
and just-in-time (JIT) and just-in-case (JIC) inventory strategies.

| Category   | Low Stock Limit |
|------------|-----------------|
| PPE        | 25              |
| Wound Care | 20              |
| Medication | 30              |
| Equipment  | 15              |

An item is considered low stock when its quantity falls below
its category's limit.

These limits are assumptions that would need to be confirmed
with the stakeholder.

### Data Structure and Search Complexity

I used a nested dictionary to organize inventory by category
and item name.

- Outer dictionary key: Supply category
- Inner dictionary key: Item name
- Inner dictionary value: Healthcare_Supply object

The `find_item()` function checks each category dictionary
for a matching item name.

- Linear scan: O(n)
- Dictionary lookup: O(1) on average
- My implementation: O(c) on average, where c is the number
  of categories.

Because there are four fixed categories, my search is O(1)
on average relative to the number of inventory items.

If the inventory grows from 26 to 10,000 items, the function
still checks a maximum of four categories.

## How to Run

Requirements: Python 3

No external libraries are required.

From the project root directory:

```bash
python3 <script_path>
```

The program prints the processing log, inventory summary,
and low stock report to the terminal.

It also generates an `inventory.json` file.

## Reflection

- I learned that validating data before processing it is important
  for maintaining accurate inventory counts and preventing invalid
  transactions from affecting business decisions.

- I learned how using classes and nested dictionaries can help
  organize data and make searching more efficient.

- In the future, I would incorporate timestamps, consumption rates,
  and supplier lead times to establish more accurate low stock
  thresholds and identify which supplies run low most often.

See [Full Written Reflection](/Users/Marcy_Student/Documents/Marcy/Python-Health-Clinic-Supply-Tracker-Project-/analysis/REFLECTION.md) for more
information on my assumptions, edge cases, and technical decisions.
## How to Run

Requirements: Python 3. No external packages required.

From the repository’s root directory, run:
python3 analysis/inventory.pyThe program prints transaction errors, the inventory summary, and low-stock alerts. It also generates inventory.json with the final inventory data and priority information.