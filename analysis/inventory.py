import json
DATA = "/Users/Marcy_Student/Documents/Marcy/Python-Health-Clinic-Supply-Tracker-Project-/data/healthcare_transactions.txt"

LOW_STOCK_LIMITS = {"PPE":25,
"Wound Care":20, 
"Medication":20, 
"Equipment": 15}
DEFAULT_LIMIT = 15


class Healthcare_Supply:
    """
    One supply item in the clinic's inventory
    Tracks the item's name, category, and running quantity
    low_stock = when an items quantity dips to below the category's limit
    """
    
    def __init__(self, name, qty, cat):
        self.name = name
        self.qty = qty
        self.cat = cat


    def is_low_stock(self):
        """Returns True if an item is below its category's limit"""
        if self.qty < LOW_STOCK_LIMITS.get(self.cat, DEFAULT_LIMIT):
            return True
        else: 
            return False

    def add(self, amount):
        """increase a particular item's qty by amount given"""
        self.qty += amount


    def remove(self, amount):
        """Decrease an item's qty by amount given
        Returns(True, Removed) on a valid Remove
        if amount is more than in stock, qty will remain unchanged
        Returns False, Removed more than in stock"""
        if amount > self.qty:
            return False, "removed more than in stock"
        self.qty -= amount
        return True, "Removed"

def find_item(inventory, name):
    """ Returns the item object with this name. None if not found 
        Checks each category's dict, makes at most 1 lookup per category """
    for category in inventory.values():
        if name in category:
            return category[name]
    return None



def read_batch_file(filepath):
    """Reads the file at filepath and returns lines as a list of strings, unchanged"""
    with open(filepath) as f:
        return f.read().splitlines()


def validate_line(line):
    """Decides whether a line is a valid ADD, REMOVE, or SEARCH.
    Valid lines:
    - ADD: 4 fields (command, item, qty, category)
    - REMOVE: 3 fields (command, item, qty)
    - SEARCH: 2 fields (command, item)

    Returns (True, "Valid Input") for a valid line, or
    (False, reason) for invalid line
    """
    parts = line.split(",")
    if not line.strip():
        return False, "Blank Line"
    if parts[0] != parts[0].strip().upper(): # catches non-capitalized commands and commands with spaces around them
        print(f"  [FIXED] {line!r:<45} | command case fixed")
    
    command = parts[0].strip().upper() #  lowercase commands are capitalized
    #####ADD######
    if command == "ADD" and len(parts) == 4:
        try:
            quantity = int(parts[2])
        except ValueError:
            return False, "qty is not a number"
        if quantity < 0:
            return False, "qty is negative"
        if not parts[1].strip():
            return False, "item name is blank"
        if not parts[3].strip():
            return False, "category blank"
        if parts[3].strip() not in LOW_STOCK_LIMITS:
            return False, "Unknown Category"
    ######REMOVE#### 
    elif command == "REMOVE" and len(parts) == 3:
        if not parts[1].strip():
            return False, "item name is blank"
        try:
            quantity = int(parts[2])
        except ValueError:
            return False, "qty is not a number"
        if quantity < 0:
            return False, "qty is negative"
    #######SEARCH######
    elif command == "SEARCH" and len(parts) == 2:
        if not parts[1].strip():
            return False, "item name is blank"
    else:
        return False, "unknown command or wrong field count"
    return True, "Valid Input"




def process_transactions(lines, inventory):
    """Applies each valid ADD, REMOVE, and SEARCH line to inventory
        Skips invalid lines and counts total skipped lines
        Prints a reason for each skipped line
        Returns an updated inventory """
    print("\n=== PROCESSING LOG ===")
    skipped = 0
    for line in lines:
        is_valid, reason = validate_line(line)
        if not is_valid:
            skipped += 1
            print(f"  [SKIPPED]  {line!r:<45} | {reason}")
            continue

        parts = line.split(",")
        if parts[1] != parts[1].strip() or (len(parts) == 4 and parts[3] != parts[3].strip()):
            print(f"  [FIXED]  {line!r:<45} | whitespace removed") # catches lines with whitespace and fixes them as to not mess up counts quietly
        command = parts[0].strip().upper()
        name = parts[1].strip()
        ## every valid command has atleast a command and name split by ","###
        if command == "ADD":
            qty = int(parts[2])
            cat = parts[3].strip()
            if cat not in inventory: 
                skipped +=1 
                print(f" [SKIPPED] {line!r:<45} | UNKNOWN CATEGORY")
                continue
            if name in inventory[cat]:
                inventory[cat][name].add(qty)
            else:
                inventory[cat][name] = Healthcare_Supply(name, qty, cat)
        elif command == "REMOVE":
            qty = int(parts[2])
            item = find_item(inventory, name)
            if item is None:
                skipped += 1
                print(f"  [SKIPPED]: {line!r:<45} | ITEM NOT FOUND")
                continue
            ok, reason = item.remove(qty)
            if not ok:
                skipped += 1 
                print(f"  [SKIPPED]: {line!r:<45} | {reason}")
        elif command == "SEARCH":
            item = find_item(inventory, name)
            if item is None:
                print(f" [MISSING] : {name}")
            else: 
                print(f" [FOUND]  {item.name:<28} | {item.cat:<11} | QTY {item.qty}")
    print(f"\nProcessed {len(lines)} lines | skipped: {skipped}")
    return inventory


def print_summary(inventory):
    """Prints all items by category 
        Then a separate low_stock list, lowest first
        Returns Nothing """
    low_stock = []
    print("\n=== INVENTORY BY CATEGORY ===")
    for category, items in inventory.items():
        print(f"\n{category}")
        for item in items.values():
            print(f" {item.name:<28}: {item.qty:>5}")
            if item.is_low_stock():
                low_stock.append(item)

    low_stock.sort(key=lambda item: item.qty) # sorts low stock list so lowest stock items are first 
    print("\n=== LOW STOCK (lowest first) ===")
    if not low_stock:
        print(" NO ITEMS LOW STOCK")
    for item in low_stock:
        limit = LOW_STOCK_LIMITS.get(item.cat, DEFAULT_LIMIT)
        print(f"  {item.name:<28}{item.qty:>5}  (limit {limit}, {item.cat})")







def export_to_json(inventory, filepath="inventory.json"):
    """Writes every item in 'inventory' to a json file as a list of dicts"""
    data = []
    for items in inventory.values():
        for item in items.values():
            data.append({"name": item.name, "qty": item.qty, "category": item.cat})
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)



inventory = {"PPE":{}, "Wound Care":{}, "Medication": {}, "Equipment":{}}
lines = read_batch_file(DATA)
process_transactions(lines, inventory)
print_summary(inventory)
export_to_json(inventory)