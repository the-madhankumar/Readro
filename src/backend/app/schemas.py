VOCAB_AGENT_OUTPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "status",
        "route_to",
        "word",
        "meaning_in_context",
        "context_confirmed",
        "simple_explanation",
        "indian_language_meanings",
        "example",
        "synonyms",
        "antonyms",
        "confused_words",
        "grammar_and_pronunciation",
    ],
    "properties": {
        "status": {"type": "string", "enum": ["ok", "routed"]},
        "route_to": {"type": ["string", "null"]},
        "word": {"type": ["string", "null"]},
        "meaning_in_context": {"type": ["string", "null"]},
        "context_confirmed": {"type": "boolean"},
        "simple_explanation": {"type": ["string", "null"]},
        "indian_language_meanings": {
            "type": ["object", "null"],
            "additionalProperties": False,
            "required": ["hi", "ta", "te", "kn", "ml", "bn", "mr", "gu"],
            "properties": {
                "hi": {"type": "string"},
                "ta": {"type": "string"},
                "te": {"type": "string"},
                "kn": {"type": "string"},
                "ml": {"type": "string"},
                "bn": {"type": "string"},
                "mr": {"type": "string"},
                "gu": {"type": "string"},
            },
        },
        "example": {"type": ["string", "null"]},
        "synonyms": {"type": "array", "maxItems": 3, "items": {"type": "string"}},
        "antonyms": {"type": "array", "maxItems": 2, "items": {"type": "string"}},
        "confused_words": {"type": "array", "maxItems": 3, "items": {"type": "string"}},
        "grammar_and_pronunciation": {
            "type": ["object", "null"],
            "additionalProperties": False,
            "required": ["part_of_speech", "base_form", "pronunciation"],
            "properties": {
                "part_of_speech": {"type": ["string", "null"]},
                "base_form": {"type": ["string", "null"]},
                "pronunciation": {"type": ["string", "null"]},
            },
        },
    },
}

SUMMARY_AGENT_OUTPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "summary",
        "key_concepts",
        "entities",
    ],
    "properties": {
        "summary": {"type": "string"},
        "key_concepts": {
            "type": "array",
            "maxItems": 6,
            "items": {"type": "string"},
        },
        "entities": {
            "type": "array",
            "maxItems": 8,
            "items": {"type": "string"},
        },
    },
}


WORD_GRAB_OUTPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "page_number",
        "words",
    ],
    "properties": {
        "page_number": {
            "type": ["integer", "null"],
        },
        "words": {
            "type": "array",
            "minItems": 1,
            "maxItems": 10,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": [
                    "word",
                    "context",
                    "rank",
                ],
                "properties": {
                    "word": {"type": "string"},
                    "context": {"type": "string"},
                    "rank": {"type": "integer"},
                },
            },
        },
    },
}

CONCEPT_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "concept": {
            "type": "string",
            "description": "The main concept identified from the passage."
        },
        "definition": {
            "type": "string",
            "description": "A simple and accurate definition of the concept."
        },
        "explanation": {
            "type": "string",
            "description": "A beginner-friendly explanation of how the concept works."
        },
        "key_points": {
            "type": "array",
            "items": {
                "type": "string"
            },
            "description": "Important points the reader should remember."
        },
        "examples": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string"
                    },
                    "description": {
                        "type": "string"
                    }
                },
                "required": [
                    "title",
                    "description"
                ],
                "additionalProperties": False
            }
        },
        "related_terms": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "term": {
                        "type": "string"
                    },
                    "meaning": {
                        "type": "string"
                    }
                },
                "required": [
                    "term",
                    "meaning"
                ],
                "additionalProperties": False
            }
        },
        "prerequisites": {
            "type": "array",
            "items": {
                "type": "string"
            },
            "description": "Concepts the reader should understand beforehand."
        },
        "takeaway": {
            "type": "string",
            "description": "A short summary of the most important learning."
        }
    },
    "required": [
        "concept",
        "definition",
        "explanation",
        "key_points",
        "examples",
        "related_terms",
        "prerequisites",
        "takeaway"
    ],
    "additionalProperties": False
}