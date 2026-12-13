import socket
import threading

HOST = "0.0.0.0"
PORT = 9001

database = {}
db_lock = threading.Lock()


def handle_client(conn, addr):
    print(f"Connessione accettata da {addr}")
    buffer = b""

    try:
        while True:
            data = conn.recv(4096)

            if not data:
                print(f"Client disconnesso: {addr}")
                break

            buffer += data

            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                command = line.decode("ascii")
                print(f"Richiesta: {command}")
                cmd, sep, args = command.partition(" ")

                if cmd == "PING" and not sep:
                    reply = "PONG"

                elif cmd == "ECHO" and sep:
                    reply = args

                elif cmd == "SET" and sep:
                    key, separator, value = args.partition(" ")
                    if not separator or not key or not value:
                        reply = "ERR"
                    else:
                        with db_lock:
                            database[key] = value
                        reply = "OK"

                elif cmd == "GET" and sep:
                    key = args
                    if not key or " " in key:
                        reply = "ERR"
                    else:
                        with db_lock:
                            reply = database.get(key, "NOT_FOUND")
                else:
                    reply = "ERR"

                print(f"Risposta: {reply}")
                conn.sendall((reply + "\n").encode("ascii"))

    except (ConnectionError, UnicodeDecodeError) as e:
        print(f"Errore connessione {addr}: {e}")

    finally:
        conn.close()
        print(f"Connessione terminata: {addr}")


def run_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind((HOST, PORT))
    server.listen()

    try:
        while True:
            conn, addr = server.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            )
            thread.start()

    except KeyboardInterrupt:
        print("Server arrestato")

    finally:
        server.close()


def main():
    run_server()


if __name__ == "__main__":
    main()
