"""Sample simple function bodies with comments at one or two block depths."""


def sample(rng, budget):
    inputs = []
    for index in range(budget):
        indent = rng.choice(("\t", "    "))
        value = rng.randrange(100)
        lines = [f"def sample_{index}():", indent + "# A comment in the function body."]
        nested = rng.choice((False, True))
        if nested:
            lines.append(indent + "if True:")
            indent *= 2
        if rng.choice((False, True)):
            lines.extend(("", indent + "# A comment before the return."))
        lines.append(indent + f"return {value}")
        inputs.append("\n".join(lines) + "\n")
    return inputs
