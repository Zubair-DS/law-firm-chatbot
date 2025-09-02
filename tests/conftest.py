"""
Pytest configuration and fixtures.
"""

import asyncio
import os
from typing import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.main import app


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def client() -> TestClient:
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for the FastAPI app."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def mock_env_vars():
    """Mock environment variables for testing."""
    env_vars = {
        "AZURE_STORAGE_ACCOUNT_NAME": "teststorage",
        "AZURE_STORAGE_ACCOUNT_KEY": "testkey",
        "AZURE_BLOB_CONTAINER_NAME": "testcontainer",
        "AZURE_OPENAI_ENDPOINT": "https://test.openai.azure.com/",
        "AZURE_OPENAI_API_KEY": "testkey",
        "AZURE_SEARCH_ENDPOINT": "https://test.search.windows.net",
        "AZURE_SEARCH_ADMIN_KEY": "testkey",
        "API_KEY": "testapi",
        "SECRET_KEY": "testsecret",
        "ENVIRONMENT": "testing",
    }
    
    # Set environment variables
    for key, value in env_vars.items():
        os.environ[key] = value
    
    yield env_vars
    
    # Clean up
    for key in env_vars:
        os.environ.pop(key, None)


@pytest.fixture
def sample_pdf_content():
    """Sample PDF content for testing."""
    # This would be actual PDF bytes in a real test
    return b"%PDF-1.4 sample content"


@pytest.fixture
def sample_docx_content():
    """Sample DOCX content for testing."""
    # This would be actual DOCX bytes in a real test
    return b"PK sample docx content"


@pytest.fixture
def sample_text():
    """Sample text for testing."""
    return """
    This is a sample legal document for testing purposes.
    
    Article 1: Terms and Conditions
    The party of the first part agrees to the following terms and conditions
    as outlined in this agreement.
    
    Article 2: Obligations
    Each party shall fulfill their obligations as described herein.
    
    Article 3: Termination
    This agreement may be terminated under the following circumstances.
    """
