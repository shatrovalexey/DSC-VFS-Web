"""Автотесты TLS-сертификата сервера.

Сервер всегда работает по HTTPS с самоподписанным сертификатом:
  * генерация создаёт файлы сертификата и ключа;
  * повторный вызов идемпотентен;
  * отсутствующий файл читается как None.
"""

from __future__ import annotations

from dsc_vfs_core.tls import ensure_certificate, load_certificate_pem


def test_ensure_certificate_generates_pem(tmp_path):
    """Генерация создаёт файлы сертификата и ключа; содержимое — PEM."""
    cert, key = ensure_certificate(tmp_path, ["127.0.0.1", "localhost", "example.com"])
    assert cert.exists()
    assert key.exists()
    assert (key.stat().st_mode & 0o777) == 0o600
    pem = load_certificate_pem(cert)
    assert pem is not None
    assert pem.startswith("-----BEGIN CERTIFICATE-----")


def test_ensure_certificate_idempotent(tmp_path):
    """Повторный вызов не пересоздаёт сертификат (тот же файл, mtime стабилен)."""
    cert1, _ = ensure_certificate(tmp_path, ["dav.example.com"])
    body1 = cert1.read_bytes()
    cert2, _ = ensure_certificate(tmp_path, ["dav.example.com"])
    assert cert1 == cert2
    assert body1 == cert2.read_bytes()


def test_load_certificate_none_when_missing(tmp_path):
    """Если файла нет — load_certificate_pem возвращает None."""
    missing = tmp_path / "nope" / "cert.pem"
    assert load_certificate_pem(missing) is None
