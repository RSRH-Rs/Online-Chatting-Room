import socket
import threading
from datetime import datetime

ip_port = ("127.0.0.1", 3090)


class ChatServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(
            socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
        )
        self.clients = {}  # {socket: username}
        self.lock = threading.Lock()

    def start(self):
        """启动服务器"""
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            print(f"[服务器启动] 监听地址: {self.host}:{self.port}")
            print("等待客户端连接...")

            while True:
                client_socket, client_address = self.server_socket.accept()
                print(f"[新连接] {client_address}")
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address),
                )
                client_thread.daemon = True
                client_thread.start()

        except Exception as e:
            print(f"[错误] 服务器异常: {e}")
        finally:
            self.server_socket.close()

    def handle_client(self, client_socket, client_address):
        """处理单个客户端的连接"""
        username = None

        try:
            username = client_socket.recv(1024).decode("utf-8")

            with self.lock:
                self.clients[client_socket] = username

            join_message = f"[系统] {username} 加入了聊天室"
            print(join_message)
            self.broadcast(join_message, client_socket)

            welcome_msg = (
                f"[系统] 欢迎 {username}! 当前在线人数: {len(self.clients)}"
            )
            client_socket.send(welcome_msg.encode("utf-8"))

            while True:
                message = client_socket.recv(1024).decode("utf-8")

                if not message:
                    break

                timestamp = datetime.now().strftime("%H:%M:%S")
                formatted_message = f"{timestamp} - {username}\n>>>{message}"

                print(f"[消息] {username}: {message}")

                self.broadcast(formatted_message, exclude_socket=None)

        except Exception as e:
            print(f"[错误] 处理客户端 {client_address} 时出错: {e}")

        finally:
            if username:
                with self.lock:
                    if client_socket in self.clients:
                        del self.clients[client_socket]

                leave_message = f"[系统] {username} 离开了聊天室"
                print(leave_message)
                self.broadcast(leave_message, client_socket)

            client_socket.close()

    def broadcast(self, message, exclude_socket=None):
        """向所有客户端广播消息"""
        with self.lock:
            disconnected_clients = []

            for client_socket in self.clients.keys():
                if client_socket == exclude_socket:
                    continue

                try:
                    client_socket.send(message.encode("utf-8"))
                except:
                    disconnected_clients.append(client_socket)

            for client_socket in disconnected_clients:
                if client_socket in self.clients:
                    del self.clients[client_socket]


if __name__ == "__main__":
    server = ChatServer(ip_port[0], ip_port[1])
    server.start()
