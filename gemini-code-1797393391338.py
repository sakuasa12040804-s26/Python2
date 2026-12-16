import asyncio


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    addr = writer.get_extra_info("peername")
    print(f"[接続] {addr}")

    try:
        while True:
            # 改行（\n）区切りで1メッセージ受信
            data = await reader.readline()
            if not data:
                # クライアントが切断した
                break

            message = data.decode("utf-8", errors="replace").rstrip("\r\n")
            print(f"[受信 {addr}] {message}")

            if message.lower() == "quit":
                writer.write("切断します。\n".encode("utf-8"))
                await writer.drain()
                break

            # 応答メッセージを送信
            reply = f"サーバー受信: {message}\n".encode("utf-8")
            writer.write(reply)
            await writer.drain()

    except ConnectionResetError:
        print(f"[強制切断] {addr}")
    finally:
        print(f"[切断] {addr}")
        writer.close()
        await writer.wait_closed()


async def main(host: str = "127.0.0.1", port: int = 8888) -> None:
    server = await asyncio.start_server(handle_client, host, port)
    addrs = ", ".join(str(sock.getsockname()) for sock in (server.sockets or []))
    print(f"サーバー起動中 ({addrs})  終了: Ctrl+C")

    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nサーバーを停止しました。")