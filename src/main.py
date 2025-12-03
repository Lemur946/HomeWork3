import http.server
import socketserver
import os
from typing import Type

# Determine the port on which the server will operate
PORT: int = 8000


class MyHttpRequestHandler(http.server.SimpleHTTPRequestHandler):
    """
    A custom HTTP request handler.
Responsible for returning HTML pages and processing POST requests from forms.
    """

    def do_GET(self) -> None:
        """Processes GET requests. Returns files from the templates folder."""

        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return

        # If the main page is requested, replace the path with catalog.html
        requested_path = self.path
        if requested_path == '/':
            file_to_open = 'catalog.html'
        else:
            file_to_open = requested_path.lstrip('/')

        try:
            # Construct the full path to the requested file
            script_dir = os.path.dirname(os.path.abspath(__file__))
            base_path = os.path.join(script_dir, '..', 'templates')
            file_path = os.path.join(base_path, file_to_open)

            # Check that the file exists
            if not os.path.exists(file_path):
                raise FileNotFoundError

            # Open and send the file
            with open(file_path, 'rb') as file:
                self.send_response(200)
                if file_path.endswith(".html"):
                    self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(file.read())

        except FileNotFoundError:
            # If the file is not found, we send a 404 error
            error_message = f"File Not Found: {file_to_open}".encode('utf-8')
            self.send_response(404)
            self.send_header("Content-type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(error_message)

    def do_POST(self) -> None:
        """Processes POST requests received from the contact form."""
        # Get the length of the request body
        content_length = int(self.headers['Content-Length'])
        # Read the request body
        post_data_bytes = self.rfile.read(content_length)
        post_data_str = post_data_bytes.decode('utf-8')

        print("\n----- Получены данные POST-запроса -----")
        print(post_data_str)
        print("----------------------------------------\n")

        # Sending a response to the client
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        response_message = "Спасибо! Ваши данные получены.".encode('utf-8')
        self.wfile.write(response_message)


def run_server(
        port: int = PORT,
        handler: Type[http.server.BaseHTTPRequestHandler] = MyHttpRequestHandler
) -> None:
    """
    Starts an HTTP server on the specified port with the specified handler.
    """
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"Сервер запущен на порту {port}")
        print(f"Перейдите по адресу: http://localhost:{port}")
        httpd.serve_forever()


if __name__ == '__main__':
    run_server()
