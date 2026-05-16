import socket
import sys

if len(sys.argv) != 2:
    print("Usage: python server.py <PORT>")
    sys.exit(1)

PORT = int(sys.argv[1])

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(("", PORT))
server_socket.listen(1)

print(f"Server is running and listening on port {PORT}")
print("Waiting for client to connect...")

client_socket, client_address = server_socket.accept()
print(f"Client connected from {client_address}")

while True:
    message = client_socket.recv(1024).decode()

    if not message:
        break

    print("Client:", message)

    if message.lower() == "terminate":
        print("Client requested termination.")
        break

client_socket.close()
server_socket.close()
print("Server closed.")
