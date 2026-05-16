import socket
import threading
import sys

HOST = "0.0.0.0"

# List to keep track of active subscriber sockets
subscribers = []

# To prevent race conditions when editing the subscriber list
subscriber_lock = threading.Lock()


def handle_client(client_socket, client_address, role):
    ip, port = client_address
    print(f"[{role}] Connected → {ip}:{port}")

    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                break  # client disconnected

            message = data.decode('utf-8').rstrip('\r\n')

            # Show message activity inside server console
            print(f"[{role}] {ip}:{port} said → {message}")

            # Only publishers are allowed to distribute messages
            if role == "PUBLISHER":

                # Termination command ends that publisher's session
                if message.lower() == "terminate":
                    print(f"[{role}] {ip}:{port} terminated session")
                    break

                # Send message to all subscribers
                with subscriber_lock:
                    disconnected = []
                    for sub in subscribers:
                        try:
                            sub.sendall((message + "\n").encode('utf-8'))
                        except:
                            disconnected.append(sub)

                    # Remove dead connections
                    for dead in disconnected:
                        subscribers.remove(dead)

    except ConnectionResetError:
        pass
    except Exception as e:
        print(f"[Error] Issue with {role} {ip}:{port}: {e}")
    finally:
        with subscriber_lock:
            if role == "SUBSCRIBER" and client_socket in subscribers:
                subscribers.remove(client_socket)

        client_socket.close()
        print(f"[{role}] Disconnected → {ip}:{port}")


def start_server(port):
    # Create TCP server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((HOST, port))
        server_socket.listen(10)
        print(f"[Server] Running on port {port}")
        print("[Server] Waiting for clients...\n")
    except OSError as e:
        print(f"[Server] Failed to start: {e}")
        sys.exit(1)

    while True:
        try:
            client_socket, client_address = server_socket.accept()

            # First message from client must be the role
            role_data = client_socket.recv(1024)
            if not role_data:
                client_socket.close()
                continue

            role = role_data.decode('utf-8').strip().upper()
            if role not in ["PUBLISHER", "SUBSCRIBER"]:
                print(f"[Server] Invalid role from {client_address}")
                client_socket.close()
                continue

            # Subscribers are stored for broadcast
            if role == "SUBSCRIBER":
                with subscriber_lock:
                    subscribers.append(client_socket)

            # Create worker for this client
            handler = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address, role),
                daemon=True
            )
            handler.start()

        except Exception as e:
            print(f"[Server] Accept failed: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python server.py <PORT>")
        sys.exit(1)

    try:
        port = int(sys.argv[1])
        start_server(port)
    except ValueError:
        print("Port must be a number")
        sys.exit(1)
