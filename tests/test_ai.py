import pytest
from unittest.mock import MagicMock, patch
from src.services.ai_service import generate_weekly_report, generate_gemini_response

# Mock the entire google.generativeai module
@patch('src.services.ai_service.genai')
def test_generate_weekly_report_success(mock_genai, sample_df):
    # Setup mock response
    mock_model = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "Executive Summary: Sales are great."
    mock_model.generate_content.return_value = mock_response
    mock_genai.GenerativeModel.return_value = mock_model
    
    api_key = "fake_key"
    report = generate_weekly_report(sample_df, api_key)
    
    # Verify it called the model
    mock_genai.configure.assert_called_with(api_key=api_key)
    assert "Executive Summary: Sales are great." in report

@patch('src.services.ai_service.genai')
def test_generate_gemini_response_failure(mock_genai):
    # Setup mock to raise exception
    mock_genai.GenerativeModel.side_effect = Exception("API Connection Failed")
    
    api_key = "fake_key"
    response = generate_gemini_response("Test prompt", api_key)
    
    # Verify it gracefully returns an error message, not crash
    assert "Error generation failed" in response
