import pytest

from unittest.mock import MagicMock, patch

from ai_agent.services import (
    AgentError,
    _clean_json,
    _classify_error,
    _execute_tool,
    _validate_output,
    run_agent,
)


VALID_RESPONSE = {
    "message": "Please tell me more about your symptoms.",
    "status": "collecting_information",
    "language": "english",
    "validation": False,
    "assessment": {
        "symptoms": ["headache"],
        "severity": 5,
        "duration": "2 days",
        "location": "head",
    },
}


@pytest.fixture
def agent_input():
    return {
        "message": "I have a headache",
        "language": "english",
        "conversation": {},
        "assessment_data": {},
        "assenments_requered": [],
        "assenmenet_optional": [],
        "emergency_required": False,
        "validation": False,
    }


def test_clean_json():

    text = """
    {
        "message": "Hello",
        "status": "collecting_information",
        "language": "english",
        "validation": false,
        "assessment": {
            "symptoms": [],
            "severity": null,
            "duration": null,
            "location": null
        }
    }
    """

    result = _clean_json(text)

    assert isinstance(result, dict)
    assert result["message"] == "Hello"


def test_clean_json_with_markdown():

    text = """```json
{
    "message": "Hello",
    "status": "collecting_information",
    "language": "english",
    "validation": false,
    "assessment": {
        "symptoms": [],
        "severity": null,
        "duration": null,
        "location": null
    }
}
```"""

    result = _clean_json(text)

    assert result["message"] == "Hello"


def test_clean_json_invalid():

    with pytest.raises(Exception):
        _clean_json("this is not valid json")


def test_validate_output():

    result = _validate_output(VALID_RESPONSE)

    assert result == VALID_RESPONSE


def test_validate_output_rejects_non_dict():

    with pytest.raises(ValueError):
        _validate_output("invalid")


def test_validate_output_requires_message():

    data = VALID_RESPONSE.copy()
    data.pop("message")

    with pytest.raises(ValueError):
        _validate_output(data)


def test_validate_output_rejects_invalid_status():

    data = VALID_RESPONSE.copy()
    data["status"] = "invalid_status"

    with pytest.raises(ValueError):
        _validate_output(data)


def test_validate_output_rejects_invalid_language():

    data = VALID_RESPONSE.copy()
    data["language"] = "french"

    with pytest.raises(ValueError):
        _validate_output(data)


def test_validate_output_requires_assessment():

    data = VALID_RESPONSE.copy()
    data["assessment"] = None

    with pytest.raises(ValueError):
        _validate_output(data)


def test_validate_output_requires_symptoms_list():

    data = VALID_RESPONSE.copy()
    data["assessment"] = {
        "symptoms": "headache",
        "severity": 5,
        "duration": "2 days",
        "location": "head",
    }

    with pytest.raises(ValueError):
        _validate_output(data)


def test_execute_unknown_tool():

    result = _execute_tool(
        "unknown_tool",
        {},
    )

    assert result["success"] is False
    assert "Unknown tool" in result["error"]


@pytest.mark.django_db
def test_execute_tool_success():

    mock_search = MagicMock(
        return_value=[
            {
                "id": 1,
                "name": "Dr Test",
            }
        ]
    )

    with patch.dict(
        "ai_agent.services.TOOL_FUNCTIONS",
        {"search_doctors": mock_search},
    ):

        result = _execute_tool(
            "search_doctors",
            {
                "speciality": "General Medicine",
                "city": "Riyadh",
            },
        )

    assert result["success"] is True
    assert result["data"][0]["name"] == "Dr Test"

    mock_search.assert_called_once_with(
        speciality="General Medicine",
        city="Riyadh",
    )


@pytest.mark.django_db
def test_execute_tool_specialty_alias():

    mock_search = MagicMock(
        return_value=[]
    )

    with patch.dict(
        "ai_agent.services.TOOL_FUNCTIONS",
        {"search_doctors": mock_search},
    ):

        result = _execute_tool(
            "search_doctors",
            {
                "specialty": "General Medicine",
                "city": "Riyadh",
            },
        )

    mock_search.assert_called_once_with(
        speciality="General Medicine",
        city="Riyadh",
    )

    assert result["success"] is True
    assert result["data"] == []


