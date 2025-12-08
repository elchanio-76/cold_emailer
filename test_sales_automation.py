import pytest
import pandas as pd
from unittest.mock import Mock, patch, AsyncMock
from sales_automation import SalesAutomation

@pytest.fixture
def sales_automation():
    return SalesAutomation()

@pytest.fixture
def sample_contacts():
    return pd.DataFrame([
        {"Name": "John CEO", "Title": "Chief Executive Officer", "Email": "ceo@test.com"},
        {"Name": "Jane Dev", "Title": "Software Developer", "Email": "dev@test.com"}
    ])

@pytest.mark.asyncio
async def test_filter_customers_yes(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_result = Mock()
        mock_result.final_output = "YES"
        mock_run.return_value = mock_result
        
        contacts = pd.DataFrame([{"Name": "CEO", "Title": "Chief Executive Officer"}])
        result = await sales_automation.filter_customers(contacts)
        
        assert len(result) == 1
        assert result.iloc[0]["Name"] == "CEO"

@pytest.mark.asyncio
async def test_filter_customers_no(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_result = Mock()
        mock_result.final_output = "NO"
        mock_run.return_value = mock_result
        
        contacts = pd.DataFrame([{"Name": "Dev", "Title": "Developer"}])
        result = await sales_automation.filter_customers(contacts)
        
        assert len(result) == 0

@pytest.mark.asyncio
async def test_generate_emails(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_results = [Mock(final_output=f"Email {i}") for i in range(3)]
        mock_run.side_effect = mock_results
        
        contact = {"Name": "Test", "Title": "Manager"}
        emails = await sales_automation.generate_emails(contact)
        
        assert len(emails) == 3
        assert emails == ["Email 0", "Email 1", "Email 2"]

@pytest.mark.asyncio
async def test_select_best_email(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_result = Mock()
        mock_result.final_output = "2"
        mock_run.return_value = mock_result
        
        emails = ["Email 1", "Email 2", "Email 3"]
        best = await sales_automation.select_best_email(emails)
        
        assert best == "Email 2"

@pytest.mark.asyncio
async def test_select_best_email_invalid_choice(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_result = Mock()
        mock_result.final_output = "invalid"
        mock_run.return_value = mock_result
        
        emails = ["Email 1", "Email 2", "Email 3"]
        best = await sales_automation.select_best_email(emails)
        
        assert best == "Email 1"  # Should default to first

@pytest.mark.asyncio
async def test_format_and_send(sales_automation):
    with patch('sales_automation.Runner.run') as mock_run:
        mock_run.return_value = Mock()
        
        await sales_automation.format_and_send("Test email", "test@example.com")
        
        mock_run.assert_called_once()

def test_send_html_email_tool(sales_automation):
    with patch('sendgrid.SendGridAPIClient') as mock_sg:
        mock_client = Mock()
        mock_sg.return_value.client.mail.send.post.return_value = None
        
        result = sales_automation.send_html_email("test@example.com", "Subject", "<p>Body</p>")
        
        assert result == {"status": "success"}

@pytest.mark.asyncio
async def test_run_campaign(sales_automation, sample_contacts):
    with patch('pandas.read_csv', return_value=sample_contacts), \
         patch.object(sales_automation, 'filter_customers', return_value=sample_contacts.iloc[:1]), \
         patch.object(sales_automation, 'generate_emails', return_value=["Email 1", "Email 2", "Email 3"]), \
         patch.object(sales_automation, 'select_best_email', return_value="Best email"), \
         patch.object(sales_automation, 'format_and_send') as mock_send:
        
        await sales_automation.run_campaign('test.csv')
        
        mock_send.assert_called_once_with("Best email", "ceo@test.com")
