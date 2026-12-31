import astronomer
import typing

class EditCommandInterface(object):
    def added(self) -> typing.Collection[astronomer.Entity]:
        raise NotImplementedError(f'{type(self)} is derived from CommandInterface so must implement added')

    def deleted(self) -> typing.Collection[astronomer.Entity]:
        raise NotImplementedError(f'{type(self)} is derived from CommandInterface so must implement deleted')
