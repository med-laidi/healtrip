import json
import logging
import re

from django.conf import settings
from google import genai
from openai import OpenAI

from .prompts import SYSTEM_PROMPT
from .tools import (
    search_doctors,
    search_hospitals,
    get_doctor_details,
    get_hospital_details,
)

logger = logging.getLogger(__name__)

GEMINI_MODEL = "gemini-3.6-flash"
GROQ_MODEL = "openai/gpt-oss-20b"
MAX_TOOL_ROUNDS = 5
REQUEST_TIMEOUT = 30

_gemini_client = None
_groq_client = None


def get_gemini_client():
    global _gemini_client

    if _gemini_client is None:
        api_key = getattr(settings, "GEMINI_API_KEY", None)

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")

        _gemini_client = genai.Client(api_key=api_key)

    return _gemini_client


def get_groq_client():
    global _groq_client

    if _groq_client is None:
        api_key = getattr(settings, "GROQ_API_KEY", None)

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not configured.")

        _groq_client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=REQUEST_TIMEOUT,
        )

    return _groq_client


TOOLS = [
    genai.types.Tool(
        function_declarations=[
            genai.types.FunctionDeclaration(
                name="search_doctors",
                description="Search available doctors by speciality and city.",
                parameters=genai.types.Schema(
                    type="OBJECT",
                    properties={
                        "speciality": genai.types.Schema(
                            type="STRING",
                            description="Medical speciality.",
                        ),
                        "city": genai.types.Schema(
                            type="STRING",
                            description="City where the doctor should be located.",
                        ),
                    },
                ),
            ),
            genai.types.FunctionDeclaration(
                name="search_hospitals",
                description="Search available hospitals by speciality and city.",
                parameters=genai.types.Schema(
                    type="OBJECT",
                    properties={
                        "speciality": genai.types.Schema(
                            type="STRING",
                            description="Medical speciality.",
                        ),
                        "city": genai.types.Schema(
                            type="STRING",
                            description="City where the hospital should be located.",
                        ),
                    },
                ),
            ),
            genai.types.FunctionDeclaration(
                name="get_doctor_details",
                description="Get details about a specific doctor.",
                parameters=genai.types.Schema(
                    type="OBJECT",
                    properties={
                        "doctor_id": genai.types.Schema(
                            type="INTEGER",
                            description="The doctor's ID.",
                        ),
                    },
                    required=["doctor_id"],
                ),
            ),
            genai.types.FunctionDeclaration(
                name="get_hospital_details",
                description="Get details about a specific hospital.",
                parameters=genai.types.Schema(
                    type="OBJECT",
                    properties={
                        "hospital_id": genai.types.Schema(
                            type="INTEGER",
                            description="The hospital's ID.",
                        ),
                    },
                    required=["hospital_id"],
                ),
            ),
        ]
    )
]


GROQ_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_doctors",
            "description": "Search available doctors by speciality and city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "speciality": {
                        "type": "string",
                        "description": "Medical speciality.",
                    },
                    "city": {
                        "type": "string",
                        "description": "City where the doctor should be located.",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_hospitals",
            "description": "Search available hospitals by speciality and city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "speciality": {
                        "type": "string",
                        "description": "Medical speciality.",
                    },
                    "city": {
                        "type": "string",
                        "description": "City where the hospital should be located.",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_doctor_details",
            "description": "Get details about a specific doctor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {
                        "type": "integer",
                        "description": "The doctor's ID.",
                    },
                },
                "required": ["doctor_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_hospital_details",
            "description": "Get details about a specific hospital.",
            "parameters": {
                "type": "object",
                "properties": {
                    "hospital_id": {
                        "type": "integer",
                        "description": "The hospital's ID.",
                    },
                },
                "required": ["hospital_id"],
            },
        },
    },
]


TOOL_FUNCTIONS = {
    "search_doctors": search_doctors,
    "search_hospitals": search_hospitals,
    "get_doctor_details": get_doctor_details,
    "get_hospital_details": get_hospital_details,
}


