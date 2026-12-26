from sarvam_managed_agents import SarvamManagedAgents
from ..config import VOCAB_AGENT_INSTRUCTIONS

sarvam = SarvamManagedAgents()  

vocab_agent = sarvam.agents.create(
    name="vocab-agent",
    instructions=VOCAB_AGENT_INSTRUCTIONS,
)

vocab_agent.versions.save(note="First version")
vocab_agent.deploy(version=1)

session = vocab_agent.sessions.create()

def build_vocab_input(
    word: str,
    passage: str | None = None
) -> str:
    try:
        input_str_list: list[str] = []
        cleaned_word: str = word.strip()

        if not cleaned_word:
            raise ValueError("word must be not-empty string")
        
        if cleaned_word:
            input_str_list.append(f"word: {cleaned_word}")

        if passage and passage.strip():
            input_str_list.append(f"passage: {passage}")

        input_str: str = "\n".join(input_str_list)

        return input_str
    except Exception as e:
        print("Error: ", e)
        return ""


def ask_vocab(question: str):
    with session.turns.stream(input=question) as stream:
        for event in stream:
            if event["type"] == "text-delta":
                print(event["delta"], end="", flush=True)