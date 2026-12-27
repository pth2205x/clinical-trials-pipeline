"""
silver_trials.py

Reads every bronze page file from one run and builds two flat tables:

    trials            one row per trial, 10 columns
    trial_conditions  one row per trial per condition, linked by nct_id

How to run it (from the project's top folder):
    python transform/silver_trials.py
"""

# --- 1. Imports (all at the top, PEP 8) -------------------------------------

import json  # reads the JSON files
from pathlib import Path  # builds file paths that work on any system

import polars as pl  # turns a list of rows into a table


# --- 2. Settings ------------------------------------------------------------

# Which bronze run to read. Change this to the folder of the run you want.
RUN_FOLDER = Path("data/bronze/2026-12-20_1351")


# --- 3. Functions (the tools) -----------------------------------------------

def dig(record, *keys):
    """Walk down a nested record one key at a time.

    Returns the value at the end of the path, or None as soon as
    a step is missing, instead of crashing with a KeyError.

    Example: dig(study, "statusModule", "overallStatus")
    """
    for key in keys:
        # If we've hit something that is not a sub-folder (for example
        # None, because the previous step was missing), stop here.
        if not isinstance(record, dict):
            return None
        # .get() returns None if the key doesn't exist.
        record = record.get(key)
    return record


def trial_row(study):
    """Turn one nested trial record into one flat row (a dictionary).

    Each line below is one column: column name -> where to find it.
    All paths start inside protocolSection.
    """
    # Take the protocolSection once, so the lines below stay short.
    # The {} default means: if it's missing, use an empty sub-folder,
    # so dig() still works and simply returns None.
    p = study.get("protocolSection", {})

    return {
        "nct_id": dig(p, "identificationModule", "nctId"),
        "brief_title": dig(p, "identificationModule", "briefTitle"),
        "overall_status": dig(p, "statusModule", "overallStatus"),
        "start_date": dig(p, "statusModule", "startDateStruct", "date"),
        "completion_date": dig(p, "statusModule", "completionDateStruct", "date"),
        "last_update_date": dig(p, "statusModule", "lastUpdatePostDateStruct", "date"),
        "lead_sponsor_name": dig(p, "sponsorCollaboratorsModule", "leadSponsor", "name"),
        "lead_sponsor_class": dig(p, "sponsorCollaboratorsModule", "leadSponsor", "class"),
        "study_type": dig(p, "designModule", "studyType"),
        "enrollment_count": dig(p, "designModule", "enrollmentInfo", "count"),
    }


def condition_rows(study):
    """Turn one trial into one row per condition (a list of rows).

    A trial can list several conditions, so this returns a list,
    not a single row. Each row carries the nct_id so it can be
    joined back to the trials table.
    """
    p = study.get("protocolSection", {})
    nct_id = dig(p, "identificationModule", "nctId")

    # "or []" turns a missing list into an empty one, so a trial
    # with no conditions adds no rows instead of crashing.
    conditions = dig(p, "conditionsModule", "conditions") or []

    # A compact loop: one small dictionary per condition.
    return [{"nct_id": nct_id, "condition": c} for c in conditions]


# --- 4. The work (uses the tools) -------------------------------------------

# Empty lists that will collect the rows. They must be created BEFORE
# the loop: creating them after would throw away everything collected.
trial_list = []
condition_list = []

# Loop 1: every page file in the run folder, in order (page_001, page_002...).
# glob("page_*.json") finds every file whose name matches; * means "anything".
for page_file in sorted(RUN_FOLDER.glob("page_*.json")):
    with open(page_file, encoding="utf-8") as f:
        data = json.load(f)

    # Loop 2: every trial on that page (indented INSIDE loop 1).
    for study in data["studies"]:
        # append adds ONE row (trial_row returns one dictionary).
        trial_list.append(trial_row(study))
        # extend adds EVERY row from a list (condition_rows returns a list).
        condition_list.extend(condition_rows(study))

# Turn each list of dictionaries into a table:
# each dictionary becomes a row, each key becomes a column.
trials = pl.DataFrame(trial_list)
conditions = pl.DataFrame(condition_list)

# .shape = (number of rows, number of columns)
print("trials:", trials.shape)
print("conditions:", conditions.shape)

# A quick look at the first rows, to check the values look right.
print(trials.select(["nct_id", "overall_status", "start_date", "last_update_date"]).head())
print(conditions.head(10))