RESPONSE_SCHEMA = genai.types.Schema(
    type="OBJECT",
    properties={
        "message": genai.types.Schema(type="STRING"),
        "status": genai.types.Schema(
            type="STRING",
            enum=[
                "collecting_information",
                "waiting_confirmation",
                "emergency",
                "recommendation",
            ],
        ),
        "language": genai.types.Schema(
            type="STRING",
            enum=["english", "arabic"],
        ),
        "validation": genai.types.Schema(type="BOOLEAN"),
        "assessment": genai.types.Schema(
            type="OBJECT",
            properties={
                "symptoms": genai.types.Schema(
                    type="ARRAY",
                    items=genai.types.Schema(type="STRING"),
                ),
                "severity": genai.types.Schema(
                    type="INTEGER",
                    nullable=True,
                ),
                "duration": genai.types.Schema(
                    type="STRING",
                    nullable=True,
                ),
                "location": genai.types.Schema(
                    type="STRING",
                    nullable=True,
                ),
            },
        ),
    },
    required=[
        "message",
        "status",
        "assessment",
        "language",
        "validation",
    ],
)


GROQ_JSON_INSTRUCTION = """
You MUST reply with ONLY a valid JSON object.
Do not use markdown.
Do not use code blocks.
Do not add text outside the JSON.

{
  "message": "string",
  "status": "collecting_information" | "waiting_confirmation" | "emergency" | "recommendation",
  "language": "english" | "arabic",
  "assessment": {
    "symptoms": ["string"],
    "severity": integer | null,
    "duration": "string" | null,
    "location": "string" | null
  },
  "validation": true
}
"""


VALID_STATUSES = {
    "collecting_information",
    "waiting_confirmation",
    "emergency",
    "recommendation",
}

VALID_LANGUAGES = {
    "english",
    "arabic",
}


def _execute_tool(name, args):
    logger.info("[TOOL] -> %s | args=%s", name, args)

    func = TOOL_FUNCTIONS.get(name)

    if func is None:
        return {
            "success": False,
            "error": f"Unknown tool: {name}",
        }

    try:
        args = args or {}

        if (
            name in {"search_doctors", "search_hospitals"}
            and "speciality" not in args
            and "specialty" in args
        ):
            args["speciality"] = args.pop("specialty")

        result = func(**args)

        logger.info("[TOOL] OK %s", name)

        return {
            "success": True,
            "data": result,
        }

    except Exception as e:
        logger.exception(
            "[TOOL] FAIL %s | args=%s",
            name,
            args,
        )

        return {
            "success": False,
            "error": str(e),
        }


def _clean_json(text):
    text = (text or "").strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"\s*```$",
        "",
        text,
        flags=re.IGNORECASE,
    )

    return json.loads(text)


def _validate_output(data):
    if not isinstance(data, dict):
        raise ValueError(
            f"Agent output is not a dict: {type(data)}"
        )

    if "message" not in data:
        raise ValueError("Agent output missing 'message'.")

    if not isinstance(data["message"], str):
        raise ValueError(
            "Agent output 'message' must be a string."
        )

    status = data.get("status")

    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {status}")

    language = data.get("language")

    if language not in VALID_LANGUAGES:
        raise ValueError(f"Invalid language: {language}")

    assessment = data.get("assessment")

    if not isinstance(assessment, dict):
        raise ValueError("Invalid assessment.")

    symptoms = assessment.get("symptoms", [])

    if not isinstance(symptoms, list):
        raise ValueError(
            "assessment.symptoms must be a list."
        )

    if "validation" not in data:
        data["validation"] = True

    if not isinstance(data["validation"], bool):
        raise ValueError(
            "validation must be a boolean."
        )

    return data


def _run_gemini(input_data):
    logger.info("[GEMINI] start")

    client = get_gemini_client()

    contents = [
        genai.types.Content(
            role="user",
            parts=[
                genai.types.Part(
                    text=json.dumps(
                        input_data,
                        default=str,
                        ensure_ascii=False,
                    )
                )
            ],
        )
    ]

    config = genai.types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=TOOLS,
        automatic_function_calling=(
            genai.types.AutomaticFunctionCallingConfig(
                disable=True
            )
        ),
    )

    for round_idx in range(MAX_TOOL_ROUNDS):
        logger.info(
            "[GEMINI] round %d/%d",
            round_idx + 1,
            MAX_TOOL_ROUNDS,
        )

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=config,
        )

        function_calls = response.function_calls

        if not function_calls:
            if not response.text:
                raise ValueError(
                    "Empty response from Gemini."
                )

            parsed = _clean_json(response.text)

            return _validate_output(parsed)

        contents.append(
            response.candidates[0].content
        )

        tool_responses = []

        for fc in function_calls:
            result = _execute_tool(
                fc.name,
                dict(fc.args or {}),
            )

            tool_responses.append(
                genai.types.Part.from_function_response(
                    name=fc.name,
                    response={
                        "result": result
                    },
                )
            )

        contents.append(
            genai.types.Content(
                role="user",
                parts=tool_responses,
            )
        )

    raise RuntimeError(
        "Gemini: too many tool rounds"
    )


