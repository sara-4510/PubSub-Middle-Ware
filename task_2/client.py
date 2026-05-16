import socket
import sys
import threading
import time


def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)

            # If no data returns, connection likely ended
            if not data:
                break

            message = data.decode("utf-8").rstrip()
            print(message)

        except Exception:
            # Usually means socket got closed, no need to spam errors
            break


def main():
    # Validate arguments (basic sanity)
    if len(sys.argv) != 4:
        print("Usage: python client.py <SERVER_IP> <PORT> <PUBLISHER|SUBSCRIBER>")
        sys.exit(1)

    server_ip = sys.argv[1]

    # Validate port argument
    try:
        server_port = int(sys.argv[2])
    except ValueError:
        print("Port must be an integer")
        sys.exit(1)

    # Validate role
    role_input = sys.argv[3].strip().upper()
    if role_input not in ("PUBLISHER", "SUBSCRIBER"):
        print("Role must be PUBLISHER or SUBSCRIBER")
        sys.exit(1)

    role = role_input

    # Create TCP socket (IPv4 + stream)
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Attempt to connect to server
        client_socket.connect((server_ip, server_port))
        print(f"Connected to server as {role}")

        # Send the role immediately to let server know who we are
        client_socket.sendall(role.encode("utf-8"))

        # Start background listener for any received messages
        listener = threading.Thread(
            target=receive_messages,
            args=(client_socket,),
            daemon=True
        )
        listener.start()

        print()
        print(f"{role} ready.")

        if role == "SUBSCRIBER":
            print("Waiting for messages from publishers...")
        else:
            print("Ready to publish messages.")

        print("Type 'terminate' to exit\n")

        # Main loop for sending messages
        while True:
            try:
                user_text = input("> ").rstrip()

                # Ignore empty lines
                if user_text == "":
                    continue

                # Send typed message to server
                client_socket.sendall((user_text + "\n").encode("utf-8"))

                # Graceful termination
                if user_text.lower() == "terminate":
                    print("Closing connection...")
                    time.sleep(0.3)  # small wait for cleaner server handling
                    break

            except KeyboardInterrupt:
                print("\nInterrupted by user.")
                break

            except BrokenPipeError:
                print("\nServer closed the connection.")
                break

    except ConnectionRefusedError:
        print(f"Cannot connect to {server_ip}:{server_port}. Is the server running?")
    except Exception as e:
        print(f"Unexpected error: {e}")

    finally:
        # best-effort socket close
        try:
            client_socket.close()
        except Exception:
            pass

        print(f"{role} closed")


if __name__ == "__main__":
    main()