@pytest.mark.django_db
def test_execute_tool_error():

    mock_search = MagicMock(
        side_effect=Exception("Database error")
    )

    with patch.dict(
        "ai_agent.services.TOOL_FUNCTIONS",
        {"search_doctors": mock_search},
    ):

        result = _execute_tool(
            "search_doctors",
            {
                "speciality": "General Medicine",
                "city": "Riyadh",
            },
        )

    assert result["success"] is False
    assert result["error"] == "Database error"


def test_classify_rate_limit_error():

    status_code, message = _classify_error(
        Exception("429 RESOURCE_EXHAUSTED")
    )

    assert status_code == 429
    assert message


def test_classify_timeout_error():

    status_code, message = _classify_error(
        Exception("request timed out")
    )

    assert status_code == 504
    assert message


def test_classify_empty_response_error():

    status_code, message = _classify_error(
        Exception("Empty response from Gemini")
    )

    assert status_code == 502
    assert message


def test_classify_invalid_response_error():

    status_code, message = _classify_error(
        Exception("Invalid response")
    )

    assert status_code == 502
    assert message


def test_classify_api_key_error():

    status_code, message = _classify_error(
        Exception("GEMINI_API_KEY is not configured")
    )

    assert status_code == 500
    assert message


def test_classify_unknown_error():

    status_code, message = _classify_error(
        Exception("Something unexpected happened")
    )

    assert status_code == 503
    assert message


@pytest.mark.django_db
def test_gemini_success(agent_input):

    with patch(
        "ai_agent.services._run_gemini",
        return_value=VALID_RESPONSE,
    ) as gemini_mock:

        result = run_agent(**agent_input)

    assert result == VALID_RESPONSE

    gemini_mock.assert_called_once()


@pytest.mark.django_db
def test_groq_fallback_when_gemini_fails(agent_input):

    with patch(
        "ai_agent.services._run_gemini",
        side_effect=Exception("Gemini quota exceeded"),
    ), patch(
        "ai_agent.services._run_groq",
        return_value=VALID_RESPONSE,
    ) as groq_mock:

        result = run_agent(**agent_input)

    assert result == VALID_RESPONSE

    groq_mock.assert_called_once()


@pytest.mark.django_db
def test_agent_raises_error_when_gemini_and_groq_fail(agent_input):

    with patch(
        "ai_agent.services._run_gemini",
        side_effect=Exception("Gemini unavailable"),
    ), patch(
        "ai_agent.services._run_groq",
        side_effect=Exception("Groq unavailable"),
    ):

        with pytest.raises(AgentError) as exc:

            run_agent(**agent_input)

    assert exc.value.code == 503


@pytest.mark.django_db
def test_agent_does_not_fallback_on_configuration_error(agent_input):

    with patch(
        "ai_agent.services._run_gemini",
        side_effect=Exception(
            "GEMINI_API_KEY is not configured"
        ),
    ), patch(
        "ai_agent.services._run_groq",
    ) as groq_mock:

        with pytest.raises(AgentError) as exc:

            run_agent(**agent_input)

    assert exc.value.code == 500

    groq_mock.assert_not_called()


@pytest.mark.django_db
def test_agent_preserves_emergency_state(agent_input):

    agent_input["emergency_required"] = True

    with patch(
        "ai_agent.services._run_gemini",
        return_value=VALID_RESPONSE,
    ) as gemini_mock:

        result = run_agent(**agent_input)

    assert result == VALID_RESPONSE

    gemini_mock.assert_called_once()


@pytest.mark.django_db
def test_agent_supports_arabic(agent_input):

    arabic_response = {
        **VALID_RESPONSE,
        "language": "arabic",
        "message": "يرجى إخباري بالمزيد عن الأعراض.",
    }

    agent_input["language"] = "arabic"

    with patch(
        "ai_agent.services._run_gemini",
        return_value=arabic_response,
    ):

        result = run_agent(**agent_input)

    assert result["language"] == "arabic"
    assert result["message"] == "يرجى إخباري بالمزيد عن الأعراض."


@pytest.mark.django_db
def test_agent_handles_validation(agent_input):

    agent_input["validation"] = True

    with patch(
        "ai_agent.services._run_gemini",
        return_value=VALID_RESPONSE,
    ):

        result = run_agent(**agent_input)

    assert result == VALID_RESPONSE

