import uuid

# Use uuid7 when generating object ids if it's available or fallback to
# using uuid4 if it's not. Using uuid7 ids can result in a significant
# performance boost when inserting large numbers of objects into the
# sqlite database as they're less random (but still globally unique) so
# they play better with sqlite's internal data structures. Unfortunately
# support for uuid7 was only added in Python 3.14.
# https://andersmurphy.com/2026/06/05/the-perils-of-uuid-primary-keys-in-sqlite.html
# TODO: Upgrade python install and build machines to Python 3.15
_UuidGenerator = getattr(uuid, 'uuid7', uuid.uuid4)

def generateUuid() -> uuid.UUID:
    return _UuidGenerator()

def generateUuidString() -> str:
    return str(generateUuid())