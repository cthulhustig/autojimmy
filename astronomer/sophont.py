import astronomer
import common
import survey
import typing

class Sophont(astronomer.Entity):
    def __init__(
            self,
            name: str,
            code: str,
            isMajor: bool,
            entityId: typing.Optional[str] = None
            ) -> None:
        super().__init__(entityId=entityId)

        survey.validateSophontName(name='name', value=name)
        survey.validateSophontCode(name='code', value=code)
        common.validateBool(name='isMajor', value=isMajor)

        self._name = name
        self._code = code
        self._isMajor = isMajor

    def name(self) -> str:
        return self._name

    def code(self) -> str:
        return self._code

    def isMajor(self) -> bool:
        return self._isMajor

    def isEquivalentTo(self, other: Sophont) -> bool:
        return self._entityId == other._entityId and \
            self._name == other._name and \
            self._code == other._code and \
            self._isMajor == other._isMajor