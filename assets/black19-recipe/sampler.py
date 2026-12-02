def sample(rng, budget):
    inputs = []
    for i in range(budget):
        indent = rng.choice(("", "    "))
        lead = "class Sample:\n" if indent else ""
        lines = ["@first", f"# comment {i}", "@second", f"def sample_{i}():", "    pass"]
        if rng.choice((False, True)):
            lines.insert(3, "@third")
        inputs.append(lead + "\n".join(indent + line for line in lines) + "\n")
    return inputs
