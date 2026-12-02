"""The three classification prompts used in the evaluation (manuscript Section 5.2)."""

CATEGORIES = ("Water", "Roads", "Healthcare", "Electricity", "Sanitation", "Other")

PROMPT_DIRECT = (
    "You are a rural governance complaint classification system for India. "
    "Classify the following complaint into exactly ONE of these six categories: "
    "Water, Roads, Healthcare, Electricity, Sanitation, Other. "
    "Reply with only the category word. Complaint: {complaint}"
)

PROMPT_FEWSHOT = (
    "Classify rural complaints into: Water, Roads, Healthcare, Electricity, "
    "Sanitation, Other. Examples: 'borewell not working' -> Water. "
    "'pothole near school' -> Roads. 'street light broken' -> Electricity. "
    "Now classify: {complaint}. Reply with one word."
)

PROMPT_DELIBERATION = (
    "You categorize Indian rural governance grievances. Consider the civic "
    "problem mentioned briefly, and then write only the category name from the "
    "following options: Water, Roads, Healthcare, Electricity, Sanitation, "
    "Other. Complaint: {complaint}. Category:"
)

PROMPTS = (PROMPT_DIRECT, PROMPT_FEWSHOT, PROMPT_DELIBERATION)

GENERATION_PARAMS = {"temperature": 0.0, "top_p": 1.0, "max_tokens": 20}
MAX_INPUT_CHARS = 1000
