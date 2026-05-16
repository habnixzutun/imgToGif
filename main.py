from hashlib import sha1
import io
import os
import re
import sys
import httpx
from PIL import Image


def is_img_url(text: str) -> bool:
    image_url_pattern = (
        r"^https?://\S+\.(?:jpg|jpeg|png|gif|webp)(?:\?.*)?$"
    )
    return bool(re.match(image_url_pattern, text, re.IGNORECASE))


def get_link_img(link: str) -> bytes | None:
    try:
        r = httpx.get(link)
        if not r.status_code == 200:
            print(f"Fehler beim Download von {link}: Status {r.status_code}")
            return None
        return r.content
    except Exception as e:
        print(f"Netzwerkfehler bei {link}: {e}")
        return None


def get_path_img(path: str) -> bytes | None:
    try:
        with open(path, "rb") as file:
            return file.read()
    except Exception as e:
        print(f"Fehler beim Lesen der Datei {path}: {e}")
        return None


def convert_to_gif(img_stream: io.BytesIO) -> io.BytesIO | None:
    try:
        with Image.open(img_stream) as img:
            # Wenn das Bild Transparenzen hat (z.B. PNG), konvertieren wir zu RGBA
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            output_stream = io.BytesIO()
            # save_all=True und loop=0 für unendlichen Loop
            img.save(output_stream, format="GIF", save_all=True, loop=0)
            return output_stream

    except Exception as e:
        print(f"Fehler bei der Konvertierung: {e}")
        return None


def save_gif_stream(gif_stream: io.BytesIO, name: str) -> None:
    if not os.path.isdir("out"):
        os.mkdir("out")

    # .encode() gefixt und .gif Endung hinzugefügt
    file_hash = sha1(name.encode()).hexdigest()
    output_path = f"out/{file_hash}.gif"

    with open(output_path, "wb") as file:
        file.write(gif_stream.getvalue())
    print(f"Erfolgreich gespeichert: {output_path}")


def main() -> None:
    if len(sys.argv) == 1:
        print("Please provide at least one path or link")
        return

    for e in sys.argv[1:]:
        if is_img_url(e):
            img_bytes = get_link_img(e)
        else:
            img_bytes = get_path_img(e)

        if not img_bytes:
            continue

        img_stream = io.BytesIO(img_bytes)
        gif_stream = convert_to_gif(img_stream)
        if gif_stream:
            save_gif_stream(gif_stream, e)


if __name__ == "__main__":
    main()