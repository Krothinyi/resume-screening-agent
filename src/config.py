
import os
from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL", "llama-3.3-70b-versatile"
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL", "gemini-2.0-flash"
)

TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

CONFIDENCE_THRESHOLD_LOW = float(
    os.getenv("CONFIDENCE_THRESHOLD_LOW", "0.6")
)

AMBIGUOUS_LOW = float(os.getenv("AMBIGUOUS_LOW", "0.4"))
AMBIGUOUS_HIGH = float(os.getenv("AMBIGUOUS_HIGH", "0.7"))

# Final score weights
SKILL_WEIGHT = 0.65
EXPERIENCE_WEIGHT = 0.35

# Skill score weights
REQUIRED_SKILL_WEIGHT = 0.80
PREFERRED_SKILL_WEIGHT = 0.20

# Validate configuration
if abs(SKILL_WEIGHT + EXPERIENCE_WEIGHT - 1.0) > 1e-9:
    raise ValueError("Final scoring weights must sum to 1.")

if abs(REQUIRED_SKILL_WEIGHT + PREFERRED_SKILL_WEIGHT - 1.0) > 1e-9:
    raise ValueError("Skill scoring weights must sum to 1.")
