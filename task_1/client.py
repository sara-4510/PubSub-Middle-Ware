import socket
import sys

if len(sys.argv) != 3:
    print("Usage: python client.py <SERVER_IP> <PORT>")
    sys.exit(1)

SERVER_IP = sys.argv[1]
PORT = int(sys.argv[2])

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((SERVER_IP, PORT))

print(f"Connected to server at {SERVER_IP}:{PORT}")
print("Type your messages below. Type 'terminate' to exit.")
print("---------------------------------------------------")

while True:
    message = input("> ").strip()   # prompt only, not sent

    client_socket.send(message.encode())

    if message.lower() == "terminate":
        break

client_socket.close()
print("Client closed.")
