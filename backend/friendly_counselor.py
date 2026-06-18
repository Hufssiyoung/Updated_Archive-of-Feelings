import os
import yaml

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

PROMPT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts/friendly_counselor.yaml")


def _build_chain():
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        prompt_config = yaml.safe_load(f)

    example_prompt = ChatPromptTemplate.from_messages([
        ("human", prompt_config["human_template"]),
        ("ai", "{answer}"),
    ])

    few_shot_prompt = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=prompt_config["few_shot_examples"],
    )

    final_prompt = ChatPromptTemplate.from_messages([
        ("system", prompt_config["system_prompt"]),
        few_shot_prompt,
        ("human", prompt_config["human_template"]),
    ])

    api_key = os.getenv("OPENAI_API_KEY")
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7, openai_api_key=api_key)
    return final_prompt | llm | StrOutputParser()


async def stream_generation(context: dict):
    """트리거 미발동 케이스: 친근한 상담사 공감 메시지 스트리밍 제너레이터.

    context: analyze_trigger()가 triggered=False로 반환한 context dict
             필드: key_context (str), recent_diaries (str)
    """
    chain = _build_chain()
    async for chunk in chain.astream(context):
        yield chunk
