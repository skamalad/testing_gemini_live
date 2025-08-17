"""
Name correction utilities for booking management.

This module contains functions for handling various types of name corrections
including spelling corrections, name swaps, gender corrections, maiden name
changes, and title removals.
"""

import random


def get_name_correction(correction_type, fn, ln):
    """Mock name correction API that returns randomized correction results."""
    # possible statuses and processing methods
    statuses = ["completed", "pending_verification", "requires_manual_review"]
    processing_methods = ["automatic", "semi_automatic", "manual"]

    # Generate random data based on the names to ensure consistency for the same names
    # adding ascii values together
    seed = sum(ord(c) for c in str(correction_type + fn + ln))
    random.seed(seed)

    status = random.choice(statuses)
    processing_method = random.choice(processing_methods)

    # Generate dates and processing details for july
    request_date = "2025-05-" + str(random.randint(1, 24)).zfill(2)

    processed_date = None
    estimated_completion = None
    pnr_id = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=6))

    # Process names based on correction type
    corrected_fn = fn
    corrected_ln = ln
    correction_details = ""

    if correction_type == "NAME_CORRECTION":
        # Simulate spelling corrections
        if random.choice([True, False]):
            corrected_fn = fn.replace('ph', 'f').replace('ie', 'y')
        correction_details = f"Spelling corrections applied to {fn}"

    elif correction_type == "NAME_SWAP":
        corrected_fn = ln
        corrected_ln = fn
        correction_details = f"Names swapped: {fn} {ln} -> {corrected_fn} {corrected_ln}"

    elif correction_type == "GENDER_SWAP":
        # Mock gender correction
        gender_corrections = {"john": "jane", "robert": "roberta", "michael": "michelle"}
        if fn.lower() in gender_corrections:
            corrected_fn = gender_corrections[fn.lower()].title()
        correction_details = f"Gender correction applied to {fn}"

    elif correction_type == "MAIDEN_NAME_CHANGE":
        # Mock maiden name change
        common_married_names = ["Smith", "Johnson", "Williams", "Brown", "Davis"]
        corrected_ln = random.choice(common_married_names)
        correction_details = f"Maiden name changed from {ln} to {corrected_ln}"

    elif correction_type == "REMOVE_TITLE":
        # Remove common titles
        titles = ["Mr.", "Mrs.", "Ms.", "Dr.", "Prof."]
        for title in titles:
            if fn.startswith(title):
                corrected_fn = fn.replace(title, "").strip()
                correction_details = f"Removed title '{title}' from {fn}"
                break
        else:
            correction_details = "No title found to remove"

    # Set dates based on status
    if status == "completed":
        processed_date = "2025-05-" + str(random.randint(1, 24)).zfill(2)
    elif status == "pending_verification":
        estimated_completion = "2024-07-" + str(random.randint(25, 31)).zfill(2)
    elif status == "requires_manual_review":
        estimated_completion = "2025-06-" + str(random.randint(1, 7)).zfill(2)

    # Reset random seed to ensure other functions aren't affected
    random.seed()

    result = {
        "pnr_id": pnr_id,
        "correction_type": correction_type,
        "status": status,
        "request_date": request_date,
        "processing_method": processing_method,
        "original_name": {
            "first_name": fn,
            "last_name": ln
        },
        "corrected_name": {
            "first_name": corrected_fn,
            "last_name": corrected_ln
        },
        "correction_details": correction_details,
        "estimated_completion": estimated_completion
    }

    if processed_date:
        result["processed_date"] = processed_date

    if status == "pending_verification":
        result["verification_required"] = True
        result["verification_method"] = random.choice(["email", "phone", "document"])

    print(f"Name correction for PNR {pnr_id}: {status}")

    return result


def NameCorrectionAgent(correction_type: str, fn: str, ln: str):
    """This NameCorrectionAgent will take care of name corrections as well as name change also for given bookingID/PNR.

    This agent handles various types of name corrections including spelling corrections,
    name swaps, gender corrections, maiden name changes, and title removals.

    Args:
        correction_type: Type of name correction required. Must be one of:
            "NAME_CORRECTION", "NAME_SWAP", "GENDER_SWAP", "MAIDEN_NAME_CHANGE", "REMOVE_TITLE"
        fn: First Name of the passenger
        ln: Last Name of the passenger

    Returns:
        Dictionary containing name correction results and processing details
    """
    return get_name_correction(correction_type, fn, ln)


# Optional: Add additional utility functions here
def validate_correction_type(correction_type: str) -> bool:
    """Validate if the correction type is supported."""
    valid_types = [
        "NAME_CORRECTION",
        "NAME_SWAP",
        "GENDER_SWAP",
        "MAIDEN_NAME_CHANGE",
        "REMOVE_TITLE"
    ]
    return correction_type in valid_types


def get_supported_correction_types() -> list:
    """Get list of all supported correction types."""
    return [
        "NAME_CORRECTION",
        "NAME_SWAP",
        "GENDER_SWAP",
        "MAIDEN_NAME_CHANGE",
        "REMOVE_TITLE"
    ]