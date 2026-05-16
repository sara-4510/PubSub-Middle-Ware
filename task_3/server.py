import socket
import threading
import sys

HOST = "0.0.0.0"

# topic → list of subscriber sockets
topics = {}                     # {"SPORTS" sock ...}
topic_lock = threading.Lock()   #  topics dic protect


def handle_client(client_socket, client_address, role, topic):
    ip, port = client_address
    print(f"[{role}] Connected → {ip}:{port} | Topic: {topic}")

    if role == "SUBSCRIBER":
        with topic_lock:
            if topic not in topics:
                topics[topic] = []
            topics[topic].append(client_socket)

    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                break

            message = data.decode('utf-8').rstrip('\r\n')

            print(f"[{role}] {ip}:{port} [{topic}] → {message}")

            if message.lower() == "terminate":
                print(f"[{role}] {ip}:{port} terminated session")
                break

            # Only publishers distribute messages
            if role == "PUBLISHER":
                with topic_lock:
                    if topic in topics:
                        disconnected = []
                        for sub in topics[topic]:
                            try:
                                sub.sendall((message + "\n").encode('utf-8'))
                            except:
                                disconnected.append(sub)

                        # Clean up broken connections
                        for dead in disconnected:
                            topics[topic].remove(dead)

                        # Optional: clean empty topic
                        if not topics[topic]:
                            del topics[topic]

    except ConnectionResetError:
        pass
    except Exception as e:
        print(f"[Error] Issue with {role} {ip}:{port}: {e}")
    finally:
        # Clean
        with topic_lock:
            if role == "SUBSCRIBER" and topic in topics and client_socket in topics[topic]:
                topics[topic].remove(client_socket)
                if not topics[topic]:
                    del topics[topic]

        client_socket.close()
        print(f"[{role}] Disconnected → {ip}:{port} | Topic: {topic}")


def start_server(port):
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

            # First receive role
            role_data = client_socket.recv(1024)
            if not role_data:
                client_socket.close()
                continue
            role = role_data.decode('utf-8').strip().upper()

            if role not in ["PUBLISHER", "SUBSCRIBER"]:
                print(f"[Server] Invalid role from {client_address}")
                client_socket.close()
                continue

            # Then receive topic
            topic_data = client_socket.recv(1024)
            if not topic_data:
                client_socket.close()
                continue
            topic = topic_data.decode('utf-8').strip().upper()

            if not topic:
                print(f"[Server] Empty topic from {client_address}")
                client_socket.close()
                continue

            # Start handler thread
            handler = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address, role, topic),
                daemon=True
            )
            handler.start()

        except Exception as e:
            print(f"[Server] Accept failed: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python server_task3.py <PORT>")
        sys.exit(1)

    try:
        port = int(sys.argv[1])
        start_server(port)
    except ValueError:
        print("Port must be a number")
        sys.exit(1)
