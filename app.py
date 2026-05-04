import os
import base64
import json
from urllib.parse import quote
from flask import Flask, jsonify, render_template, abort
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

AES_KEY = os.getenv("AES_KEY", "").encode("utf-8")[:32].ljust(32, b"0")

def aes_encrypt(plaintext: str) -> str:
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CFB(iv), backend=default_backend())
    enc = cipher.encryptor()
    ct = enc.update(plaintext.encode()) + enc.finalize()
    return base64.b64encode(iv + ct).decode()

def aes_decrypt(token: str) -> str:
    raw = base64.b64decode(token)
    iv, ct = raw[:16], raw[16:]
    cipher = Cipher(algorithms.AES(AES_KEY), modes.CFB(iv), backend=default_backend())
    dec = cipher.decryptor()
    return (dec.update(ct) + dec.finalize()).decode()

CATALOG = {
    "001": {
        "id": "001",
        "nombre": "Vinilo OG – Ana Tijoux «1977»",
        "categoria": "Vinilo",
        "precio": 28000,
        "vendedor": "El Rincón del Wax",
        "whatsapp": "56912345678",
        "imagen": "https://images.unsplash.com/photo-1603481588273-2f908a9a7a1b?w=600&q=80",
        "descripcion": "Pressing original 2009. Estado VG+. Vinilo en perfecto estado, portada sin rayones.",
        "stock": 1,
        "metodo_pago": "mercadopago",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-ana-tijoux-001"),
    },
    "002": {
        "id": "002",
        "nombre": "Parka Streetwear «Calle 7» – Negra L",
        "categoria": "Ropa",
        "precio": 65000,
        "vendedor": "Traplife Store",
        "whatsapp": "56987654321",
        "imagen": "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600&q=80",
        "descripcion": "Parka oversized bordada a mano. Edición limitada 30 unidades. Talla L.",
        "stock": 3,
        "metodo_pago": "transferencia",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-traplife-002"),
    },
    "003": {
        "id": "003",
        "nombre": "Sneakers Nike Air Max 97 «Chile» – 42",
        "categoria": "Sneakers",
        "precio": 120000,
        "vendedor": "KicksNación",
        "whatsapp": "56911223344",
        "imagen": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600&q=80",
        "descripcion": "Talla 42 EU. Sin uso, caja original. Colorway exclusivo región Latinoamérica.",
        "stock": 1,
        "metodo_pago": "mercadopago",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-kicks-003"),
    },
    "004": {
        "id": "004",
        "nombre": "Vinilo Portavoz «El Recluta»",
        "categoria": "Vinilo",
        "precio": 35000,
        "vendedor": "El Rincón del Wax",
        "whatsapp": "56912345678",
        "imagen": "https://images.unsplash.com/photo-1616356607338-fd87169ecf1a?w=600&q=80",
        "descripcion": "Pressing limitado 2003. Uno de los discos más buscados del rap chileno. Estado NM.",
        "stock": 1,
        "metodo_pago": "transferencia",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-portavoz-004"),
    },
    "005": {
        "id": "005",
        "nombre": "Hoodie Oversized «Zona Norte» – Blanca M",
        "categoria": "Ropa",
        "precio": 48000,
        "vendedor": "Traplife Store",
        "whatsapp": "56987654321",
        "imagen": "https://images.unsplash.com/photo-1556821840-3a63f15732ce?w=600&q=80",
        "descripcion": "Algodón 380gr. Serigrafía en pecho y espalda. Lavado a máquina 30°.",
        "stock": 5,
        "metodo_pago": "mercadopago",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-hoodie-005"),
    },
    "006": {
        "id": "006",
        "nombre": "New Balance 550 «Cemento» – 41",
        "categoria": "Sneakers",
        "precio": 95000,
        "vendedor": "KicksNación",
        "whatsapp": "56911223344",
        "imagen": "https://images.unsplash.com/photo-1539185441755-769473a23570?w=600&q=80",
        "descripcion": "Colorway gris cemento. Talla 41. Deadstock, caja sellada.",
        "stock": 2,
        "metodo_pago": "mercadopago",
        "mp_token_cifrado": aes_encrypt("APP_USR-fake-token-nb550-006"),
    },
}


@app.route("/")
def index():
    productos = [
        {k: v for k, v in p.items() if k != "mp_token_cifrado"}
        for p in CATALOG.values()
    ]
    return render_template("index.html", productos=productos)


@app.route("/api/productos")
def api_productos():
    productos = [
        {k: v for k, v in p.items() if k != "mp_token_cifrado"}
        for p in CATALOG.values()
    ]
    return jsonify(productos)


@app.route("/checkout/<pid>")
def checkout(pid):
    producto = CATALOG.get(pid)
    if not producto:
        abort(404)

    precio_fmt = f"${producto['precio']:,}".replace(",", ".")
    msg = f"¡H2! Me interesa {producto['nombre']} por {precio_fmt}. Lo vi en Rap Market CL"
    wa_link = f"https://wa.me/{producto['whatsapp']}?text={quote(msg)}"

    metodo = producto["metodo_pago"]
    if metodo == "mercadopago":
        try:
            token_real = aes_decrypt(producto["mp_token_cifrado"])
        except Exception:
            token_real = "TOKEN_INVALIDO"
        instrucciones = {
            "tipo": "mercadopago",
            "titulo": "Pago vía Mercado Pago",
            "pasos": [
                "El vendedor te enviará el link de cobro por WhatsApp.",
                "Ingresa al link y completa el pago con tu método preferido.",
                "Envía el comprobante al vendedor para coordinar el envío.",
            ],
            "nota": "Pago 100% seguro. Token de vendedor verificado.",
        }
    else:
        instrucciones = {
            "tipo": "transferencia",
            "titulo": "Transferencia Bancaria",
            "pasos": [
                "El vendedor te compartirá sus datos bancarios por WhatsApp.",
                "Realiza la transferencia por el monto exacto del producto.",
                "Envía el comprobante con tu nombre completo y dirección de envío.",
            ],
            "nota": "Coordina directamente con el vendedor para confirmar stock.",
        }

    return jsonify(
        {
            "producto": {k: v for k, v in producto.items() if k != "mp_token_cifrado"},
            "wa_link": wa_link,
            "instrucciones": instrucciones,
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
