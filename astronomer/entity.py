import common
import typing

class Entity(object):
    def __init__(self, entityId: typing.Optional[str]) -> None:
        common.validateStr(name='entityId', value=entityId, allowEmpty=False, allowNone=True)

        self._entityId = entityId if entityId is not None else common.generateUuidString()

    def entityId(self) -> str:
        return self._entityId
