"""Exact phrase parser; optional amounts are a dry-run interface proposal only."""
from decimal import Decimal
import re

_COMMANDS = {
    'move forward': 'FORWARD',
    'turn left': 'LEFT',
    'turn right': 'RIGHT',
    'stop': 'STOP',
}
_SMALL = {word: n for n, word in enumerate(
    'zero one two three four five six seven eight nine ten eleven twelve '
    'thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
_TENS = {word: n * 10 for n, word in enumerate(
    'twenty thirty forty fifty sixty seventy eighty ninety'.split(), 2)}
_DIGITS = {word: str(n) for word, n in _SMALL.items() if n < 10}
_FORWARD = re.compile(r'move forward (.+) (meters?|centimeters?)')
_TURN = re.compile(r'turn (left|right) (.+) degrees?')
_TURN_REVERSED = re.compile(r'turn (.+) degrees? (left|right)')


def _under_hundred(words: list[str]) -> int | None:
    if len(words) == 1:
        return _SMALL.get(words[0], _TENS.get(words[0]))
    if len(words) == 2 and words[0] in _TENS and words[1] in _DIGITS:
        ones = int(_DIGITS[words[1]])
        if ones > 0:
            return _TENS[words[0]] + ones
    return None


def _whole_number(text: str) -> int | None:
    if re.fullmatch(r'[0-9]{1,3}', text):
        return int(text)
    # Only allow a hyphen between a tens word and a nonzero ones word.
    text = re.sub(r'\b(' + '|'.join(_TENS) + r')-(' +
                  '|'.join(w for w in _DIGITS if w != 'zero') + r')\b', r'\1 \2', text)
    words = text.split()
    if len(words) >= 2 and words[1] == 'hundred' and words[0] in _DIGITS:
        hundreds = int(_DIGITS[words[0]])
        if hundreds == 0:
            return None
        remainder = words[2:]
        if not remainder:
            return hundreds * 100
        if remainder[0] == 'and':
            remainder = remainder[1:]
        rest = _under_hundred(remainder)
        return hundreds * 100 + rest if rest is not None and rest > 0 else None
    return _under_hundred(words)


def _number(text: str) -> Decimal | None:
    # Accept exact digits or conventional English number words, not guesses.
    if re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,3})?', text):
        return Decimal(text)
    parts = text.split(' point ')
    whole = _whole_number(parts[0])
    if whole is None or len(parts) > 2:
        return None
    if len(parts) == 1:
        return Decimal(whole)
    tokens = parts[1].split()
    if len(tokens) == 1 and re.fullmatch(r'[0-9]{1,3}', tokens[0]):
        fraction = tokens[0]
    elif 1 <= len(tokens) <= 3 and all(t in _DIGITS or re.fullmatch(r'[0-9]', t) for t in tokens):
        fraction = ''.join(_DIGITS.get(t, t) for t in tokens)
    else:
        return None
    return Decimal(f'{whole}.{fraction}')


def _format_decimal(value: Decimal) -> str:
    result = format(value, 'f')
    return result.rstrip('0').rstrip('.') if '.' in result else result


def _parse_amount(normalized: str) -> str | None:
    forward = _FORWARD.fullmatch(normalized)
    if forward:
        text, unit = forward.groups()
        distance = _number(text)
        if distance is None:
            return None
        if unit.startswith('centimeter'):
            distance /= 100
        # Exact centimeters only: reject, rather than silently round.
        centimeters = distance * 100
        if Decimal('0.05') <= distance <= Decimal('1') and centimeters == centimeters.to_integral_value():
            return f'FORWARD:{_format_decimal(distance)}'
        return None
    turn = _TURN.fullmatch(normalized)
    if turn:
        direction, text = turn.groups()
    else:
        reverse = _TURN_REVERSED.fullmatch(normalized)
        if not reverse:
            return None
        text, direction = reverse.groups()
    degrees = _number(text)
    if degrees is not None and 1 <= degrees <= 180 and degrees == degrees.to_integral_value():
        return f'{direction.upper()}:{int(degrees)}'
    return None


def parse_command(transcript: str, *, experimental_amounts: bool = False) -> str | None:
    """Match one complete phrase; original contract remains the default."""
    normalized = ' '.join(transcript.casefold().split()).rstrip('.!?,;:').rstrip()
    basic = _COMMANDS.get(normalized)
    if basic is not None or not experimental_amounts:
        return basic
    return _parse_amount(normalized)
