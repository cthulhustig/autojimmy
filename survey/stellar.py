
import common
import re
import typing

# Details of the format of the stars string can be found here
# https://travellermap.com/doc/secondsurvey#stellar
# https://travellermap.com/doc/fileformats#legacy-sec-format
# The additional (\S+) at the end matches unrecognised data so it
# can be handled if required
_StellarPattern = re.compile(r'([OBAFGKM][0-9])\s*(D|Ia|Ib|III|II|IV|VII|VI|V||)|(D[OBAFGKM]?)|(BD|BH|NS|PSR)|(\S+)')

# NOTE: Use ordered set to hold valid strings as they may get listed in
# error messages a validate* function fails
_ValidSurveyLuminosityClasses = common.OrderedSet(['D', 'Ia', 'Ib', 'III', 'II', 'IV', 'V', 'VI', 'VII'])
_ValidT5LuminosityClasses = common.OrderedSet(['BD', 'BH', 'NS', 'PSR'])
_ValidLuminosityClasses = common.OrderedSet((*_ValidSurveyLuminosityClasses, *_ValidT5LuminosityClasses))
_ValidSpectralClasses = common.OrderedSet(['O', 'B', 'A', 'F', 'G', 'K', 'M'])
_ValidSpectralScales = common.OrderedSet(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'])

def parseStellarString(
        string: str,
        reporter: typing.Optional[common.Reporter] = None
        ) -> typing.List[typing.Tuple[
            str, # Luminosity Class
            typing.Optional[str], # Spectral Class
            typing.Optional[str] # Spectral Scale
            ]]:
    stars = []
    for match in _StellarPattern.finditer(string):
        if match[1] and match[2]:
            # Second survey star format
            stars.append((match[2], match[1][0], match[1][1]))
        elif match[3]:
            # Legacy white dwarf format
            stars.append((match[3][0], None if len(match[3]) == 1 else match[3][1], None))
        elif match[4]:
            # Traveller 5 brown dwarf/black hole/Neutron Star/Pulsar format
            stars.append((match[4], None, None))
        elif match[5]:
            # Unrecognised data
            if reporter:
                reporter.addMessage(f'Ignoring invalid Stellar string "{match[0]}"')
            continue # Ignore Unrecognised data
    return stars

def formatStellarString(
        stars: typing.Iterable[typing.Tuple[
            str, # Luminosity Class
            typing.Optional[str], # Spectral Class
            typing.Optional[str]]], # Spectral Scale
        reporter: typing.Optional[common.Reporter] = None
        ) -> str:
    string = ''
    for luminosityClass, spectralClass, spectralScale in stars:
        isValid = True

        # NOTE: In this logic the idea is that missing or invalid parameters are treated as an error
        # for that star and it's not written out. Parameters that are specified when not needed are
        # just ignored and the star is written out.
        if luminosityClass in _ValidSurveyLuminosityClasses:
            # When a second survey luminosity is specified, the spectral class
            # must either be None or one of the valid values. If the class is
            # None, the scale must also be None but it is valid to have a class
            # without a scale.
            if spectralClass is None and spectralScale is not None:
                if reporter:
                    reporter.addMessage(f'Ignoring Spectral Scale for Star with no Spectral Class')
                spectralScale = None

            if spectralClass is not None and spectralClass not in _ValidSpectralClasses:
                if reporter:
                    reporter.addMessage(f'Ignoring Star with invalid Spectral Class "{spectralClass}"')
                isValid = False

            if spectralScale is not None and spectralScale not in _ValidSpectralScales:
                if reporter:
                    reporter.addMessage(f'Ignoring Star with invalid Spectral Scale "{spectralScale}"')
                isValid = False
        elif luminosityClass in _ValidT5LuminosityClasses:
            # If the luminosity is one of the special T5 values, the spectral
            # class and scale are ignored.
            if spectralClass is not None:
                if reporter:
                    reporter.addMessage(f'Ignoring Spectral Class "{spectralClass}" for Star with Luminosity Class "{luminosityClass}"')
                spectralClass = None
            if spectralScale is not None:
                if reporter:
                    reporter.addMessage(f'Ignoring Spectral Scale "{spectralClass}" for Star with Luminosity Class "{luminosityClass}"')
                spectralScale = None
        else:
            if reporter:
                reporter.addMessage(f'Ignoring Star with invalid Luminosity Class "{luminosityClass}"')
            isValid = False

        if not isValid:
            continue

        if spectralClass is not None and spectralScale is not None:
            # Second survey star format
            string += '{sep}{spectralClass}{spectralScale} {luminosityClass}'.format(
                sep = ' ' if len(string) > 0 else '',
                luminosityClass=luminosityClass,
                spectralClass=spectralClass,
                spectralScale=spectralScale)
        elif spectralClass is not None:
            # Legacy white dwarf format with spectral class
            string += '{sep}{luminosityClass}{spectralClass}'.format(
                sep = ' ' if len(string) > 0 else '',
                luminosityClass=luminosityClass,
                spectralClass=spectralClass)
        else:
            # Traveller 5 brown dwarf/black hole/Neutron Star/Pulsar format and legacy white
            # dwarf format without a spectral class
            string += '{sep}{luminosityClass}'.format(
                sep = ' ' if len(string) > 0 else '',
                luminosityClass=luminosityClass)
    return string

def stellarLuminosityClassCodes() -> typing.Sequence[str]:
    return common.ConstSequenceRef(_ValidLuminosityClasses)

def stellarSpectralClassCodes(luminosityClass: str) -> typing.Sequence[str]:
    if luminosityClass not in _ValidSurveyLuminosityClasses:
        return common.ConstSequenceRef(())
    return common.ConstSequenceRef(_ValidSpectralClasses)

def stellarSpectralScaleCodes(
        luminosityClass: str,
        spectralClass: typing.Optional[str]
        ) -> typing.Sequence[str]:
    if luminosityClass not in _ValidSurveyLuminosityClasses or \
            spectralClass not in _ValidSpectralClasses:
        return common.ConstSequenceRef(())
    return common.ConstSequenceRef(_ValidSpectralScales)

def validateStar(
        luminosityClassName: str,
        luminosityClassValue: str,
        spectralClassName: str,
        spectralClassValue: typing.Optional[str],
        spectralScaleName: str,
        spectralScaleValue: typing.Optional[str]
        ) -> None:
    if luminosityClassValue in _ValidSurveyLuminosityClasses:
        if spectralClassValue is None and spectralScaleValue is not None:
            raise ValueError(f'{spectralScaleName} must be None when {spectralClassName} is None')

        if spectralClassValue is not None and spectralClassValue not in _ValidSpectralClasses:
            raise ValueError(f'{spectralClassName} must be None or one of [{",".join(_ValidSpectralClasses)}]')

        if spectralScaleValue is not None and spectralScaleValue not in _ValidSpectralScales:
            raise ValueError(f'{spectralScaleName} must be None or one of [{",".join(_ValidSpectralScales)}]')
    elif luminosityClassValue in _ValidT5LuminosityClasses:
        if spectralClassValue is not None:
            raise ValueError(f'{spectralClassName} must be None when {luminosityClassName} is {luminosityClassValue}')

        if spectralScaleValue is not None:
            raise ValueError(f'{spectralScaleName} must be None when {luminosityClassName} is {luminosityClassValue}')
    else:
        raise ValueError(f'{luminosityClassName} must be one of [{",".join(_ValidLuminosityClasses)}]')
