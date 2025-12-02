import pytest
import requests
import threading
import time
from src.main import MyHttpRequestHandler, PORT
import socketserver

# Local server URL
BASE_URL = f"http://localhost:{PORT}"


@pytest.fixture(scope="session")
def test_server():
    """Fixture for starting and stopping the server in the background thread."""
    # Create and configure the server
    handler = MyHttpRequestHandler
    httpd = socketserver.TCPServer(("", PORT), handler)

    # We run the server in a separate thread so as not to block tests
    server_thread = threading.Thread(target=httpd.serve_forever)
    server_thread.daemon = True  # Allows the main thread to terminate even if this thread is still running
    server_thread.start()

    time.sleep(1)  # Give the server some time to start

    # `yield` passes control to the tests. After they run, the code below will be executed.
    yield BASE_URL

    # After all tests are completed, stop the server
    httpd.shutdown()
    httpd.server_close()
    server_thread.join()
    print("\nСервер остановлен")


def test_get_root_page(test_server):
    """Test: We check that the main page (/) returns code 200 and contains the title 'Catalog'."""
    url = test_server
    response = requests.get(url)
    assert response.status_code == 200
    assert "Каталог" in response.text


def test_get_contacts_page(test_server):
    """Test: We check that the page /contacts.html returns the code 200."""
    url = f"{test_server}/contacts.html"
    response = requests.get(url)
    assert response.status_code == 200
    assert "Свяжитесь с нами" in response.text


def test_post_to_form(test_server):
    """Test: We check sending data via a POST request to a non-existent /submit."""
    url = f"{test_server}/submit"
    payload = {
        'user_name': 'Test User',
        'user_email': 'test@example.com',
        'user_message': 'Hello from pytest!'
    }
    response = requests.post(url, data=payload)
    assert response.status_code == 200
    assert "Спасибо! Ваши данные получены." in response.text


def test_404_not_found(test_server):
    """Test: We check that a request to a non-existent page returns a 404 error."""
    url = f"{test_server}/non_existent_page.html"
    response = requests.get(url)
    assert response.status_code == 404