import socket
import zlib

HOST = "0.0.0.0"
PORT = 9101

HANDLE_CHALLENGE = 0x002a
HANDLE_COMMAND = 0x002d

KEY = bytes.fromhex("9913e687207099db1981ee")
COUNTER_INIZIALE = 851
OPCODE_UNLOCK = 0x01

counter_attuale = COUNTER_INIZIALE


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def costruisci_comando(opcode, counter, challenge):
    plaintext = bytes([opcode]) + counter.to_bytes(2, "little") + challenge
    plaintext += zlib.crc32(plaintext).to_bytes(4, "little")
    return xor(plaintext, KEY)


def handle_client(conn, addr):
    global counter_attuale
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
                riga = line.decode("ascii")
                print(f"Richiesta: {riga}")

                challenge_hex = riga.split()[-1]
                challenge = bytes.fromhex(challenge_hex)

                counter_attuale += 1
                frame = costruisci_comando(OPCODE_UNLOCK, counter_attuale, challenge)
                reply = f"WRITE 0x{HANDLE_COMMAND:04x} {frame.hex()}"

                print(f"Risposta: {reply}")
                conn.sendall((reply + "\n").encode("ascii"))

    except (ConnectionError, UnicodeDecodeError, ValueError) as e:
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
            handle_client(conn, addr)

    except KeyboardInterrupt:
        print("Server arrestato")

    finally:
        server.close()


def main():
    run_server()


if __name__ == "__main__":
    main()
