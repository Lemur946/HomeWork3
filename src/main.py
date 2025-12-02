import http.server
import os
import socketserver

# Определяем порт, на котором будет работать сервер
PORT = 8000

# Создаем собственный обработчик запросов, наследуясь от SimpleHTTPRequestHandler
class MyHttpRequestHandler(http.server.SimpleHTTPRequestHandler):

    # Обрабатываем GET-запросы
    def do_GET(self):
        # Получаем путь, который запросил пользователь (например, "/", "/category.html")
        requested_path = self.path

        # Если запрошена главная страница, подменяем путь на catalog.html
        if requested_path == '/':
            file_to_open = 'catalog.html'
        else:
            # Убираем первый слэш, чтобы получить чистое имя файла
            file_to_open = requested_path.lstrip('/')

        try:
            # Конструируем полный путь к запрашиваемому файлу
            script_dir = os.path.dirname(os.path.abspath(__file__))
            base_path = os.path.join(script_dir, '..', 'templates')
            file_path = os.path.join(base_path, file_to_open)

            # Проверяем, существует ли файл, чтобы избежать проблем с безопасностью
            if not os.path.exists(file_path):
                raise FileNotFoundError

            # Открываем и отправляем файл
            with open(file_path, 'rb') as file:
                self.send_response(200)
                # Определяем тип контента для CSS, JS и т.д. (простой вариант)
                if file_path.endswith(".html"):
                    self.send_header("Content-type", "text/html; charset=utf-8")
                # Здесь можно добавить другие типы, например, .css, .js
                self.end_headers()
                self.wfile.write(file.read())

        except FileNotFoundError:
            # Если файл не найден, отправляем ошибку 404
            error_message = f"File Not Found: {file_to_open}".encode('utf-8')
            self.send_response(404)
            self.send_header("Content-type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(error_message)

    # Обрабатываем POST-запросы (Дополнительное задание)
    def do_POST(self):
        # Получаем длину тела запроса из заголовков
        content_length = int(self.headers['Content-Length'])
        # Читаем тело запроса
        post_data_bytes = self.rfile.read(content_length)
        # Декодируем байты в строку (предполагаем кодировку utf-8)
        post_data_str = post_data_bytes.decode('utf-8')

        # Печатаем полученные данные в консоль сервера
        print("\n----- Получены данные POST-запроса -----")
        print(post_data_str)
        print("----------------------------------------\n")

        # Отправляем простой ответ клиенту
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        response_message = "Спасибо! Ваши данные получены.".encode('utf-8')
        self.wfile.write(response_message)


# Создаем объект сервера, используя наш обработчик
Handler = MyHttpRequestHandler
with socketserver.TCPServer(("", PORT), Handler) as httpd:
    print(f"Сервер запущен на порту {PORT}")
    print(f"Перейдите по адресу: http://localhost:{PORT}")
    # Запускаем сервер
    httpd.serve_forever()
