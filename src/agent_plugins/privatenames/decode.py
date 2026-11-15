from agent_plugins.privatenames.consts import ENCODING, ERRORS


def decode(data: bytes) -> str:
    return data.decode(ENCODING, ERRORS)
