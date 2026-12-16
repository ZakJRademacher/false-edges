"""The small part of Markdown these pages use, turned into HTML. Text is escaped, so content can't inject markup.

Blocks: # headings (with an optional {#id}), paragraphs, - and 1. lists, > call-outs, | tables |, ``` code.
Extras: `::name` on a line of its own puts in a block made elsewhere; `::fold Title` ... `::end` hides what's between.
"""
import html
import re


def inline(text: str) -> str:
    parts = re.split(r"(`[^`]+`)", text)
    return "".join(f"<code>{html.escape(p[1:-1])}</code>" if p.startswith("`") and len(p) > 2 else _words(p) for p in parts)


def _words(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m[2])}">{m[1]}</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])", r"<i>\1</i>", text)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-")


def _table(lines: list[str]) -> str:
    rows = [[inline(c.strip()) for c in line.strip().strip("|").split("|")] for line in lines]
    head = "".join(f"<th>{c}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[2:])
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


SPECIAL = re.compile(r"#{1,4} |- |\d+\. |>|\||```|::")


def render(source: str, blocks: dict[str, str]) -> str:
    out, lines, i = [], source.strip().split("\n"), 0

    def run(wanted) -> list[str]:
        nonlocal i
        start = i
        while i < len(lines) and wanted(lines[i]):
            i += 1
        return lines[start:i]

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            i += 1
            code = "\n".join(run(lambda x: not x.startswith("```")))
            out.append(f"<pre>{html.escape(code)}</pre>")
            i += 1
        elif line.startswith("::"):
            i += 1
            name, _, rest = line[2:].partition(" ")
            out.append(f"<details><summary>{inline(rest)}</summary>" if name == "fold" else "</details>" if name == "end" else blocks[name])
        elif m := re.match(r"(#{1,4}) (.+?)(?: \{#([\w-]+)\})?$", line):
            i += 1
            n, text = len(m[1]), inline(m[2])
            out.append(f'<h{n} id="{m[3] or slug(text)}">{text}</h{n}>')
        elif line.startswith("|"):
            out.append(_table(run(lambda x: x.startswith("|"))))
        elif line.startswith(">"):
            said = " ".join(x.lstrip("> ") for x in run(lambda x: x.startswith(">")))
            out.append(f"<blockquote><p>{inline(said)}</p></blockquote>")
        elif re.match(r"- |\d+\. ", line):
            tag, items = "ul" if line.startswith("-") else "ol", []
            for x in run(lambda x: bool(re.match(r"- |\d+\. |  \S", x))):
                if x.startswith("  "):
                    items[-1] += " " + x.strip()
                else:
                    items.append(re.sub(r"^(- |\d+\. )", "", x))
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        else:
            i += 1
            rest = run(lambda x: bool(x.strip()) and not SPECIAL.match(x))
            out.append(f"<p>{inline(' '.join([line, *rest]))}</p>")
    return "\n".join(out)
