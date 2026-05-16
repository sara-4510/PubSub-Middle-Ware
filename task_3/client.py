import socket
import sys
import threading
import time


def receive_messages(sock):
    """Background thread to receive messages from server"""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                break
            message = data.decode('utf-8').rstrip()
            print(message)
        except Exception:
            break


def main():
    # Check if correct number of arguments provided
    if len(sys.argv) != 5:
        print("Usage: python client_task3.py <SERVER_IP> <PORT> <PUBLISHER|SUBSCRIBER> <TOPIC>")
        sys.exit(1)

    server_ip = sys.argv[1]

    # Validate port number
    try:
        server_port = int(sys.argv[2])
    except ValueError:
        print("Port must be an integer")
        sys.exit(1)

    # Validate role
    role_input = sys.argv[3].strip().upper()
    if role_input not in ('PUBLISHER', 'SUBSCRIBER'):
        print("Role must be PUBLISHER or SUBSCRIBER")
        sys.exit(1)
    role = role_input

    # Validate topic
    topic = sys.argv[4].strip().upper()
    if not topic:
        print("Topic cannot be empty")
        sys.exit(1)

    # Create client socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Connect to server
        client_socket.connect((server_ip, server_port))
        print(f"Connected to server as {role} on topic '{topic}'")

        # Send role first
        client_socket.sendall(role.encode('utf-8'))
        
        # Then send topic
        client_socket.sendall(topic.encode('utf-8'))

        # Start background listener
        listener = threading.Thread(
            target=receive_messages,
            args=(client_socket,),
            daemon=True
        )
        listener.start()

        print()
        print(f"{role} ready on topic: {topic}")
        
        if role == "SUBSCRIBER":
            print("Waiting for messages...")
        else:
            print("Ready to publish messages.")
            
        print("Type 'terminate' to exit\n")

        # Main message loop
        while True:
            try:
                user_text = input("> ").rstrip()
                
                if user_text == "":
                    continue

                client_socket.sendall((user_text + '\n').encode('utf-8'))

                if user_text.lower() == "terminate":
                    print("Closing connection...")
                    time.sleep(0.3)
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
        try:
            client_socket.close()
        except:
            pass
        print(f"{role} closed")


if __name__ == "__main__":
    main()