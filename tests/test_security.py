import base64

from app.security import generate_token, hash_password, hash_token, verify_password


def test_password_hash_is_argon2id_and_only_matches_right_password():
    password_hash = hash_password("segredo123")

    assert password_hash.startswith("$argon2id$")
    assert verify_password("segredo123", password_hash)
    assert not verify_password("outra-senha", password_hash)


def test_opaque_token_has_32_random_url_safe_bytes():
    token = generate_token()

    assert len(base64.urlsafe_b64decode(token + "=")) == 32
    assert generate_token() != token


def test_opaque_token_hash_is_sha256():
    # Vetor de teste do SHA-256 para "abc" (FIPS 180-2).
    assert (
        hash_token("abc")
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )
