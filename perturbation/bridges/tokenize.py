"""
Conceptual Python bridge for scm/attic/mst-parse/mst-parser.scm `tokenize-text`.

This is a human-judged port. The structure is kept close to the Scheme so a
reader can verify the bridge by reading both files side by side. The Scheme
function definitions are referenced by name above each Python counterpart.

Source of truth: scm/attic/mst-parse/mst-parser.scm
"""

from typing import List


# Prefix and suffix character sets, lifted verbatim from the Scheme.
# Originally sourced from the link-grammar ANY language 4.0.affix file.
PREFIX_CHARS = (
    "({[<«〈（〔《【［『「``„“"
    "‘''''\"…...._-‐‑‒–—―"
    "¿¡$£₤€¤₳฿₡₢₠"
    "₫৳ƒ₣₲₴₭₺ℳ₥₦"
    "₧₱₰₹₨₪﷼₸₮₩¥"
    "៛호점†‡§¶©®℗№#"
)

SUFFIX_CHARS = (
    ")}]>»〉）〕》】］』」’'\"”"
    "%,.。:;?!‽؟？！…”_-‐‑‒"
    "–—―、～¢₵™℠"
)

INFIX_CHARS = "-‐‑‒–—―…()[]{}"

LEFT_WALL = "###LEFT-WALL###"


# Mirrors: (define (strip-prefli word prefli) ...)
def strip_prefli(word: str, prefli: List[str]) -> List[str]:
    if not prefli:
        return [word]
    punct = prefli[0]
    head = word[0]
    if punct == head:
        return [punct] + strip_prefix(word[1:])
    return strip_prefli(word, prefli[1:])


# Mirrors: (define (strip-prefix word) ...)
def strip_prefix(word: str) -> List[str]:
    if len(word) > 0:
        return strip_prefli(word, list(PREFIX_CHARS))
    return []


# Mirrors: (define (strip-sufli word sufli) ...)
def strip_sufli(word: str, sufli: List[str]) -> List[str]:
    if not sufli:
        return strip_prefix(word)
    punct = sufli[0]
    last = len(word) - 1
    tail = word[last]
    if punct == tail:
        return strip_affix(word[:last]) + [punct]
    return strip_sufli(word, sufli[1:])


# Mirrors: (define (strip-affix word) ...)
def strip_affix(word: str) -> List[str]:
    if len(word) > 0:
        return strip_sufli(word, list(SUFFIX_CHARS))
    return []


# Mirrors: (define (pad-a-dash str infx start) ...)
# Inserts a single space before each occurrence of infx in str, beginning the
# search at start. Returns the padded string.
def pad_a_dash(s: str, infx: str, start: int) -> str:
    idx = s.find(infx, start)
    if idx >= 0:
        return pad_a_dash(s[:idx] + " " + s[idx:], infx, idx + 2)
    return s


# Mirrors: (define (pad-dash str ifx-list) ...)
def pad_dash(s: str, ifx_list: List[str]) -> str:
    if not ifx_list:
        return s
    return pad_dash(pad_a_dash(s, ifx_list[0], 0), ifx_list[1:])


# Mirrors: (define (remerge tkl buff punct rslt) ...)
# Walks tkl. Sequences of consecutive `punct` tokens are merged into one.
# Non-punct tokens flush any pending buff first, then themselves. rslt is built
# in reverse via cons; the outer caller pairs two remerge passes to restore
# original order.
def remerge(tkl: List[str], buff: str, punct: str, rslt: List[str]) -> List[str]:
    if not tkl:
        if len(buff) > 0:
            return [buff] + rslt
        return rslt
    if tkl[0] == punct:
        return remerge(tkl[1:], buff + punct, punct, rslt)
    if len(buff) > 0:
        return remerge(tkl, "", punct, [buff] + rslt)
    return remerge(tkl[1:], "", punct, [tkl[0]] + rslt)


# Mirrors: (define (remerge-dot-dash tkl) ...)
# Two passes: first dots, then dashes. Each remerge reverses the list, so two
# passes restore original order while merging both dot and dash runs.
def remerge_dot_dash(tkl: List[str]) -> List[str]:
    return remerge(remerge(tkl, "", ".", []), "", "-", [])


# Mirrors: (define-public (tokenize-text plain-text) ...)
def tokenize_text(plain_text: str) -> List[str]:
    pad_text = pad_dash(plain_text, list(INFIX_CHARS))
    word_list = pad_text.split(" ")
    strip_list = [strip_affix(w) for w in word_list]
    tok_list = [LEFT_WALL]
    for piece in strip_list:
        tok_list.extend(piece)
    return remerge_dot_dash(tok_list)
