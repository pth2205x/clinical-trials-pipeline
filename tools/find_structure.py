"""
find_structure.py

Walks through a JSON file of API results and reports the structure:
every field ("path") it finds, marked as
    S = single value (one answer per record, e.g. a title or a date)
    L = list         (can hold several answers, e.g. conditions, sites)

Use it before flattening JSON into tables: every L is a candidate
for its own table.

How to run it (from the project's top folder):
    python tools/find_structure.py data/bronze/<run_folder>/page_001.json
"""

# --- 1. Imports -------------------------------------------------------------

import json  # reads JSON text and turns it into Python dicts and lists
import sys  # gives access to the words typed after the script name
from collections import defaultdict  # a dict that creates missing entries itself


# --- 2. A place to collect the results --------------------------------------

# 'shape' maps each path to the set of marks seen for it, for example:
#     "study.protocolSection.conditionsModule.conditions" -> {"L"}
#
# defaultdict(set) means: the first time we use a new path, an empty set
# is created for it automatically, so we never get a KeyError.
# A set keeps each mark only once, however many records we walk.
shape = defaultdict(set)


# --- 3. The walking function (the heart of the script) ----------------------

def walk(value, path):
    """Look at one piece of the JSON and record what kind of thing it is.

    value: the piece of data we are looking at right now
    path:  where we are in the tree, written like "study.protocolSection"

    The function calls itself for anything it finds inside a dict or a
    list. That is called recursion: like opening Russian dolls until
    there are no more dolls inside.
    """

    # Case A: a dictionary (curly braces { } in JSON) = a sub-folder.
    # It is not a list: it groups named fields together.
    # We open it and walk into each field, adding the field's name
    # to the path, e.g. "study" + ".protocolSection".
    if isinstance(value, dict):
        for key, child in value.items():
            walk(child, f"{path}.{key}")

    # Case B: a list (square brackets [ ] in JSON).
    # We mark this path as "L", then walk into every item in the list.
    # "[]" is added to the path to show "inside a list",
    # e.g. "...conditionsModule.conditions[]".
    elif isinstance(value, list):
        shape[path].add("L")
        for item in value:
            walk(item, f"{path}[]")

    # Case C: anything else (text, number, true/false, null)
    # is a single value. There is nothing inside to open, so we
    # mark it "S" and the function stops going deeper here.
    else:
        shape[path].add("S")


# --- 4. Load the file and walk every record ---------------------------------

# sys.argv is the list of words on the command line:
#     sys.argv[0] = "tools/find_structure.py"   (the script itself)
#     sys.argv[1] = the JSON file you passed in
#
# 'with open(...)' opens the file and closes it again automatically
# when the indented block ends. encoding="utf-8" keeps characters
# like ø, é and ñ intact.
with open(sys.argv[1], encoding="utf-8") as f:
    data = json.load(f)  # json.load reads straight from the open file

# The API puts the records in a list called "studies".
# We walk ALL of them, not just the first: a field missing in one
# record may appear in another, and we want the full map.
for record in data["studies"]:
    walk(record, "study")


# --- 5. Print the map --------------------------------------------------------

# sorted(shape) puts the paths in alphabetical order, so fields that
# belong together (same module) appear next to each other.
# sorted(shape[path]) turns the set of marks into a tidy list, e.g. ['L'].
for path in sorted(shape):
    print(path, sorted(shape[path]))