def _run_groq(input_data):
    logger.info("[GROQ] start")

    client = get_groq_client()

    messages = [
        {
            "role": "system",
            "content": (
                SYSTEM_PROMPT
                + "\n\n"
                + GROQ_JSON_INSTRUCTION
            ),
        },
        {
            "role": "user",
            "content": json.dumps(
                input_data,
                default=str,
                ensure_ascii=False,
            ),
        },
    ]

    for round_idx in range(MAX_TOOL_ROUNDS):
        logger.info(
            "[GROQ] round %d/%d",
            round_idx + 1,
            MAX_TOOL_ROUNDS,
        )

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            tools=GROQ_TOOLS,
            tool_choice="auto",
            temperature=0.2,
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            if not msg.content:
                raise ValueError(
                    "Empty response from Groq."
                )

            parsed = _clean_json(msg.content)

            return _validate_output(parsed)

        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
        )

        for tc in msg.tool_calls:
            try:
                args = json.loads(
                    tc.function.arguments or "{}"
                )
            except json.JSONDecodeError:
                args = {}

            result = _execute_tool(
                tc.function.name,
                args,
            )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(
                        result,
                        default=str,
                        ensure_ascii=False,
                    ),
                }
            )

    raise RuntimeError(
        "Groq: too many tool rounds"
    )


class AgentError(Exception):
    def __init__(self, code, detail):
        self.code = code
        self.detail = detail
        super().__init__(detail)


def _classify_error(exc):
    msg = str(exc).lower()

    if (
        "429" in msg
        or "rate_limit" in msg
        or "rate limit" in msg
        or "resource_exhausted" in msg
        or "quota" in msg
    ):
        return (
            429,
            "The AI service rate limit has been reached.",
        )

    if (
        "timeout" in msg
        or "timed out" in msg
    ):
        return (
            504,
            "The AI service took too long to respond.",
        )

    if "empty response" in msg:
        return (
            502,
            "The AI agent returned an empty response.",
        )

    if "too many tool rounds" in msg:
        return (
            502,
            "The AI agent exceeded the maximum tool rounds.",
        )

    if (
        "invalid" in msg
        or "json" in msg
        or "validation" in msg
    ):
        return (
            502,
            "The AI agent returned an invalid response.",
        )

    if (
        "api_key" in msg
        or "api key" in msg
        or "authentication" in msg
    ):
        return (
            500,
            "Server AI configuration error.",
        )

    return (
        503,
        "The AI service is temporarily unavailable.",
    )


def run_agent(
    message,
    language,
    conversation,
    assessment_data,
    assenments_requered,
    assenmenet_optional,
    emergency_required,
    validation,
):
    input_data = {
        "message": message,
        "language": language,
        "conversation": conversation,
        "assessment_data": assessment_data,
        "required_fields": assenments_requered,
        "optional_fields": assenmenet_optional,
        "emergency_required": emergency_required,
        "validation": validation,
    }

    logger.info(
        "[AGENT] start | language=%s | emergency=%s",
        language,
        emergency_required,
    )

    try:
        result = _run_gemini(input_data)

        logger.info(
            "[AGENT] Gemini OK | status=%s",
            result.get("status"),
        )

        return result

    except Exception as e_gemini:
        code, detail = _classify_error(e_gemini)

        logger.warning(
            "[AGENT] Gemini FAILED | code=%s | error=%s",
            code,
            e_gemini,
        )

        if code == 500:
            raise AgentError(code, detail)

    try:
        result = _run_groq(input_data)

        logger.info(
            "[AGENT] Groq OK | status=%s",
            result.get("status"),
        )

        return result

    except Exception as e_groq:
        code, detail = _classify_error(e_groq)

        logger.exception(
            "[AGENT] Groq FAILED | code=%s",
            code,
        )

        raise AgentError(code, detail)